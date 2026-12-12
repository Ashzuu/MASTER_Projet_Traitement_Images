# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import cv2
import numpy as np

from incrustation import charger_png

EFFETS_VISAGE = ["Pixelisation", "Gros yeux"]
FONDS = ["Flou", "Espace", "Ile", "Nuit"]
FICHIERS_FONDS = {"Espace": "fond_espace.png", "Ile": "fond_ile.png", "Nuit": "fond_nuit.png"}


def masque_personne(h, w, visages):
    """Masque simple (tete + epaules) pour passer les animations derriere ou flouter le fond."""
    masque = np.zeros((h, w), dtype=np.uint8)
    for v in visages:
        x, y, fw, fh = v["rect"]
        cx = int(x + fw / 2)
        cv2.ellipse(masque, (cx, int(y + 0.45 * fh)), (int(0.62 * fw), int(0.8 * fh)),
                    v["angle"], 0, 360, 255, -1)
        cv2.rectangle(masque, (int(cx - 0.3 * fw), int(y + 0.8 * fh)),
                      (int(cx + 0.3 * fw), int(y + 1.5 * fh)), 255, -1)
        cv2.ellipse(masque, (cx, int(y + 2.6 * fh)), (int(1.8 * fw), int(1.4 * fh)),
                    0, 0, 360, 255, -1)
    return masque


def grabcut(image, masque_simple, largeur=200):
    """Detourage precis : GrabCut est initialise avec le masque simple (sur une image reduite).
    Coeur du masque = personne sure, bord = incertain, loin du masque = fond sur."""
    f = largeur / image.shape[1]
    petit = cv2.resize(image, None, fx=f, fy=f)
    s = cv2.resize(masque_simple, (petit.shape[1], petit.shape[0]), interpolation=cv2.INTER_NEAREST)
    marques = np.full(s.shape, cv2.GC_BGD, np.uint8)
    marques[cv2.dilate(s, np.ones((25, 25), np.uint8)) > 0] = cv2.GC_PR_BGD
    marques[s > 0] = cv2.GC_PR_FGD
    marques[cv2.erode(s, np.ones((21, 21), np.uint8)) > 0] = cv2.GC_FGD
    fond_modele = np.zeros((1, 65), np.float64)
    personne_modele = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(petit, marques, None, fond_modele, personne_modele, 2, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return masque_simple
    res = np.where((marques == cv2.GC_FGD) | (marques == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    return cv2.resize(res, (image.shape[1], image.shape[0]))


class Detourage:
    """GrabCut prend environ 25 ms : on ne le recalcule qu'une image sur 3 et, entre deux,
    on deplace le dernier masque comme le visage (le corps suit la tete)."""

    def __init__(self):
        self.masque = None
        self.rect = None
        self.compteur = 0

    def calculer(self, image, visages):
        h, w = image.shape[:2]
        simple = masque_personne(h, w, visages)
        if not visages:
            return simple
        if self.masque is None or self.masque.shape != (h, w) or self.compteur % 3 == 0:
            self.masque = grabcut(image, simple)
            self.rect = visages[0]["rect"].copy()
        self.compteur += 1
        x0, y0, w0, _ = self.rect
        x1, y1, w1, _ = visages[0]["rect"]
        e = w1 / max(w0, 1)
        M = np.float32([[e, 0, x1 + w1 / 2 - e * (x0 + w0 / 2)], [0, e, y1 - e * y0]])
        return cv2.warpAffine(self.masque, M, (w, h), flags=cv2.INTER_NEAREST)


_images_fonds = {}


def appliquer_fond(image, masque, nom):
    """Garde la personne (masque blanc) et remplace le reste : fond flou ou image."""
    h, w = image.shape[:2]
    if nom == "Flou":
        petit = cv2.resize(image, (max(1, w // 4), max(1, h // 4)))
        fond = cv2.resize(cv2.GaussianBlur(petit, (15, 15), 0), (w, h))
    else:
        if (nom, w, h) not in _images_fonds:
            _images_fonds[(nom, w, h)] = cv2.resize(charger_png(FICHIERS_FONDS[nom])[:, :, :3], (w, h))
        fond = _images_fonds[(nom, w, h)]
    alpha = cv2.GaussianBlur(masque, (21, 21), 0)[:, :, None] / 255.0
    return (alpha * image + (1.0 - alpha) * fond).astype(np.uint8)


def pixeliser_visage(image, visages):
    h, w = image.shape[:2]
    for v in visages:
        x, y, fw, fh = v["rect"].astype(int)
        xa, ya = max(0, x), max(0, y)
        xb, yb = min(w, x + fw), min(h, y + fh)
        if xb - xa < 12 or yb - ya < 12:
            continue
        roi = image[ya:yb, xa:xb]
        petit = cv2.resize(roi, (12, 12), interpolation=cv2.INTER_LINEAR)
        image[ya:yb, xa:xb] = cv2.resize(petit, (xb - xa, yb - ya), interpolation=cv2.INTER_NEAREST)


def _loupe(image, cx, cy, rayon, force=0.65):
    r = int(rayon)
    if r < 6:
        return
    H, W = image.shape[:2]
    xa, ya = max(0, cx - r), max(0, cy - r)
    xb, yb = min(W, cx + r + 1), min(H, cy + r + 1)
    if xa >= xb or ya >= yb:
        return
    xs, ys = np.meshgrid(np.arange(xa, xb, dtype=np.float32), np.arange(ya, yb, dtype=np.float32))
    dx, dy = xs - cx, ys - cy
    d = np.sqrt(dx * dx + dy * dy) / r
    facteur = np.where(d < 1.0, 1.0 - force * (1.0 - d) ** 2, 1.0).astype(np.float32)
    map_x = (cx + dx * facteur).astype(np.float32)
    map_y = (cy + dy * facteur).astype(np.float32)
    image[ya:yb, xa:xb] = cv2.remap(image, map_x, map_y,
                                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def gros_yeux(image, visages):
    for v in visages:
        xg, yg, xd, yd = v["yeux"].astype(int)
        rayon = 0.65 * v["ecart"]
        _loupe(image, xg, yg, rayon)
        _loupe(image, xd, yd, rayon)


def appliquer_effet_visage(image, visages, index):
    if EFFETS_VISAGE[index] == "Pixelisation":
        pixeliser_visage(image, visages)
    else:
        gros_yeux(image, visages)
