# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Filtres appliqués à l'image entière, avec une intensité réglable (0 à 100 %) :
image = intensité x filtre + (1 - intensité) x image d'origine.

Les filtres coûteux sont calculés sur une image réduite (demi-taille ou moins) puis
agrandis, pour rester en temps réel. Les images qui ne changent pas (vignettage,
lignes de balayage, trame de points, texture du papier) sont calculées une seule fois.
"""
import random

import cv2
import numpy as np

NOYAU_SEPIA = np.array([[0.272, 0.534, 0.131],        # noyau du TD4 (sorties B, G, R)
                        [0.349, 0.686, 0.168],
                        [0.393, 0.769, 0.189]])
_constantes = {}


def constante(nom, h, w, fabrique):
    """Image calculée une seule fois pour une taille donnée (mise en mémoire)."""
    cle = (nom, h, w)
    if cle not in _constantes:
        _constantes[cle] = fabrique(h, w)
    return _constantes[cle]


def _vignette(h, w):
    gx = cv2.getGaussianKernel(w, w * 0.55)
    gy = cv2.getGaussianKernel(h, h * 0.55)
    v = gy @ gx.T
    return cv2.merge([(v / v.max() * 255).astype(np.uint8)] * 3)


def _lignes(h, w):
    """Lignes de balayage d'un écran : une ligne sur trois plus sombre."""
    m = np.full((h, w, 3), 255, np.uint8)
    m[::3] = 150
    return m


def _bruit(h, w, ecart):
    """Grain : bruit gaussien centré sur 128 (ajouté puis retiré avec addWeighted)."""
    n = np.empty((h, w), np.uint8)
    cv2.randn(n, 128, ecart)
    return cv2.merge([n, n, n])


# --- filtres du premier rendu -----------------------------------------------------------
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
    gris, _ = cv2.pencilSketch(petit)
    return cv2.cvtColor(cv2.resize(gris, (img.shape[1], img.shape[0])), cv2.COLOR_GRAY2BGR)


def dessin_anime(img):
    """Couleurs aplaties (filtre bilatéral, en demi-taille) et contours noirs (seuillage adaptatif)."""
    petit = cv2.resize(img, None, fx=0.5, fy=0.5)
    for _ in range(2):
        petit = cv2.bilateralFilter(petit, 7, 60, 60)
    couleurs = cv2.resize(petit, (img.shape[1], img.shape[0]))
    gris = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    contours = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4)
    return cv2.bitwise_and(couleurs, couleurs, mask=contours)


def vintage(img):
    """Sépia + vignettage (bords assombris) + grain."""
    h, w = img.shape[:2]
    img = cv2.multiply(sepia(img), constante("vignette", h, w, _vignette), scale=1 / 255)
    return cv2.addWeighted(img, 1, _bruit(h, w, 7), 1, -128)


def thermique(img):
    return cv2.applyColorMap(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLORMAP_JET)


# --- nouveaux filtres ----------------------------------------------------------------------
def hologramme(img):
    """Projection holographique : image bleutée, contours lumineux, lignes de balayage,
    scintillement et, de temps en temps, une bande décalée (parasite)."""
    h, w = img.shape[:2]
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    bords = cv2.Canny(cv2.resize(gris, (w // 2, h // 2)), 60, 140)
    bords = cv2.GaussianBlur(cv2.resize(bords, (w, h)), (3, 3), 0)
    gris = cv2.add(cv2.convertScaleAbs(gris, alpha=0.8, beta=20), bords)
    holo = cv2.merge([gris, cv2.convertScaleAbs(gris, alpha=0.85), cv2.convertScaleAbs(gris, alpha=0.3)])
    holo = cv2.multiply(holo, constante("lignes", h, w, _lignes), scale=1 / 255)
    if random.random() < 0.2:
        y0 = random.randint(0, h - h // 10)
        bande = holo[y0:y0 + h // 12]
        holo[y0:y0 + h // 12] = np.roll(bande, random.randint(-w // 25, w // 25), axis=1)
    return cv2.convertScaleAbs(holo, alpha=random.uniform(0.85, 1.05))


def _trame(h, w):
    """Trame de points des bandes dessinées imprimées (un point tous les 6 pixels)."""
    motif = np.full((12, 12), 255, np.uint8)
    cv2.circle(motif, (3, 3), 1, 0, -1)
    cv2.circle(motif, (9, 9), 1, 0, -1)                 # points en quinconce
    return np.tile(motif, (h // 12 + 1, w // 12 + 1))[:h, :w]


def bande_dessinee(img):
    """Ombres en aplats : la luminosité (canal V de HSV) est réduite à 4 niveaux par une
    table de conversion, les couleurs sont gardées et ravivées ; trame de points dans
    les zones sombres et contours noirs épais."""
    h, w = img.shape[:2]
    lisse = cv2.resize(cv2.bilateralFilter(cv2.resize(img, (w // 2, h // 2)), 7, 50, 50), (w, h))
    hsv = cv2.cvtColor(lisse, cv2.COLOR_BGR2HSV)
    niveaux = np.array([40, 95, 150, 200, 245], np.uint8)
    hsv[:, :, 2] = cv2.LUT(hsv[:, :, 2], niveaux[np.minimum(np.arange(256) // 52, 4)])
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=1.3, beta=10)
    bd = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    sombre = cv2.inRange(hsv[:, :, 2], 0, 110)
    points = cv2.bitwise_and(sombre, cv2.bitwise_not(constante("trame", h, w, _trame)))
    bd[points > 0] = (bd[points > 0] * 0.45).astype(np.uint8)
    gris = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 7)
    traits = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 5)
    return cv2.bitwise_and(bd, bd, mask=traits)


def _papier(h, w):
    """Texture de papier : bruit flou (calculé une fois)."""
    n = np.empty((h, w), np.uint8)
    cv2.randn(n, 128, 40)
    n = cv2.GaussianBlur(n, (0, 0), 1.2)
    n = cv2.normalize(n, None, 215, 255, cv2.NORM_MINMAX)
    return cv2.merge([n, n, n])


def aquarelle(img):
    """Aplats de couleur adoucis (filtre qui préserve les contours, en demi-taille),
    traits légers comme au crayon (division par l'image floutée, TD4) et texture du papier."""
    h, w = img.shape[:2]
    petit = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    lisse = cv2.edgePreservingFilter(petit, flags=cv2.RECURS_FILTER, sigma_s=25, sigma_r=0.3)
    lisse = cv2.resize(lisse, (w, h), interpolation=cv2.INTER_LINEAR)
    hsv = cv2.cvtColor(lisse, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=1.35)
    hsv[:, :, 2] = cv2.convertScaleAbs(hsv[:, :, 2], alpha=0.9, beta=28)     # couleurs plus claires
    lisse = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    trait = cv2.divide(gris, cv2.GaussianBlur(gris, (0, 0), 2.5), scale=250)
    trait = cv2.cvtColor(trait, cv2.COLOR_GRAY2BGR)
    lisse = cv2.multiply(lisse, trait, scale=1 / 255)
    return cv2.multiply(lisse, constante("papier", h, w, _papier), scale=1 / 255)


def _cercle(h, w):
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (w // 2, h // 2), (int(0.62 * w), int(0.7 * h)), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), w / 10)
    return cv2.merge([m, m, m])


def vision_nocturne(img):
    """Jumelles de vision nocturne : luminosité amplifiée (CLAHE), image verte,
    bruit électronique et bords sombres."""
    h, w = img.shape[:2]
    gris = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(6, 6)).apply(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    gris = cv2.convertScaleAbs(gris, alpha=1.2, beta=15)
    vert = cv2.merge([cv2.convertScaleAbs(gris, alpha=0.2), gris, cv2.convertScaleAbs(gris, alpha=0.35)])
    vert = cv2.addWeighted(vert, 1, _bruit(h, w, 18), 0.6, -0.6 * 128)
    vert = cv2.multiply(vert, constante("lignes", h, w, _lignes), scale=1 / 200)
    return cv2.multiply(vert, constante("cercle", h, w, _cercle), scale=1 / 255)


def glitch(img):
    """Vieille cassette vidéo abîmée : canaux rouge et bleu décalés, bandes déplacées,
    lignes de parasites."""
    h, w = img.shape[:2]
    b, g, r = cv2.split(img)
    d = max(2, w // 120)
    out = cv2.merge([np.roll(b, d, axis=1), g, np.roll(r, -d, axis=1)])
    for _ in range(random.randint(1, 4)):
        y0 = random.randint(0, h - 2)
        hb = random.randint(2, max(3, h // 25))
        out[y0:y0 + hb] = np.roll(out[y0:y0 + hb], random.randint(-w // 15, w // 15), axis=1)
    for _ in range(random.randint(2, 6)):
        y = random.randint(0, h - 1)
        out[y] = cv2.add(out[y], np.full_like(out[y], random.randint(40, 110)))
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=0.8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def retro_8_bits(img):
    """Jeu vidéo des années 80 : grands pixels (image réduite 8 fois puis agrandie sans
    lissage) et 4 niveaux par couleur (64 couleurs en tout)."""
    h, w = img.shape[:2]
    petit = cv2.resize(img, (max(1, w // 8), max(1, h // 8)), interpolation=cv2.INTER_AREA)
    table = np.clip((np.arange(256) // 64) * 85, 0, 255).astype(np.uint8)
    petit = cv2.LUT(cv2.convertScaleAbs(petit, alpha=1.1, beta=10), table)
    return cv2.resize(petit, (w, h), interpolation=cv2.INTER_NEAREST)


def photomaton(img):
    """Transformation du photomaton (TD2) : les pixels (ligne paire/impaire, colonne
    paire/impaire) sont répartis dans 4 quarts : on obtient 4 copies réduites de l'image."""
    h, w = img.shape[:2]
    img = img[:h - h % 2, :w - w % 2]
    haut = np.hstack([img[0::2, 0::2], img[0::2, 1::2]])
    bas = np.hstack([img[1::2, 0::2], img[1::2, 1::2]])
    sortie = np.vstack([haut, bas])
    if sortie.shape[:2] != (h, w):
        sortie = cv2.resize(sortie, (w, h), interpolation=cv2.INTER_NEAREST)
    return sortie


# nom affiché dans le menu -> fonction
FILTRES = [
    ("Sépia", sepia),
    ("Contraste", contraste),
    ("Noir et blanc", noir_et_blanc),
    ("Négatif", negatif),
    ("Crayon", crayon),
    ("Dessin animé", dessin_anime),
    ("Vintage", vintage),
    ("Thermique", thermique),
    ("Hologramme", hologramme),
    ("Bande dessinée", bande_dessinee),
    ("Aquarelle", aquarelle),
    ("Vision nocturne", vision_nocturne),
    ("Glitch VHS", glitch),
    ("Rétro 8 bits", retro_8_bits),
    ("Photomaton (TD2)", photomaton),
]
NOMS_FILTRES = [nom for nom, _ in FILTRES]


def appliquer(img, indice, intensite=100):
    """Filtre numéro indice, mélangé à l'image d'origine selon l'intensité (en %)."""
    filtre = FILTRES[indice][1](img)
    if intensite >= 100:
        return filtre
    a = max(0, intensite) / 100.0
    return cv2.addWeighted(filtre, a, img, 1 - a, 0)
