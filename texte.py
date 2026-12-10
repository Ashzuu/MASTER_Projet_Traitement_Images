# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Écriture de texte dans les images OpenCV.

cv2.putText ne sait pas écrire les accents (é, è, à, ç...) : le texte est donc
dessiné avec Pillow dans une petite image transparente (BGRA), puis collé dans
l'image par alpha blending. Chaque texte dessiné est gardé en mémoire (cache) :
le menu, qui change rarement, ne coûte presque rien à afficher.
"""
import unicodedata

import cv2
import numpy as np

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:                          # Pillow absent : repli sur cv2.putText
    Image = None

POLICES = {
    False: ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"],
    True: ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
           "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf"],
}
_polices = {}
_cache = {}


def police(taille, gras=False):
    cle = (taille, gras)
    if cle not in _polices:
        trouvee = None
        if Image is not None:
            for nom in POLICES[gras]:
                try:
                    trouvee = ImageFont.truetype(nom, taille)
                    break
                except OSError:
                    continue
        _polices[cle] = trouvee
    return _polices[cle]


def sans_accents(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii")


def rendu(t, taille=16, couleur=(255, 255, 255), gras=False, contour=0):
    """Image BGRA du texte. La hauteur ne dépend que de la police (et pas des lettres) :
    des textes écrits à la même position y sont donc bien alignés."""
    cle = (t, taille, couleur, gras, contour)
    if cle in _cache:
        return _cache[cle]
    f = police(taille, gras)
    if f is None:
        echelle = taille / 30.0
        (w, h), base = cv2.getTextSize(sans_accents(t), cv2.FONT_HERSHEY_SIMPLEX, echelle, 1 + gras)
        img = np.zeros((h + base + 4, w + 4, 4), np.uint8)
        cv2.putText(img, sans_accents(t), (2, h + 2), cv2.FONT_HERSHEY_SIMPLEX, echelle,
                    tuple(couleur) + (255,), 1 + gras, cv2.LINE_AA)
    else:
        montee, descente = f.getmetrics()
        w = int(np.ceil(f.getlength(t))) + 2 * contour + 2
        h = montee + descente + 2 * contour
        pil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        b, g, r = couleur
        ImageDraw.Draw(pil).text((contour + 1, contour), t, font=f, fill=(r, g, b, 255),
                                 stroke_width=contour, stroke_fill=(0, 0, 0, 255))
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGBA2BGRA)
    if len(_cache) > 3000:
        _cache.clear()
    _cache[cle] = img
    return img


def coller(image, bgra, x, y, opacite=1.0):
    """Colle une image BGRA dans image (BGR) en (x, y) : coin haut gauche, avec découpage aux bords."""
    h, w = bgra.shape[:2]
    H, W = image.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    morceau = bgra[y0 - y:y1 - y, x0 - x:x1 - x]
    a = morceau[:, :, 3:4].astype(np.float32) * (opacite / 255.0)
    zone = image[y0:y1, x0:x1]
    image[y0:y1, x0:x1] = (a * morceau[:, :, :3] + (1 - a) * zone).astype(np.uint8)


def ecrire(image, t, x, y, taille=16, couleur=(255, 255, 255), gras=False, contour=0, ancre="gauche",
           opacite=1.0):
    """Écrit t dans image ; (x, y) = haut du texte, à gauche, au centre ou à droite selon ancre.
    Renvoie la largeur du texte en pixels."""
    if not t:
        return 0
    img = rendu(t, taille, tuple(int(c) for c in couleur), gras, contour)
    w = img.shape[1]
    if ancre == "centre":
        x -= w // 2
    elif ancre == "droite":
        x -= w
    coller(image, img, int(x), int(y), opacite)
    return w


def largeur(t, taille=16, gras=False, contour=0):
    return rendu(t, taille, (255, 255, 255), gras, contour).shape[1]
