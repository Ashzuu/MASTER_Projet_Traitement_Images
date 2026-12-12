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
    lisse = cv2.bilateralFilter(img, 9, 75, 75)
    gris = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    contours = cv2.adaptiveThreshold(
        gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4
    )
    return cv2.bitwise_and(lisse, lisse, mask=contours)


FILTRES = [
    ("Sepia", sepia),
    ("Contraste", contraste),
    ("Noir & Blanc", noir_et_blanc),
    ("Negatif", negatif),
    ("Cartoon", cartoon),
]


def appliquer_filtre(img, index):
    nom, fn = FILTRES[index]
    return fn(img)
