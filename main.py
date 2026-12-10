# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2

Lancement :
    python main.py                      -> écran d'accueil : webcam ou vidéo enregistrée
    python main.py --webcam [numéro]    -> webcam en temps réel (0 par défaut)
    python main.py --video chemin.mp4   -> vidéo enregistrée (lue en boucle)

Dépendances : opencv-python, numpy, pillow (pip install -r requirements.txt).
Toutes les commandes sont dans le menu à gauche de la vidéo et dans l'aide (touche ? ou F1).
"""
import os
import sys
import time

import cv2
import numpy as np

import photo
from menu import LARGEUR as LARGEUR_MENU, Menu, bulle_message, dessiner_aide, ecran_accueil
from texte import ecrire, sans_accents
from traitement import Traitement

AUTEURS = "Valentin PERROUX et Evan DYNAK"
DOSSIER = os.path.dirname(os.path.abspath(__file__))
VIDEO_PAR_DEFAUT = os.path.join(DOSSIER, "medias", "video1.mp4")
FENETRE = "Projet Traitement d'images - " + AUTEURS
FENETRE_MASQUES = "Masques"
LARGEUR_VIDEO = 960              # largeur d'affichage de la vidéo
LARGEUR_MAX = 960                # image plus large : réduite avant le traitement (plus rapide)

# codes des touches spéciales renvoyés par cv2.waitKeyEx (selon le système)
FLECHES = {
    2490368: "haut", 2621440: "bas", 2424832: "gauche", 2555904: "droite",           # Windows
    65362: "haut", 65364: "bas", 65361: "gauche", 65363: "droite",                   # Linux
    16777235: "haut", 16777237: "bas", 16777234: "gauche", 16777236: "droite",       # Linux (Qt)
    63232: "haut", 63233: "bas", 63234: "gauche", 63235: "droite",                   # macOS
    13: "entree", 10: "entree", 65293: "entree", 65421: "entree", 16777220: "entree", 16777221: "entree",
}
F1 = {7340032, 65470, 16777264, 63236}
# clavier AZERTY : les touches 1 à 0 sans Maj donnent & é " ' ( - è _ ç à
AZERTY = {ord("&"): "1", 233: "2", ord('"'): "3", ord("'"): "4", ord("("): "5", ord("-"): "6", 232: "7",
          ord("_"): "8", 231: "9", 224: "0"}
OPTIONS_CHIFFRES = {"1": "detection", "2": "filtre", "3": "visage", "4": "parties", "5": "sourire",
                    "6": "mouvement", "7": "pouvoir", "8": "effet", "9": "fond", "0": "derriere"}
CHOIX_SUIVANT = {"u": "univers", "f": "filtre", "v": "visage", "p": "parties", "n": "sourire", "o": "mouvement",
                 "w": "pouvoir", "e": "effet", "z": "fond"}
BASCULES = {"j": "jeu", "g": "gestes", "t": "selfie", "c": "comparer"}


def normaliser(code):
    """Code de touche commun aux systèmes : flèches et F1 gardés, sinon caractère (0-255) ;
    les autres touches spéciales (Maj, Ctrl...) sont ignorées."""
    if code == -1 or code in FLECHES or code in F1:
        return code
    bas = code & 0xFFFF
    if bas in FLECHES or bas in F1 or bas < 256:
        return bas
    return -1


def choisir_fichier_video():
    """Boîte de dialogue pour choisir la vidéo (tkinter), sinon vidéo par défaut."""
    try:
        import tkinter
        from tkinter import filedialog
        racine = tkinter.Tk()
        racine.withdraw()
        chemin = filedialog.askopenfilename(title="Choisir une vidéo", initialdir=os.path.join(DOSSIER, "medias"),
                                            filetypes=[("Vidéos", "*.mp4 *.avi *.mov *.mkv"), ("Tous", "*.*")])
        racine.destroy()
        if chemin:
            return chemin
    except Exception:
        pass
    return VIDEO_PAR_DEFAUT


def accueil():
    """Écran de départ : renvoie ('webcam', 0), ('video', chemin) ou None."""
    image, boutons = ecran_accueil(auteurs=AUTEURS)
    choix = {}

    def souris(evenement, x, y, flags, param):
        if evenement == cv2.EVENT_LBUTTONDOWN:
            for nom, (x0, y0, x1, y1) in boutons.items():
                if x0 <= x <= x1 and y0 <= y <= y1:
                    choix["source"] = nom

    cv2.namedWindow(FENETRE, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(FENETRE, image.shape[1], image.shape[0])
    cv2.setMouseCallback(FENETRE, souris)
    while "source" not in choix:
        cv2.imshow(FENETRE, image)
        touche = cv2.waitKey(30) & 0xFF
        if touche in (ord("1"), ord("&")):
            choix["source"] = "webcam"
        elif touche in (ord("2"), 233):
            choix["source"] = "video"
        elif touche in (ord("q"), 27):
            return None
        if cv2.getWindowProperty(FENETRE, cv2.WND_PROP_VISIBLE) < 1:
            return None
    if choix["source"] == "webcam":
        return "webcam", 0
    return "video", choisir_fichier_video()


class Application:
    def __init__(self, source, valeur):
        self.source = source
        if source == "webcam":
            api = cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY   # ouverture plus rapide sous Windows
            self.capture = cv2.VideoCapture(int(valeur), api)
            self.miroir = True                  # comme dans un miroir : plus naturel
            self.fps_source = 0
        else:
            self.capture = cv2.VideoCapture(valeur)
            self.miroir = False
            self.fps_source = self.capture.get(cv2.CAP_PROP_FPS) or 25
        if not self.capture.isOpened():
            raise RuntimeError("Impossible d'ouvrir la source : %s %s" % (source, valeur))
        self.nom_source = "Webcam" if source == "webcam" else os.path.basename(str(valeur))

        self.traitement = Traitement(DOSSIER)
        self.menu = Menu(self.traitement, {"tout": self.tout_basculer, "aide": self.basculer_aide,
                                           "photo": self.demander_photo, "rec": self.demander_enregistrement})
        self.selfie = photo.Selfie()
        self.aide = False
        self.afficher_masques = False
        self.fenetre_masques_ouverte = False
        self.enregistreur, self.taille_enregistrement, self.debut_enregistrement = None, None, 0
        self.photo_demandee = self.enregistrement_demande = False
        self.fps, self.duree = 0.0, 0.0
        self.lignes_etat, self.prochaine_mise_a_jour = [], 0.0
        self.message, self.fin_message = "", 0.0
        self.capture_fond_a = None              # instant où le fond sera capturé (touche B)
        self.derniere_image = None
        self.coupure = 0.5                      # séparation avant / après (fraction de la largeur)
        self.glisser = False
        self.decalage_video = LARGEUR_MENU
        self.horloge = time.time                # remplacée par un temps simulé dans demo_automatique.py
        self.debut = self.horloge()
        self.sortie = None

    # --- actions -----------------------------------------------------------------------------
    def tout_basculer(self):
        a = self.traitement.etat.actif
        tout_actif = all(a[k] for k in ("filtre", "visage", "parties", "sourire", "mouvement", "pouvoir", "effet"))
        self.traitement.tout(not tout_actif)
        self.afficher_message("Tout désactivé" if tout_actif else "Tout activé")

    def basculer_aide(self):
        self.aide = not self.aide

    def demander_photo(self):
        self.photo_demandee = True

    def demander_enregistrement(self):
        self.enregistrement_demande = True

    def afficher_message(self, texte, duree=2.0):
        self.message, self.fin_message = texte, self.horloge() + duree

    def resume_reglages(self):
        t, a = self.traitement, self.traitement.etat.actif
        actifs = ["%s : %s" % (cle, t.nom(cle)) for cle in ("filtre", "visage", "parties", "sourire", "mouvement",
                                                           "pouvoir", "effet", "fond") if a[cle]]
        return "univers : %s ; %s" % (t.nom("univers"), " ; ".join(actifs) or "aucun effet")

    def capture_ecran(self, fenetre, sortie):
        """Fenêtre complète, image traitée, mosaïque et chaque masque séparément (PNG signés)."""
        os.makedirs(os.path.join(DOSSIER, "captures"), exist_ok=True)
        base = os.path.join(DOSSIER, "captures", time.strftime("capture_%Y%m%d_%H%M%S"))
        details = self.resume_reglages()
        photo.enregistrer(base + "_ecran.png", fenetre, details)
        photo.enregistrer(base + "_image.png", self.traitement.image_propre, details)
        photo.enregistrer(base + "_masques.png", self.traitement.mosaique(1200), details)
        for k, (titre, m) in enumerate(self.traitement.tous_les_masques().items()):
            nom = "".join(c if c.isalnum() else "_" for c in sans_accents(titre).lower())
            if m.ndim == 2:
                m = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
            photo.enregistrer("%s_%d_%s.png" % (base, k + 1, nom), m, details)
        self.afficher_message("Capture + masques enregistrés dans captures/")

    def enregistrer_selfie(self, sortie):
        os.makedirs(os.path.join(DOSSIER, "captures"), exist_ok=True)
        chemin = os.path.join(DOSSIER, "captures", time.strftime("selfie_%Y%m%d_%H%M%S.png"))
        univers = self.traitement.nom("univers")
        legende = "Selfie - univers " + univers if univers != "Aucun" else "Selfie !"
        photo.enregistrer(chemin, photo.polaroid(sortie, legende), self.resume_reglages())
        self.afficher_message("Selfie enregistré dans captures/")

    def basculer_enregistrement(self, fenetre):
        if self.enregistreur is None:
            os.makedirs(os.path.join(DOSSIER, "enregistrements"), exist_ok=True)
            chemin = os.path.join(DOSSIER, "enregistrements", time.strftime("demo_%Y%m%d_%H%M%S.mp4"))
            fps = self.fps_source if self.fps_source else max(10, min(30, round(self.fps)))
            h, w = fenetre.shape[:2]
            self.enregistreur = cv2.VideoWriter(chemin, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
            self.taille_enregistrement = (w, h)
            self.debut_enregistrement = self.horloge()
            self.afficher_message("Enregistrement en cours...")
        else:
            self.enregistreur.release()
            self.enregistreur = None
            self.afficher_message("Vidéo enregistrée dans enregistrements/")

    # --- souris et clavier -------------------------------------------------------------------
    def souris(self, evenement, x, y, flags, param):
        if self.menu.visible and x < LARGEUR_MENU:
            if evenement == cv2.EVENT_LBUTTONDOWN:
                self.menu.clic(x, y)
            elif evenement == cv2.EVENT_RBUTTONDOWN:
                self.menu.clic(x, y, droit=True)
            return
        if evenement == cv2.EVENT_LBUTTONDOWN and self.aide:
            self.aide = False
            return
        if not self.traitement.etat.actif["comparer"]:
            return
        if evenement == cv2.EVENT_LBUTTONDOWN:
            self.glisser = True
        elif evenement == cv2.EVENT_LBUTTONUP:
            self.glisser = False
        if self.glisser or evenement == cv2.EVENT_LBUTTONDOWN:
            self.coupure = float(np.clip((x - self.decalage_video) / LARGEUR_VIDEO, 0.0, 1.0))

    def clavier(self, code):
        t = self.traitement
        e = t.etat
        if code in FLECHES:
            self.menu.clavier(FLECHES[code])
            return
        if code in F1:
            self.basculer_aide()
            return
        touche = code & 0xFF
        touche = ord(AZERTY[touche]) if touche in AZERTY else touche
        c = chr(touche).lower()
        if c in OPTIONS_CHIFFRES:
            t.basculer(OPTIONS_CHIFFRES[c])
        elif c in CHOIX_SUIVANT:
            t.changer(CHOIX_SUIVANT[c], 1)
            if c == "u":
                self.afficher_message("Univers : " + t.nom("univers"))
        elif c in BASCULES:
            t.basculer(BASCULES[c])
        elif c == "a":
            self.tout_basculer()
        elif c == " ":
            e.declencher = 15
        elif c == "k":
            self.menu.regler_sourire(-1)
        elif c == "l":
            self.menu.regler_sourire(1)
        elif c == "<":
            self.menu.regler_mouvement(-1)
        elif c == ">":
            self.menu.regler_mouvement(1)
        elif c == "h":
            self.menu.visible = not self.menu.visible
        elif c == "i":
            self.miroir = not self.miroir
        elif c == "m":
            self.afficher_masques = not self.afficher_masques
        elif c == "b":
            self.capture_fond_a = self.horloge() + 3
        elif c == "x":
            t.fond_capture = None
            self.afficher_message("Fond oublié : retour à la silhouette")
        elif c == "s":
            self.photo_demandee = True
        elif c == "r":
            self.enregistrement_demande = True
        elif c == "?":
            self.basculer_aide()

    # --- affichage -----------------------------------------------------------------------------
    def infos(self):
        """Texte d'état du panneau, mis à jour 4 fois par seconde (sinon il clignoterait)."""
        maintenant = self.horloge()
        if maintenant >= self.prochaine_mise_a_jour:
            self.prochaine_mise_a_jour = maintenant + 0.25
            d = self.traitement.detecteur
            v = d.visage_principal()
            yeux = ("détectés" if v.yeux_detectes else "estimés") if v else "-"
            self.lignes_etat = [
                "%s · %d im/s · traitement %d ms" % (self.nom_source, round(self.fps), round(self.duree * 1000)),
                "Visages : %d · yeux %s · masque : %s" % (len(d.visages_confirmes()), yeux,
                                                          self.traitement.detourage.methode),
                "Sourire : %s · mouvement : %.2f · fond : %s" % (
                    "OUI" if (v and v.sourire) else "non", v.mouvement if v else 0.0,
                    "capturé" if self.traitement.fond_capture is not None else "non"),
            ]
        return {"rec": self.enregistreur is not None, "etat": self.lignes_etat}

    def hud(self, video, t):
        """Éléments d'interface dessinés sur la vidéo (après agrandissement : texte net)."""
        h, w = video.shape[:2]
        if self.traitement.etat.actif["comparer"]:
            x = int(self.coupure * w)
            cv2.line(video, (x, 0), (x, h), (255, 255, 255), 2, cv2.LINE_AA)
            cv2.circle(video, (x, h // 2), 14, (255, 255, 255), -1, cv2.LINE_AA)
            ecrire(video, "‹ ›", x, h // 2 - 10, 14, (60, 40, 30), True, ancre="centre")
            ecrire(video, "AVANT", x - 22, h // 2 - 12, 20, (255, 255, 255), True, 2, "droite")
            ecrire(video, "APRÈS", x + 22, h // 2 - 12, 20, (255, 255, 255), True, 2)
        self.selfie.dessiner(video, t, self.traitement.etat.actif["selfie"])
        if self.capture_fond_a is not None:
            reste = self.capture_fond_a - self.horloge()
            bulle_message(video, "Sortez du champ : capture du fond dans %d s" % (int(reste) + 1), 14)
        message = self.message if self.horloge() < self.fin_message else self.traitement.message
        bulle_message(video, message)
        if self.enregistreur is not None:
            duree = int(self.horloge() - self.debut_enregistrement)
            cv2.circle(video, (w - 110, 26), 9, (0, 0, 255), -1, cv2.LINE_AA)
            ecrire(video, "REC %02d:%02d" % (duree // 60, duree % 60), w - 94, 15, 16, (60, 60, 255), True, 2)
        if not self.menu.visible:
            ecrire(video, "H : menu   ? : aide", 10, 8, 14, (255, 255, 255), True, 2)
        if self.aide:
            dessiner_aide(video)

    # --- une image ----------------------------------------------------------------------------
    def etape(self):
        """Lit une image, la traite et renvoie l'image de la fenêtre (menu + vidéo),
        ou None si la source est terminée."""
        ok, image = self.capture.read()
        if not ok:
            if self.source != "video":
                print("Plus d'image de la webcam")
                return None
            self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)          # vidéo lue en boucle
            ok, image = self.capture.read()
            if not ok:
                return None
        if self.miroir:
            image = cv2.flip(image, 1)
        if image.shape[1] > LARGEUR_MAX:
            image = cv2.resize(image, (LARGEUR_MAX, round(image.shape[0] * LARGEUR_MAX / image.shape[1])),
                               interpolation=cv2.INTER_AREA)
        self.derniere_image = image
        if self.capture_fond_a is not None and self.horloge() >= self.capture_fond_a:
            self.traitement.capturer_fond(image)
            self.capture_fond_a = None
            self.afficher_message("Fond capturé : masque par différence (TD4)")

        t = self.horloge() - self.debut
        t0 = time.time()
        sortie = self.traitement.traiter(image, t)
        self.duree = 0.9 * self.duree + 0.1 * (time.time() - t0)
        self.sortie = sortie

        for action in self.traitement.actions:          # boutons virtuels
            if action == "univers":
                self.traitement.changer("univers", 1)
                self.afficher_message("Univers : " + self.traitement.nom("univers"))
            elif action == "photo":
                self.photo_demandee = True
        if self.selfie.mettre_a_jour(self.traitement.etat.actif["selfie"], self.traitement.sourire, t):
            self.enregistrer_selfie(self.traitement.image_propre)
        image_finale = sortie
        if self.traitement.etat.actif["comparer"]:
            x = int(self.coupure * sortie.shape[1])
            image_finale = sortie.copy()
            image_finale[:, :x] = image[:, :x]

        hauteur = 2 * round(sortie.shape[0] * LARGEUR_VIDEO / sortie.shape[1] / 2)    # paire (vidéo H.264)
        video = cv2.resize(image_finale, (LARGEUR_VIDEO, hauteur), interpolation=cv2.INTER_LINEAR)
        self.hud(video, t)
        if self.menu.visible:
            self.decalage_video = LARGEUR_MENU
            return np.hstack([self.menu.panneau(video.shape[0], self.infos()), video])
        self.decalage_video = 0
        return video

    # --- boucle principale -----------------------------------------------------------------------
    def lancer(self):
        cv2.namedWindow(FENETRE, cv2.WINDOW_NORMAL)
        cv2.setMouseCallback(FENETRE, self.souris)
        precedent = time.time()
        taille_fenetre = None
        while True:
            fenetre = self.etape()
            if fenetre is None:
                break
            if fenetre.shape[:2] != taille_fenetre:
                taille_fenetre = fenetre.shape[:2]
                cv2.resizeWindow(FENETRE, fenetre.shape[1], fenetre.shape[0])
            cv2.imshow(FENETRE, fenetre)
            if self.afficher_masques:
                cv2.imshow(FENETRE_MASQUES, self.traitement.mosaique(960))
                self.fenetre_masques_ouverte = True
            elif self.fenetre_masques_ouverte:
                cv2.destroyWindow(FENETRE_MASQUES)
                self.fenetre_masques_ouverte = False
            if self.photo_demandee:
                self.photo_demandee = False
                self.capture_ecran(fenetre, self.sortie)
            if self.enregistrement_demande:
                self.enregistrement_demande = False
                self.basculer_enregistrement(fenetre)
            if self.enregistreur is not None:
                if (fenetre.shape[1], fenetre.shape[0]) != self.taille_enregistrement:
                    fenetre = cv2.resize(fenetre, self.taille_enregistrement)
                self.enregistreur.write(fenetre)

            # images par seconde, et respect de la vitesse d'une vidéo enregistrée
            duree = time.time() - precedent
            attente = max(1, int(1000 / self.fps_source - duree * 1000)) if self.fps_source else 1
            code = normaliser(cv2.waitKeyEx(attente))
            maintenant = time.time()
            self.fps = 0.9 * self.fps + 0.1 / max(maintenant - precedent, 1e-3)
            precedent = maintenant

            if code in (ord("q"), ord("Q"), 27) or cv2.getWindowProperty(FENETRE, cv2.WND_PROP_VISIBLE) < 1:
                break
            if code != -1:
                self.clavier(code)

        if self.enregistreur is not None:
            self.enregistreur.release()
        self.capture.release()
        cv2.destroyAllWindows()


def main():
    args = sys.argv[1:]
    if args and args[0] == "--webcam":
        choix = ("webcam", args[1] if len(args) > 1 else 0)
    elif args and args[0] == "--video":
        choix = ("video", args[1] if len(args) > 1 else VIDEO_PAR_DEFAUT)
    else:
        choix = accueil()
    if choix is None:
        return
    try:
        Application(*choix).lancer()
    except RuntimeError as erreur:
        print(erreur)
        if choix[0] == "webcam":
            print("Webcam indisponible : essayez  python main.py --video", VIDEO_PAR_DEFAUT)


if __name__ == "__main__":
    main()
