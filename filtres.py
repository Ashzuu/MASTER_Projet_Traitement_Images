# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Filtres appliqués à l'image entière.
"""
import cv2
import numpy as np

NOYAU_SEPIA = np.array([[0.272, 0.534, 0.131],        # noyau du TD4 (sorties B, G, R)
                        [0.349, 0.686, 0.168],
                        [0.393, 0.769, 0.189]])


def sepia(img):
    return cv2.transform(img, NOYAU_SEPIA)


def contraste(img):
    """Augmentation du contraste local (CLAHE) sur la luminance (espace Lab),
    pour ne pas modifier les couleurs, puis couleurs un peu plus vives."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(l)
    img = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=1.25)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def noir_et_blanc(img):
    return cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)


def negatif(img):
    return 255 - img                                   # TD1


def crayon(img):
    """Dessin au crayon (TD4), calculé en demi-taille : environ 4 fois plus rapide."""
    petit = cv2.resize(img, None, fx=0.5, fy=0.5)
    gris, couleur = cv2.pencilSketch(petit)
    return cv2.cvtColor(cv2.resize(gris, (img.shape[1], img.shape[0])), cv2.COLOR_GRAY2BGR)


def dessin_anime(img):
    """Couleurs aplaties (filtre bilatéral, calculé en demi-taille pour aller plus vite)
    et contours noirs (seuillage adaptatif)."""
    petit = cv2.resize(img, None, fx=0.5, fy=0.5)
    for _ in range(2):
        petit = cv2.bilateralFilter(petit, 7, 60, 60)
    couleurs = cv2.resize(petit, (img.shape[1], img.shape[0]))
    gris = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    contours = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4)
    return cv2.bitwise_and(couleurs, couleurs, mask=contours)


_vignettes = {}


def vintage(img):
    """Sépia + vignettage (bords assombris) + léger grain."""
    h, w = img.shape[:2]
    if (h, w) not in _vignettes:
        gx = cv2.getGaussianKernel(w, w * 0.55)
        gy = cv2.getGaussianKernel(h, h * 0.55)
        v = gy @ gx.T
        _vignettes[(h, w)] = cv2.merge([(v / v.max()).astype(np.float32)] * 3)
    img = sepia(img).astype(np.float32) * _vignettes[(h, w)]
    bruit = np.random.normal(0, 6, (h, w, 1)).astype(np.float32)
    return np.clip(img + bruit, 0, 255).astype(np.uint8)


def thermique(img):
    return cv2.applyColorMap(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLORMAP_JET)


# nom affiché dans le menu -> fonction
FILTRES = [
    ("Sepia", sepia),
    ("Contraste", contraste),
    ("Noir et blanc", noir_et_blanc),
    ("Negatif", negatif),
    ("Crayon", crayon),
    ("Dessin anime", dessin_anime),
    ("Vintage", vintage),
    ("Thermique", thermique),
]
