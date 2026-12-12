# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import cv2
import numpy as np

NOYAU_SEPIA = np.array([
    [0.272, 0.534, 0.131],
    [0.349, 0.686, 0.168],
    [0.393, 0.769, 0.189],
])


def sepia(img):
    return cv2.transform(img, NOYAU_SEPIA)


def contraste(img):
    return cv2.convertScaleAbs(img, alpha=1.4, beta=-20)


def noir_et_blanc(img):
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(gris, cv2.COLOR_GRAY2BGR)


def negatif(img):
    return 255 - img


def cartoon(img):
    # filtre bilateral en demi-taille (environ 4 fois plus rapide)
    h, w = img.shape[:2]
    lisse = cv2.resize(cv2.bilateralFilter(cv2.resize(img, (w // 2, h // 2)), 9, 75, 75), (w, h))
    gris = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    contours = cv2.adaptiveThreshold(
        gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4
    )
    return cv2.bitwise_and(lisse, lisse, mask=contours)


def crayon(img):
    # dessin au crayon du TD4, calcule en demi-taille
    h, w = img.shape[:2]
    gris, _ = cv2.pencilSketch(cv2.resize(img, (w // 2, h // 2)))
    return cv2.cvtColor(cv2.resize(gris, (w, h)), cv2.COLOR_GRAY2BGR)


_vignettes = {}


def vintage(img):
    # sepia du TD4 + bords assombris (vignette) + grain
    h, w = img.shape[:2]
    if (h, w) not in _vignettes:
        v = cv2.getGaussianKernel(h, h * 0.55) @ cv2.getGaussianKernel(w, w * 0.55).T
        _vignettes[(h, w)] = (v / v.max()).astype(np.float32)[:, :, None]
    grain = np.empty((h, w, 1), np.float32)
    cv2.randn(grain, 0, 8)
    return np.clip(sepia(img) * _vignettes[(h, w)] + grain, 0, 255).astype(np.uint8)


def photomaton(img):
    # transformation du photomaton (TD2) : les pixels des lignes et colonnes paires / impaires
    # sont ranges dans les 4 quarts de l'image -> 4 petites copies
    h, w = img.shape[:2]
    img = img[:h - h % 2, :w - w % 2]
    haut = np.hstack([img[0::2, 0::2], img[0::2, 1::2]])
    bas = np.hstack([img[1::2, 0::2], img[1::2, 1::2]])
    return cv2.resize(np.vstack([haut, bas]), (w, h))


FILTRES = [
    ("Sepia", sepia),
    ("Contraste", contraste),
    ("Noir & Blanc", noir_et_blanc),
    ("Negatif", negatif),
    ("Cartoon", cartoon),
    ("Crayon", crayon),
    ("Vintage", vintage),
    ("Photomaton", photomaton),
]


def appliquer_filtre(img, index, intensite=100):
    nom, fn = FILTRES[index]
    res = fn(img)
    if intensite < 100:
        # melange avec l'image d'origine selon l'intensite choisie
        a = intensite / 100.0
        res = cv2.addWeighted(res, a, img, 1 - a, 0)
    return res
