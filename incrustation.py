# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import os
import cv2
import numpy as np

from detection import point_visage

DOSSIER_IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
_cache_images = {}

ACCESSOIRES_VISAGE = [
    ("Chapeau", "chapeau.png", -1.25, 3.6, (0.5, 0.86)),
    ("Pirate", "chapeau_pirate.png", -1.15, 4.4, (0.5, 0.85)),
    ("Chat", "chat.png", 0.58, 4.4, (0.5, 0.58)),
    ("Couronne", "couronne.png", -1.2, 2.9, (0.5, 0.93)),
    ("Casque", "casque_astronaute.png", 0.3, 6.0, (0.5, 0.5)),
    ("Fete", "chapeau_fete.png", -1.3, 2.4, (0.5, 0.95)),
]

ACCESSOIRES_PARTIES = [
    ("Lunettes", "lunettes_soleil.png", 0.0, 1.98, (0.5, 0.483)),
    ("Moustache", "moustache.png", 0.83, 1.7, (0.5, 0.5)),
    ("Nez rouge", "nez_rouge.png", 0.6, 0.6, (0.5, 0.52)),
    ("Masque heros", "masque_heros.png", 0.0, 2.57, (0.5, 0.52)),
    ("Cache-oeil", "cache_oeil.png", 0.0, 2.33, (0.5, 0.577)),
]


def charger_png(nom_fichier):
    if nom_fichier not in _cache_images:
        chemin = os.path.join(DOSSIER_IMAGES, nom_fichier)
        img = cv2.imread(chemin, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise FileNotFoundError("Image introuvable : " + chemin)
        if img.shape[2] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        _cache_images[nom_fichier] = img
    return _cache_images[nom_fichier]


def incruster(image, png, point, largeur, angle=0.0, ancre=(0.5, 0.5)):
    h0, w0 = png.shape[:2]
    echelle = largeur / max(w0, 1)
    nw = int(w0 * echelle)
    nh = int(h0 * echelle)
    if nw < 2 or nh < 2:
        return

    redim = cv2.resize(png, (nw, nh))
    if abs(angle) > 1.0:
        marge = max(nw, nh) // 2
        grand = np.zeros((nh + 2 * marge, nw + 2 * marge, 4), dtype=np.uint8)
        grand[marge:marge + nh, marge:marge + nw] = redim
        cx, cy = marge + ancre[0] * nw, marge + ancre[1] * nh
        M = cv2.getRotationMatrix2D((cx, cy), -angle, 1.0)
        redim = cv2.warpAffine(grand, M, (grand.shape[1], grand.shape[0]), borderValue=(0, 0, 0, 0))
        x0 = int(point[0] - cx)
        y0 = int(point[1] - cy)
    else:
        x0 = int(point[0] - ancre[0] * nw)
        y0 = int(point[1] - ancre[1] * nh)

    H, W = image.shape[:2]
    hr, wr = redim.shape[:2]
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W, x0 + wr), min(H, y0 + hr)
    if xa >= xb or ya >= yb:
        return

    morceau = redim[ya - y0:yb - y0, xa - x0:xb - x0]
    alpha = morceau[:, :, 3:4] / 255.0
    zone = image[ya:yb, xa:xb]
    image[ya:yb, xa:xb] = (alpha * morceau[:, :, :3] + (1.0 - alpha) * zone).astype(np.uint8)


def appliquer_accessoire(image, visages, catalogue, index):
    _, fichier, k, mult_largeur, ancre = catalogue[index]
    png = charger_png(fichier)
    for v in visages:
        pos = point_visage(v, k)
        incruster(image, png, pos, mult_largeur * v["ecart"], v["angle"], ancre)
