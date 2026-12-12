import os
import sys
import time
import cv2
import numpy as np

from animations import ANIMATIONS_MOUVEMENT, ANIMATIONS_SOURIRE, Animations
from detection import Detecteur, dessiner_debug
from effets import EFFETS_VISAGE, appliquer_effet_visage, flou_arriere_plan, masque_personne
from filtres import FILTRES, appliquer_filtre
from incrustation import ACCESSOIRES_PARTIES, ACCESSOIRES_VISAGE, appliquer_accessoire
from menu import LARGEUR_MENU, Menu

DOSSIER = os.path.dirname(os.path.abspath(__file__))
VIDEO_TEST = os.path.join(DOSSIER, "medias", "video1.mp4")
FENETRE = "Projet Traitement Images - Valentin PERROUX & Evan DYNAK"

# Touches 1..9 (QWERTY et AZERTY sans Maj)
TOUCHE_CHIFFRE = {
    ord("1"): "debug", ord("&"): "debug",
    ord("2"): "filtre", 233: "filtre",
    ord("3"): "visage", ord('"'): "visage",
    ord("4"): "parties", ord("'"): "parties",
    ord("5"): "sourire", ord("("): "sourire",
    ord("6"): "mouvement", ord("-"): "mouvement",
    ord("7"): "flou_fond", 232: "flou_fond",
    ord("8"): "effet", ord("_"): "effet",
    ord("9"): "miroir", 231: "miroir",
}


def ecran_accueil():
    img = np.full((420, 720, 3), (42, 30, 24), dtype=np.uint8)
    cv2.putText(img, "Projet Traitement d'Images", (135, 85),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2)
    cv2.putText(img, "Valentin PERROUX & Evan DYNAK - M1 Lyon 2", (155, 125),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 210, 220), 1)

    b_webcam = (90, 185, 330, 285)
    b_video = (390, 185, 630, 285)
    for (x0, y0, x1, y1), titre, sous in (
        (b_webcam, "1. Webcam", "Camera en direct"),
        (b_video, "2. Video test", "medias/video1.mp4"),
    ):
        cv2.rectangle(img, (x0, y0), (x1, y1), (85, 65, 52), -1)
        cv2.rectangle(img, (x0, y0), (x1, y1), (110, 215, 255), 2)
        cv2.putText(img, titre, (x0 + 35, y0 + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
        cv2.putText(img, sous, (x0 + 35, y0 + 78), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (200, 210, 220), 1)

    cv2.putText(img, "Appuyez sur 1, 2 ou Q pour quitter", (200, 355),
                cv2.FONT_HERSHEY_SIMPLEX, 0.52, (160, 170, 180), 1)

    choix = {"source": None}

    def clic(event, x, y, _flags, _param):
        if event == cv2.EVENT_LBUTTONDOWN:
            if b_webcam[0] <= x <= b_webcam[2] and b_webcam[1] <= y <= b_webcam[3]:
                choix["source"] = "webcam"
            elif b_video[0] <= x <= b_video[2] and b_video[1] <= y <= b_video[3]:
                choix["source"] = "video"

    cv2.namedWindow(FENETRE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(FENETRE, 720, 420)
    cv2.setMouseCallback(FENETRE, clic)

    while choix["source"] is None:
        cv2.imshow(FENETRE, img)
        k = cv2.waitKey(30) & 0xFF
        if k in (ord("1"), ord("&")):
            choix["source"] = "webcam"
        elif k in (ord("2"), 233):
            choix["source"] = "video"
        elif k in (ord("q"), ord("Q"), 27):
            return None
        if cv2.getWindowProperty(FENETRE, cv2.WND_PROP_VISIBLE) < 1:
            return None

    return choix["source"]


def ouvrir_source(source, chemin_video):
    if source == "webcam":
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            return cap, "Webcam", True
        print("Webcam indisponible, ouverture de la video de test :", chemin_video)
    cap = cv2.VideoCapture(chemin_video)
    if not cap.isOpened():
        raise RuntimeError("Impossible d'ouvrir la video : " + chemin_video)
    return cap, "Video", False


def main():
    args = sys.argv[1:]
    chemin_video = VIDEO_TEST
    if "--video" in args:
        idx = args.index("--video")
        if idx + 1 < len(args):
            chemin_video = args[idx + 1]
        source = "video"
    elif "--webcam" in args:
        source = "webcam"
    else:
        source = ecran_accueil()
        if source is None:
            cv2.destroyAllWindows()
            return

    cap, nom_source, miroir_defaut = ouvrir_source(source, chemin_video)

    catalogues = {
        "filtre": [nom for nom, _ in FILTRES],
        "visage": [a[0] for a in ACCESSOIRES_VISAGE],
        "parties": [a[0] for a in ACCESSOIRES_PARTIES],
        "sourire": ANIMATIONS_SOURIRE,
        "mouvement": ANIMATIONS_MOUVEMENT,
        "effet": EFFETS_VISAGE,
    }
    menu = Menu(catalogues)
    menu.actif["miroir"] = miroir_defaut

    detecteur = Detecteur()
    animations = Animations()

    cv2.namedWindow(FENETRE, cv2.WINDOW_NORMAL)

    def souris(event, x, y, _flags, _param):
        if x < LARGEUR_MENU:
            if event == cv2.EVENT_LBUTTONDOWN:
                menu.clic(x, y, droit=False)
            elif event == cv2.EVENT_RBUTTONDOWN:
                menu.clic(x, y, droit=True)

    cv2.setMouseCallback(FENETRE, souris)

    fps = 0.0
    t_prec = time.time()
    test_anim = 0
    msg_fin = 0.0
    msg_texte = ""
    taille_init = False

    while True:
        ok, frame = cap.read()
        if not ok:
            if nom_source == "Video":
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = cap.read()
            if not ok:
                break

        if frame.shape[1] > 960:
            nh = int(frame.shape[0] * 960 / frame.shape[1])
            frame = cv2.resize(frame, (960, nh))

        if menu.actif["miroir"]:
            frame = cv2.flip(frame, 1)

        visages = detecteur.analyser(frame)
        sourire = any(v["sourire"] for v in visages) or test_anim > 0
        bouge = any(v["bouge"] for v in visages) or test_anim > 0
        test_anim = max(0, test_anim - 1)

        # 1. Flou arriere-plan (Mode portrait)
        if menu.actif["flou_fond"]:
            frame = flou_arriere_plan(frame, visages)

        # 2. Animations interactives derriere la personne
        avant_anim = frame.copy()
        animations.mettre_a_jour(
            frame,
            menu.actif["sourire"] and sourire, menu.nom_choix("sourire"),
            menu.actif["mouvement"] and bouge, menu.nom_choix("mouvement"),
        )
        if visages:
            m = masque_personne(frame.shape[0], frame.shape[1], visages)
            frame = np.where(m[:, :, None] > 0, avant_anim, frame)

        # 3. Effet sur le visage
        if menu.actif["effet"] and visages:
            appliquer_effet_visage(frame, visages, menu.choix["effet"])

        # 4. Incrustations sur le visage et yeux/nez/bouche
        if menu.actif["visage"] and visages:
            appliquer_accessoire(frame, visages, ACCESSOIRES_VISAGE, menu.choix["visage"])
        if menu.actif["parties"] and visages:
            appliquer_accessoire(frame, visages, ACCESSOIRES_PARTIES, menu.choix["parties"])

        # 5. Filtre sur l'image entiere
        if menu.actif["filtre"]:
            frame = appliquer_filtre(frame, menu.choix["filtre"])

        # 6. Mode debug detection
        if menu.actif["debug"]:
            dessiner_debug(frame, visages)

        if time.time() < msg_fin:
            cv2.putText(frame, msg_texte, (15, frame.shape[0] - 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80, 240, 255), 2)

        maintenant = time.time()
        fps = 0.9 * fps + 0.1 / max(maintenant - t_prec, 1e-3)
        t_prec = maintenant

        infos = {
            "source": nom_source,
            "fps": fps,
            "visages": len(visages),
            "sourire": sourire,
            "bouge": bouge,
        }
        panneau = menu.dessiner(frame.shape[0], infos)
        fenetre = np.hstack([panneau, frame])

        if not taille_init:
            cv2.resizeWindow(FENETRE, fenetre.shape[1], fenetre.shape[0])
            taille_init = True

        cv2.imshow(FENETRE, fenetre)

        # Gestion actions boutons menu
        if menu.demande_action == "photo":
            os.makedirs(os.path.join(DOSSIER, "captures"), exist_ok=True)
            nom_png = time.strftime("capture_%Y%m%d_%H%M%S.png")
            cv2.imwrite(os.path.join(DOSSIER, "captures", nom_png), frame)
            msg_texte = "Photo enregistree : captures/" + nom_png
            msg_fin = time.time() + 2.0
        elif menu.demande_action == "tout":
            menu.tout_activer()
        elif menu.demande_action == "reset":
            menu.reset()
        elif menu.demande_action == "quitter":
            break
        menu.demande_action = None

        # Gestion clavier multiplateforme (Windows / Linux / macOS)
        code = cv2.waitKey(1) & 0xFF
        if code in (ord("q"), ord("Q"), 27) or cv2.getWindowProperty(FENETRE, cv2.WND_PROP_VISIBLE) < 1:
            break
        if code in TOUCHE_CHIFFRE:
            menu.basculer(TOUCHE_CHIFFRE[code])
        elif code != 255:
            c = chr(code).lower()
            if c == "d":
                menu.basculer("debug")
            elif c == "f":
                menu.suivant("filtre")
            elif c == "v":
                menu.suivant("visage")
            elif c == "p":
                menu.suivant("parties")
            elif c == "n":
                menu.suivant("sourire")
            elif c == "o":
                menu.suivant("mouvement")
            elif c == "b":
                menu.basculer("flou_fond")
            elif c == "e":
                menu.suivant("effet")
            elif c == "i":
                menu.basculer("miroir")
            elif c == "a":
                menu.tout_activer()
            elif c == "r":
                menu.reset()
            elif c == "s":
                menu.demande_action = "photo"
            elif c == " ":
                test_anim = 15

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
