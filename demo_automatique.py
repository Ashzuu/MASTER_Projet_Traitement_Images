# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Génération automatique de la vidéo de démonstration, sans webcam ni écran.

La vidéo enregistrée est traitée par la même application que main.py
(Application.etape : menu, traitement, affichage) ; les actions de l'utilisateur
(clics dans le menu et touches du clavier) sont rejouées selon un scénario, avec un
curseur visible et une légende. Le temps est simulé (30 images par seconde), si bien
que la vidéo obtenue a la vitesse normale quelle que soit la vitesse de l'ordinateur.

Usage : python demo_automatique.py [video_entree.mp4] [video_sortie.mp4]
(encodage H.264 avec ffmpeg s'il est installé, sinon OpenCV en mp4v)
"""
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np

from main import AUTEURS, VIDEO_PAR_DEFAUT, Application
from menu import LARGEUR as LARGEUR_MENU, Menu, ecran_accueil
from texte import ecrire

FPS = 30
DOSSIER = os.path.dirname(os.path.abspath(__file__))


# --- positions des éléments du menu (coordonnées dans la fenêtre) -------------------------------
def ligne(k, ou="nom"):
    y = Menu.HAUT + k * Menu.LIGNE + 11
    return {"case": 14, "nom": 110, "precedent": 271, "suivant": 290, "moins": 253, "plus": 279}[ou], y


def bouton(j):
    largeur = (LARGEUR_MENU - 12 - 3 * 4) // 4
    return 6 + j * (largeur + 4) + largeur // 2, Menu.HAUT + 18 * Menu.LIGNE + 18


U, DET, FIL, INT, VIS, PAR, SOU, MOU, POU, EFF, FON, DER, JEU, GES, SEL, CMP, SSO, SMO = range(18)


class Scenario:
    """Liste chronologique d'événements : (instant, type, valeur, légende)."""

    def __init__(self, debut):
        self.t = debut
        self.evenements = []

    def ajouter(self, duree, type_=None, valeur=None, legende=None):
        self.evenements.append((self.t, type_, valeur, legende))
        self.t += duree

    def clic(self, duree, position, legende=None):
        self.ajouter(duree, "clic", position, legende)

    def touche(self, duree, caractere, legende=None):
        self.ajouter(duree, "touche", caractere, legende)


def ecrire_scenario(app, debut):
    s = Scenario(debut)
    t = app.traitement
    noms = t.catalogues
    s.ajouter(3.5, legende="Détection : visage, yeux (bleu), nez et bouche estimés, axe de la tête, jauge du sourire")
    # --- filtres ---
    s.clic(1.6, ligne(FIL, "case"), "Q2a · Filtre sur l'image entière : " + noms["filtre"][0])
    for k in range(1, len(noms["filtre"])):
        s.clic(1.1, ligne(FIL, "suivant"), "Q2a · Filtre : " + noms["filtre"][k])
        if noms["filtre"][k] == "Hologramme":
            for _ in range(5):
                s.clic(0.35, ligne(INT, "moins"), "Intensité réglable : mélange avec l'image d'origine")
            s.ajouter(0.6, legende="Intensité du filtre : 50 %")
            for _ in range(5):
                s.clic(0.25, ligne(INT, "plus"), "Intensité du filtre : retour à 100 %")
    s.clic(0.8, ligne(FIL, "case"), "Filtre désactivé")
    # --- accessoires ---
    s.clic(1.0, ligne(VIS, "case"), "Q2b · Accessoire sur le visage : " + noms["visage"][0])
    for nom in noms["visage"][1:]:
        s.clic(1.0, ligne(VIS, "suivant"), "Q2b · Visage : %s (suit la position, la taille et l'inclinaison)" % nom)
    s.clic(0.6, ligne(VIS, "case"))
    s.clic(1.0, ligne(PAR, "case"), "Q2b · Yeux / nez / bouche : " + noms["parties"][0])
    for nom in noms["parties"][1:]:
        s.clic(1.0, ligne(PAR, "suivant"), "Q2b · Yeux / nez / bouche : " + nom)
    s.clic(0.6, ligne(PAR, "case"))
    # --- animations ---
    for _ in range(4):
        s.clic(0.3, ligne(SMO, "moins"), "L'acteur bouge peu : seuil du mouvement abaissé")
    s.clic(1.4, ligne(MOU, "case"), "Q2c · La tête bouge → des oiseaux traversent de droite à gauche")
    s.touche(1.4, " ", "Espace : déclenchement manuel (sourire + mouvement)")
    k = noms["mouvement"].index("Oiseaux")
    for nom in noms["mouvement"][k + 1:]:
        s.clic(0.3, ligne(MOU, "suivant"), "Q2c · Tête bouge → " + nom)
        s.touche(1.6, " ", "Q2c · Tête bouge → " + nom)
    s.clic(0.5, ligne(MOU, "case"))
    for _ in range(4):
        s.clic(0.3, ligne(SSO, "moins"), "L'acteur sourit peu : détection du sourire plus sensible")
    s.clic(0.4, ligne(SOU, "case"), "Q2c · Sourire → la neige tombe derrière la personne")
    s.touche(1.8, " ", "Q2c · Sourire → " + noms["sourire"][0])
    for nom in noms["sourire"][1:7]:
        s.clic(0.3, ligne(SOU, "suivant"), "Q2c · Sourire → " + nom)
        s.touche(1.6, " ", "Q2c · Sourire → " + nom)
    s.clic(0.2, ligne(SOU, "precedent"), "Q2c · Sourire → " + noms["sourire"][5])
    s.touche(0.1, " ")
    s.clic(2.2, ligne(DER, "case"), "Sans le masque de la personne, les objets passent devant elle")
    s.touche(0.1, " ")
    s.clic(2.4, ligne(DER, "case"), "Avec le masque (GrabCut), ils passent derrière")
    s.clic(0.5, ligne(SOU, "case"))
    # --- pouvoirs ---
    s.clic(0.3, ligne(POU, "case"), "Bonus · Pouvoir déclenché par le sourire : " + noms["pouvoir"][0])
    s.touche(2.2, " ")
    for nom in noms["pouvoir"][1:]:
        s.clic(0.3, ligne(POU, "suivant"), "Bonus · Pouvoir : " + nom)
        s.touche(2.2, " ")
    s.clic(0.5, ligne(POU, "case"))
    # --- effets sur le visage ---
    s.clic(1.7, ligne(EFF, "case"), "Bonus · Effet sur le visage : " + noms["effet"][0])
    for nom in noms["effet"][1:]:
        s.clic(1.7, ligne(EFF, "suivant"), "Bonus · Effet sur le visage : " + nom)
    s.clic(0.5, ligne(EFF, "case"))
    # --- fonds virtuels ---
    s.clic(2.0, ligne(FON, "case"), "Bonus · Fond virtuel (détourage GrabCut) : " + noms["fond"][0])
    for nom in noms["fond"][1:]:
        s.clic(2.0, ligne(FON, "suivant"), "Bonus · Fond virtuel : " + nom + " (le fond bouge avec la tête)")
    s.clic(0.5, ligne(FON, "case"))
    # --- univers ---
    for nom in noms["univers"][1:]:
        s.touche(0.4, "u", "Bonus · Univers « %s » : tout se règle en un clic (touche U)" % nom)
        s.touche(2.6, " ", "Bonus · Univers « %s » : tout se règle en un clic (touche U)" % nom)
    s.touche(0.8, "u", "Univers « Aucun » : retour à l'image de départ")
    # --- tout en même temps ---
    s.ajouter(0.6, "univers", "Pirate", "Univers « Pirate »...")
    s.clic(0.3, bouton(0), "Q3 · Tous les traitements en même temps (bouton Tout / touche A)")
    s.touche(3.4, " ", "Q3 · Tous les traitements en même temps (bouton Tout / touche A)")
    s.ajouter(4.5, "masques", None, "Touche M : fenêtre avec tous les masques générés")
    s.clic(0.8, bouton(0), "Tout désactivé")
    # --- avant / après ---
    s.ajouter(0.4, "univers", "Pirate", "Avant / après (touche C) : on fait glisser la séparation")
    s.touche(0.1, "c", "Avant / après (touche C) : on fait glisser la séparation")
    s.ajouter(3.6, "glisser", (0.25, 0.8), "Avant / après (touche C) : on fait glisser la séparation")
    s.touche(0.5, "c")
    s.touche(0.5, "u", "Univers « Sorcier »")
    # --- mini-jeu ---
    s.touche(11.0, "j", "Bonus · Mini-jeu : attraper les étoiles avec la tête (x2 en souriant)")
    s.touche(0.6, "j")
    # --- selfie ---
    s.touche(0.4, "t", "Bonus · Selfie automatique au sourire (photo signée par tatouage invisible, TD3)")
    s.touche(4.4, " ", "Bonus · Selfie automatique au sourire (photo signée par tatouage invisible, TD3)")
    s.touche(0.4, "t")
    # --- aide ---
    s.touche(3.6, "?", "Touche ? ou F1 : aide avec toutes les commandes")
    s.touche(0.4, "?")
    s.ajouter(0.0, "fin")
    return s.evenements, s.t


def curseur(img, pos, clic):
    x, y = int(pos[0]), int(pos[1])
    if clic > 0:                        # onde du clic
        cv2.circle(img, (x, y), int(8 + 18 * (1 - clic)), (0, 255, 255), 2, cv2.LINE_AA)
    pts = np.array([[x, y], [x, y + 22], [x + 6, y + 17], [x + 11, y + 27], [x + 15, y + 25], [x + 10, y + 15],
                    [x + 17, y + 15]], np.int32)
    cv2.fillPoly(img, [pts], (255, 255, 255), cv2.LINE_AA)
    cv2.polylines(img, [pts], True, (0, 0, 0), 1, cv2.LINE_AA)


def legende(img, texte):
    if not texte:
        return
    h, w = img.shape[:2]
    zone = img[h - 40:h - 6, LARGEUR_MENU + 10:w - 10]
    cv2.addWeighted(zone, 0.35, np.zeros_like(zone), 0.65, 0, zone)
    ecrire(img, texte, (LARGEUR_MENU + w) // 2, h - 34, 17, (120, 230, 255), True, 0, "centre")


def touche_affichee(img, caractere):
    nom = {" ": "Espace", "?": "?"}.get(caractere, caractere.upper())
    w = img.shape[1]
    cv2.rectangle(img, (w - 150, 52), (w - 14, 84), (40, 30, 25), -1)
    cv2.rectangle(img, (w - 150, 52), (w - 14, 84), (110, 215, 255), 1, cv2.LINE_AA)
    ecrire(img, "Touche  " + nom, w - 82, 58, 16, (255, 255, 255), True, 0, "centre")


def main():
    entree = sys.argv[1] if len(sys.argv) > 1 else VIDEO_PAR_DEFAUT
    sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DOSSIER, "Demo_Projet.mp4")
    app = Application("video", entree)
    n = [0]
    app.horloge = lambda: n[0] / FPS
    app.debut = 0.0
    app.fps = FPS
    duree_accueil, duree_fin = 3.0, 4.0
    evenements, fin = ecrire_scenario(app, duree_accueil)

    premiere = app.etape()                      # taille de la fenêtre
    H, W = premiere.shape[:2]
    app.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
    if shutil.which("ffmpeg"):
        encodeur = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                     "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                                     "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", sortie],
                                    stdin=subprocess.PIPE)
        ecrire_image = lambda img: encodeur.stdin.write(img.tobytes())
    else:
        writer = cv2.VideoWriter(sortie, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
        ecrire_image = writer.write

    accueil, boutons = ecran_accueil(W, H, AUTEURS)
    x0, y0, x1, y1 = boutons["video"]
    pos = np.array([W * 0.5, H * 0.85])
    texte, clic, prochain = "", 0.0, 0
    touche, fin_touche = "", 0.0
    masques_jusqua, glisser = 0.0, None
    total = int((fin + duree_fin) * FPS)
    for i in range(total):
        n[0] = i
        t = i / FPS
        if t < duree_accueil:                       # écran d'accueil + clic sur « Vidéo enregistrée »
            img = accueil.copy()
            cible = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
            a = min(1.0, t / 2.0)
            p = pos + (cible - pos) * (3 * a * a - 2 * a ** 3)
            if t > 2.3:
                cv2.rectangle(img, (x0, y0), (x1, y1), (0, 255, 255), 4)
            curseur(img, p, max(0, 1 - (t - 2.3) * 3) if t > 2.3 else 0)
            ecrire_image(img)
            if t + 1 / FPS >= duree_accueil:
                pos = p
            continue
        if t >= fin:                                # écran de fin
            img = np.full((H, W, 3), (68, 42, 31), np.uint8)
            for k, (ligne_fin, taille) in enumerate([("Projet Traitement d'images", 40), (AUTEURS, 24),
                                                       ("M1 Informatique en alternance · Université Lyon 2", 18),
                                                       ("Merci !", 30)]):
                ecrire(img, ligne_fin, W // 2, 150 + 70 * k, taille, (255, 255, 255), k in (0, 3), 0, "centre")
            ecrire_image(img)
            continue

        # événements du scénario
        while prochain < len(evenements) and t >= evenements[prochain][0]:
            _, type_, valeur, texte_ev = evenements[prochain]
            if texte_ev is not None:
                texte = texte_ev
            if type_ == "clic":
                app.souris(cv2.EVENT_LBUTTONDOWN, valeur[0], valeur[1], 0, None)
                clic = 1.0
            elif type_ == "touche":
                app.clavier(ord(valeur))
                touche, fin_touche = valeur, t + 1.0
            elif type_ == "masques":
                masques_jusqua = evenements[prochain + 1][0]
            elif type_ == "univers":
                app.traitement.appliquer_univers(app.traitement.catalogues["univers"].index(valeur))
            elif type_ == "glisser":
                glisser = (t, evenements[prochain + 1][0], valeur)
            prochain += 1
        # le curseur rejoint le prochain clic en 0,4 s
        if prochain < len(evenements) and evenements[prochain][1] == "clic":
            t_clic, _, cible, _ = evenements[prochain]
            reste = t_clic - t
            if reste <= 0.4:
                a = 1 - reste / 0.4
                pos = pos + (np.array(cible, float) - pos) * min(1.0, a * a * (3 - 2 * a) + 0.15)
        if glisser is not None:                     # séparation avant / après déplacée à la souris
            t0, t1, (c0, c1) = glisser
            if t <= t1:
                a = (t - t0) / max(t1 - t0, 1e-3)
                c = c0 + (c1 - c0) * (0.5 - 0.5 * np.cos(np.pi * 2 * a))
                app.coupure = float(c)
                pos = np.array([LARGEUR_MENU + c * (W - LARGEUR_MENU), H * 0.55])
            else:
                glisser = None

        img = app.etape()
        if t < masques_jusqua:                      # fenêtre « Masques »
            mosaique = app.traitement.mosaique(960)
            f = min((H - 50) / mosaique.shape[0], W / mosaique.shape[1])
            mosaique = cv2.resize(mosaique, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            img = np.full((H, W, 3), (30, 20, 15), np.uint8)
            xm = (W - mosaique.shape[1]) // 2
            img[4:4 + mosaique.shape[0], xm:xm + mosaique.shape[1]] = mosaique
        else:
            curseur(img, pos, clic)
            if t < fin_touche:
                touche_affichee(img, touche)
        legende(img, texte)
        clic = max(0.0, clic - 0.1)
        ecrire_image(img)
        if i % 300 == 0:
            print("%.0f s / %.0f s" % (t, total / FPS), flush=True)

    if shutil.which("ffmpeg"):
        encodeur.stdin.close()
        encodeur.wait()
    else:
        writer.release()
    app.capture.release()
    print("Vidéo de démonstration :", sortie)


if __name__ == "__main__":
    main()
