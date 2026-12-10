# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Détection et suivi du visage, des yeux, du sourire et des mouvements de la tête
(classifieurs en cascade de Haar, méthode de Viola-Jones, comme au TD6).
"""
import math
import os
from collections import deque

import cv2
import numpy as np

DOSSIER = os.path.dirname(os.path.abspath(__file__))


def chemin_cascade(nom):
    """Fichier xml du classifieur : celui installé avec OpenCV (cv2.data),
    sinon celui d'un dossier haarcascades/ à côté du programme."""
    try:
        chemin = os.path.join(cv2.data.haarcascades, nom)
        if os.path.exists(chemin):
            return chemin
    except AttributeError:
        pass
    return os.path.join(DOSSIER, "haarcascades", nom)


def charger_cascade(nom):
    cascade = cv2.CascadeClassifier(chemin_cascade(nom))
    if cascade.empty():
        raise FileNotFoundError("Classifieur introuvable : " + nom)
    return cascade


def lisser(ancien, nouveau, alpha):
    """Moyenne glissante exponentielle : réduit les tremblements d'une image à l'autre."""
    if ancien is None:
        return np.array(nouveau, dtype=float)
    return (1 - alpha) * np.asarray(ancien, dtype=float) + alpha * np.asarray(nouveau, dtype=float)


class Visage:
    """Un visage suivi d'une image à l'autre."""

    def __init__(self, rect):
        self.rect = np.array(rect, dtype=float)      # x, y, largeur, hauteur (lissés)
        self.yeux = None                             # [xg, yg, xd, yd] (lissés)
        self.yeux_detectes = False
        self.angle = 0.0                             # inclinaison de la tête (degrés)
        self.sourire = False
        self.rect_sourire = None
        self.historique_sourire = deque(maxlen=7)
        self.historique_centre = deque(maxlen=6)
        self.mouvement = 0.0
        self.bouge = False
        self.images_sans_detection = 0
        self.nb_detections = 1                       # nombre d'images où il a été vu
        self.rects_yeux = []
        self.yeux_relatifs = None                    # position des yeux dans le rectangle du visage

    def confirme(self):
        """Un visage n'est pris en compte qu'après 3 détections : les fausses détections
        (souvent sur une seule image) sont ainsi ignorées."""
        return self.nb_detections >= 3

    # --- points du visage, calculés à partir des yeux ----------------------
    def centre(self):
        x, y, w, h = self.rect
        return np.array([x + w / 2, y + h / 2])

    def milieu_yeux(self):
        xg, yg, xd, yd = self.yeux
        return np.array([(xg + xd) / 2, (yg + yd) / 2])

    def ecart_yeux(self):
        xg, yg, xd, yd = self.yeux
        return max(math.hypot(xd - xg, yd - yg), 1.0)

    def vers_le_bas(self):
        """Vecteur unitaire du haut vers le bas du visage (tient compte de l'inclinaison)."""
        a = math.radians(self.angle)
        return np.array([-math.sin(a), math.cos(a)])

    def point(self, distance_en_ecarts):
        """Point sur l'axe du visage, à une distance exprimée en écarts entre les yeux
        (négatif : vers le front ; positif : vers le menton)."""
        return self.milieu_yeux() + self.vers_le_bas() * distance_en_ecarts * self.ecart_yeux()


class Detecteur:
    # Proportions moyennes d'un visage dans le rectangle de Haar (mesurées au TD6)
    HAUTEUR_YEUX = 0.406
    ECART_YEUX = 0.364

    def __init__(self):
        self.cascade_visage = charger_cascade("haarcascade_frontalface_alt2.xml")
        self.cascade_yeux = charger_cascade("haarcascade_eye_tree_eyeglasses.xml")
        self.cascade_sourire = charger_cascade("haarcascade_smile.xml")
        self.largeur_detection = 480          # l'image est réduite pour aller plus vite
        self.sensibilite_sourire = 20         # minNeighbors : plus petit = plus sensible
        self.seuil_mouvement = 0.15           # déplacement (en largeurs de visage) sur 5 images
        self.visages = []
        self.compteur = 0                     # numéro de l'image analysée
        self.recherche_complete = True

    # ----------------------------------------------------------------------
    def analyser(self, image):
        gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gris = cv2.equalizeHist(gris)          # moins sensible à l'éclairage
        echelle = min(1.0, self.largeur_detection / gris.shape[1])
        petit = cv2.resize(gris, None, fx=echelle, fy=echelle) if echelle < 1 else gris
        self.compteur += 1
        # Recherche dans toute l'image une fois sur 8 (ou si aucun visage n'est suivi) ;
        # sinon seulement autour de la position précédente de chaque visage, avec une
        # taille proche : environ 8 fois plus rapide.
        self.recherche_complete = self.compteur % 8 == 0 or not self.visages
        if self.recherche_complete:
            min_taille = int(0.08 * petit.shape[1])
            rects = self.cascade_visage.detectMultiScale(petit, 1.15, 5, minSize=(min_taille, min_taille))
            rects = [np.array(r, dtype=float) / echelle for r in rects]
        else:
            rects = self._rechercher_autour(petit, echelle)
        rects = sorted(rects, key=lambda r: -r[2] * r[3])[:3]   # 3 visages au maximum

        self._associer(rects)
        for visage in self.visages:
            self._yeux(gris, visage)
            self._sourire(gris, visage)
            self._mouvement(visage)
        return self.visages_confirmes()

    def _rechercher_autour(self, petit, echelle):
        rects = []
        H, W = petit.shape
        for v in self.visages:
            x, y, w, h = v.rect * echelle
            x0, y0 = max(int(x - 0.5 * w), 0), max(int(y - 0.5 * h), 0)
            x1, y1 = min(int(x + 1.5 * w), W), min(int(y + 1.5 * h), H)
            if x1 - x0 < 20 or y1 - y0 < 20:
                continue
            trouves = self.cascade_visage.detectMultiScale(petit[y0:y1, x0:x1], 1.1, 5,
                                                           minSize=(int(0.7 * w), int(0.7 * w)),
                                                           maxSize=(int(1.4 * w) + 1, int(1.4 * w) + 1))
            for r in trouves:
                r = (np.array(r, dtype=float) + [x0, y0, 0, 0]) / echelle
                centre = r[:2] + r[2:] / 2
                if all(np.linalg.norm(centre - (q[:2] + q[2:] / 2)) > 0.3 * q[2] for q in rects):
                    rects.append(r)                      # pas deux fois le même visage
        return rects

    def visages_confirmes(self):
        return [v for v in self.visages if v.confirme()]

    def visage_principal(self):
        confirmes = self.visages_confirmes()
        return confirmes[0] if confirmes else None

    # --- suivi : on associe chaque détection au visage le plus proche --------
    def _associer(self, rects):
        restants = list(self.visages)
        nouveaux = []
        for r in rects:
            centre = r[:2] + r[2:] / 2
            meilleur, distance = None, None
            for v in restants:
                d = np.linalg.norm(v.centre() - centre)
                if d < 0.6 * v.rect[2] and (distance is None or d < distance):
                    meilleur, distance = v, d
            if meilleur is None:
                meilleur = Visage(r)
            else:
                restants.remove(meilleur)
                meilleur.rect = lisser(meilleur.rect, r, 0.45)
                meilleur.nb_detections += 1
            meilleur.images_sans_detection = 0
            nouveaux.append(meilleur)
        # un visage perdu est gardé quelques images (évite le clignotement)
        for v in restants:
            v.images_sans_detection += 1
            if v.images_sans_detection <= 6:
                nouveaux.append(v)
        nouveaux.sort(key=lambda v: -v.rect[2] * v.rect[3])
        self.visages = nouveaux

    # --- yeux : cherchés dans le haut du visage ---------------------------------
    def _yeux(self, gris, v):
        if self.compteur % 2 and v.yeux_relatifs is not None:
            # une image sur deux, on garde la position des yeux dans le rectangle du visage
            xf, yf, wf, hf = v.rect
            xg, yg, xd, yd = v.yeux_relatifs
            v.yeux = lisser(v.yeux, [xf + xg * wf, yf + yg * hf, xf + xd * wf, yf + yd * hf], 0.5)
            return
        x, y, w, h = v.rect.astype(int)
        y0, y1 = y + int(0.18 * h), y + int(0.58 * h)
        roi = gris[max(y0, 0):max(y1, 0), max(x, 0):max(x + w, 0)]
        estimation = [x + (0.5 - self.ECART_YEUX / 2) * w, y + self.HAUTEUR_YEUX * h,
                      x + (0.5 + self.ECART_YEUX / 2) * w, y + self.HAUTEUR_YEUX * h]
        v.rects_yeux = []
        paire = None
        if roi.size > 0 and v.images_sans_detection == 0:
            f = min(1.0, 180.0 / roi.shape[1])
            petit = cv2.resize(roi, None, fx=f, fy=f)
            yeux = self.cascade_yeux.detectMultiScale(petit, 1.1, 3, minSize=(18, 18))
            yeux = [np.array(e, dtype=float) / f + [x, max(y0, 0), 0, 0] for e in yeux]
            v.rects_yeux = yeux
            gauche = [e for e in yeux if e[0] + e[2] / 2 < x + w / 2]
            droite = [e for e in yeux if e[0] + e[2] / 2 >= x + w / 2]
            if gauche and droite:
                g = max(gauche, key=lambda e: e[2])
                d = max(droite, key=lambda e: e[2])
                cg, cd = g[:2] + g[2:] / 2, d[:2] + d[2:] / 2
                if 0.2 * w < cd[0] - cg[0] < 0.6 * w and abs(cd[1] - cg[1]) < 0.25 * w:
                    paire = [cg[0], cg[1], cd[0], cd[1]]
        v.yeux_detectes = paire is not None
        cible = paire if paire is not None else estimation
        xf, yf, wf, hf = v.rect
        v.yeux_relatifs = [(cible[0] - xf) / wf, (cible[1] - yf) / hf, (cible[2] - xf) / wf, (cible[3] - yf) / hf]
        v.yeux = lisser(v.yeux, cible, 0.5 if paire is not None else 0.25)
        xg, yg, xd, yd = v.yeux
        angle = math.degrees(math.atan2(yd - yg, xd - xg))
        v.angle = float(np.clip(lisser(v.angle, angle, 0.4), -35, 35))

    # --- sourire : cherché dans le bas du visage, confirmé sur plusieurs images -
    def _sourire(self, gris, v):
        x, y, w, h = v.rect.astype(int)
        x0, x1 = x + int(0.15 * w), x + int(0.85 * w)
        y0, y1 = y + int(0.58 * h), y + int(1.0 * h)
        roi = gris[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
        trouve = False
        v.rect_sourire = None
        if roi.size > 0 and v.images_sans_detection == 0:
            f = min(1.0, 140.0 / roi.shape[1])
            petit = cv2.resize(roi, None, fx=f, fy=f)
            s = self.cascade_sourire.detectMultiScale(petit, 1.3, self.sensibilite_sourire,
                                                      minSize=(int(0.35 * petit.shape[1]), int(0.18 * petit.shape[0])))
            if len(s):
                trouve = True
                r = np.array(max(s, key=lambda e: e[2]), dtype=float) / f
                v.rect_sourire = r + [max(x0, 0), max(y0, 0), 0, 0]
        v.historique_sourire.append(trouve)
        v.sourire = sum(v.historique_sourire) >= 4          # 4 images sur les 7 dernières

    # --- mouvement de la tête : déplacement du centre sur les 5 dernières images -
    def _mouvement(self, v):
        v.historique_centre.append(v.centre())
        if len(v.historique_centre) >= 2:
            deplacement = np.linalg.norm(v.historique_centre[-1] - v.historique_centre[0])
            v.mouvement = deplacement / max(v.rect[2], 1)
        v.bouge = v.mouvement > self.seuil_mouvement
