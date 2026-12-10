# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Masque de la personne (blanc = personne, noir = fond). Il sert à :
  - faire passer les animations derrière la personne ;
  - remplacer ou flouter le fond (fonds virtuels).

Trois méthodes :
  1. silhouette : estimée à partir du rectangle du visage (tête + cou + épaules) ;
  2. détourage précis : la silhouette sert à initialiser GrabCut (graphe + modèle de
     couleurs), qui suit les vrais contours des cheveux et des vêtements ;
  3. différence avec une image du fond sans personne (méthode du TD4, touche B).
"""
import cv2
import numpy as np


def tete(h, w, visage):
    """Ellipse de la tête (cheveux compris), à partir du rectangle du visage."""
    masque = np.zeros((h, w), np.uint8)
    if visage is not None:
        x, y, fw, fh = visage.rect
        cv2.ellipse(masque, (int(x + fw / 2), int(y + 0.45 * fh)), (int(0.62 * fw), int(0.8 * fh)),
                    visage.angle, 0, 360, 255, -1)
    return masque


def silhouette(h, w, visage):
    """Une ellipse pour la tête, un rectangle pour le cou et une grande ellipse pour les épaules."""
    masque = tete(h, w, visage)
    if visage is None:
        return masque
    x, y, fw, fh = visage.rect
    cx = int(x + fw / 2)
    cv2.rectangle(masque, (int(cx - 0.3 * fw), int(y + 0.8 * fh)), (int(cx + 0.3 * fw), int(y + 1.5 * fh)), 255, -1)
    cv2.ellipse(masque, (cx, int(y + 2.7 * fh)), (int(1.9 * fw), int(1.45 * fh)), 0, 0, 360, 255, -1)
    return masque


def masque_par_fond(image, fond, visage, seuil=30):
    """Méthode du TD4 : différence pixel à pixel avec une image du fond sans personne,
    nettoyée par morphologie (TD2) : ouverture (supprime les points isolés) puis
    fermeture (bouche les trous)."""
    diff = cv2.absdiff(cv2.GaussianBlur(image, (5, 5), 0), cv2.GaussianBlur(fond, (5, 5), 0))
    diff = diff.max(axis=2)
    _, masque = cv2.threshold(diff, seuil, 255, cv2.THRESH_BINARY)
    masque = cv2.morphologyEx(masque, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    masque = cv2.morphologyEx(masque, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    # on ne garde que les grandes zones (la personne), pas les petits changements isolés
    n, etiquettes, stats, _ = cv2.connectedComponentsWithStats(masque)
    grandes = np.zeros(n, np.uint8)
    grandes[1:] = np.where(stats[1:, cv2.CC_STAT_AREA] > 0.01 * masque.size, 255, 0)
    propre = grandes[etiquettes]
    # la tête fait toujours partie de la personne (même si sa couleur ressemble au fond)
    return cv2.bitwise_or(propre, tete(*masque.shape, visage))


def grabcut(image, approximation, largeur=200, iterations=2):
    """Détourage par GrabCut sur une image réduite (largeur 200 px, environ 25 ms).
    Initialisation à partir de la silhouette approchée :
      - loin de la silhouette : fond certain ;
      - bord de la silhouette (à l'intérieur ou à l'extérieur) : probable ;
      - coeur de la silhouette : personne certaine."""
    f = largeur / image.shape[1]
    petit = cv2.resize(image, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    s = cv2.resize(approximation, (petit.shape[1], petit.shape[0]), interpolation=cv2.INTER_NEAREST)
    if not s.any():
        return np.zeros(image.shape[:2], np.uint8)
    marques = np.full(s.shape, cv2.GC_BGD, np.uint8)
    large = cv2.dilate(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    coeur = cv2.erode(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    marques[large > 0] = cv2.GC_PR_BGD
    marques[s > 0] = cv2.GC_PR_FGD
    marques[coeur > 0] = cv2.GC_FGD
    modele_fond = np.zeros((1, 65), np.float64)
    modele_personne = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(petit, marques, None, modele_fond, modele_personne, iterations, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return approximation
    resultat = np.where((marques == cv2.GC_FGD) | (marques == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    resultat = cv2.morphologyEx(resultat, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.resize(resultat, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_LINEAR)


class Detourage:
    """Masque de la personne, image après image. GrabCut n'est recalculé qu'une image
    sur trois : entre deux calculs, le dernier masque est déplacé et mis à l'échelle
    comme le visage (le corps suit la tête)."""

    PERIODE = 3

    def __init__(self):
        self.dernier = None
        self.rect_reference = None
        self.compteur = 0
        self.methode = "silhouette"

    def masque(self, image, visage, fond_capture=None, precis=False):
        h, w = image.shape[:2]
        if fond_capture is not None and fond_capture.shape == image.shape:
            self.methode = "fond capturé (TD4)"
            return masque_par_fond(image, fond_capture, visage)
        approx = silhouette(h, w, visage)
        if not precis or visage is None:
            self.methode = "silhouette"
            self.dernier = None
            return approx
        self.methode = "GrabCut"
        if self.dernier is None or self.dernier.shape != (h, w) or self.compteur % self.PERIODE == 0:
            self.dernier = grabcut(image, approx)
            self.rect_reference = visage.rect.copy()
        self.compteur += 1
        # recalage du dernier masque sur la position actuelle du visage
        x0, y0, w0, _ = self.rect_reference
        x1, y1, w1, _ = visage.rect
        s = w1 / max(w0, 1)
        c0 = np.array([x0 + w0 / 2, y0])
        c1 = np.array([x1 + w1 / 2, y1])
        M = np.float32([[s, 0, c1[0] - s * c0[0]], [0, s, c1[1] - s * c0[1]]])
        return cv2.warpAffine(self.dernier, M, (w, h), flags=cv2.INTER_NEAREST)
