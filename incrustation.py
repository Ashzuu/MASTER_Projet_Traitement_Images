# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Incrustation d'images PNG transparentes (alpha blending, comme aux TD4 et TD6),
avec mise à l'échelle et rotation pour suivre l'inclinaison de la tête.
"""
import os

import cv2
import numpy as np

DOSSIER_IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
_images = {}


def charger(nom):
    """Image BGRA : IMREAD_UNCHANGED garde le canal alpha (transparence).
    Chaque fichier n'est lu qu'une fois."""
    if nom not in _images:
        img = cv2.imread(os.path.join(DOSSIER_IMAGES, nom), cv2.IMREAD_UNCHANGED)
        if img is None:
            raise FileNotFoundError("Image introuvable : " + nom + " (lancer generer_images.py)")
        if img.shape[2] == 3:                  # pas de canal alpha : image opaque
            img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        _images[nom] = img
    return _images[nom]


def melanger(premier_plan, arriere_plan, alpha):
    """Alpha blending de deux images entières : I = a.F + (1 - a).B, avec a = alpha / 255
    (alpha : image en niveaux de gris). cv2.blendLinear fait ce calcul très rapidement."""
    a = alpha.astype(np.float32) * (1 / 255.0)
    return cv2.blendLinear(premier_plan, arriere_plan, a, 1.0 - a)


def incruster(image, png, point, largeur, angle=0.0, ancre=(0.5, 0.5), masque=None, opacite=1.0):
    """Incruste png (BGRA) dans image (BGR), en place.
    - point   : position (x, y) dans l'image où tombe le point d'ancrage du png ;
    - largeur : largeur voulue du png en pixels ;
    - angle   : rotation en degrés (sens des aiguilles d'une montre, comme la tête) ;
    - ancre   : point d'ancrage dans le png, en fraction de sa largeur et de sa hauteur ;
    - masque  : image en niveaux de gris où l'on recopie l'alpha (pour l'afficher) ;
    - opacite : 1 = opaque, 0 = invisible (apparitions et disparitions en fondu)."""
    h0, w0 = png.shape[:2]
    echelle = largeur / w0
    if echelle * min(h0, w0) < 2 or opacite <= 0:
        return
    ax, ay = ancre[0] * w0, ancre[1] * h0
    # matrice : rotation + mise à l'échelle autour de l'ancre, puis translation vers point
    M = cv2.getRotationMatrix2D((ax, ay), -angle, echelle)
    M[0, 2] += point[0] - ax
    M[1, 2] += point[1] - ay
    # boîte englobante du png transformé, limitée aux bords de l'image
    coins = np.array([[0, 0, 1], [w0, 0, 1], [0, h0, 1], [w0, h0, 1]], dtype=float) @ M.T
    xa, ya = np.floor(coins.min(axis=0)).astype(int)
    xb, yb = np.ceil(coins.max(axis=0)).astype(int)
    xa, ya = max(xa, 0), max(ya, 0)
    xb, yb = min(xb, image.shape[1]), min(yb, image.shape[0])
    if xa >= xb or ya >= yb:
        return
    M[0, 2] -= xa
    M[1, 2] -= ya
    morceau = cv2.warpAffine(png, M, (xb - xa, yb - ya), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    # alpha blending : I = alpha.F + (1 - alpha).B
    alpha = morceau[:, :, 3:4].astype(np.float32) * (opacite / 255.0)
    fond = image[ya:yb, xa:xb].astype(np.float32)
    image[ya:yb, xa:xb] = (alpha * morceau[:, :, :3] + (1 - alpha) * fond).astype(np.uint8)
    if masque is not None:
        a = morceau[:, :, 3] if opacite >= 1 else (morceau[:, :, 3] * opacite).astype(np.uint8)
        np.maximum(masque[ya:yb, xa:xb], a, out=masque[ya:yb, xa:xb])


# Placement des accessoires. Tout est exprimé en « écarts entre les yeux » (d), ce qui
# rend l'incrustation indépendante de la distance à la caméra :
#   nom : (fichier, position k sur l'axe du visage, largeur en d, ancre dans le png)
#   k = 0 : milieu des yeux ; k < 0 : vers le front ; k > 0 : vers le menton.
ACCESSOIRES_VISAGE = {
    "Chat": ("chat.png", 0.58, 4.4, (0.5, 0.58)),                      # truffe sur le nez
    "Chapeau": ("chapeau.png", -1.25, 3.6, (0.5, 0.86)),               # bord au-dessus du front
    "Couronne": ("couronne.png", -1.2, 2.9, (0.5, 0.93)),
    "Casque d'astronaute": ("casque_astronaute.png", 0.3, 6.0, (0.5, 0.5)),
    "Antennes d'alien": ("antennes_alien.png", -1.35, 3.6, (0.5, 0.86)),
    "Chapeau de pirate": ("chapeau_pirate.png", -1.15, 4.4, (0.5, 0.85)),
    "Chapeau de sorcier": ("chapeau_sorcier.png", -1.2, 4.4, (0.5, 0.86)),
    "Chapeau de fête": ("chapeau_fete.png", -1.3, 2.4, (0.5, 0.95)),
}
ACCESSOIRES_PARTIES = {
    # verres écartés de 50,5 % de la largeur de l'image, à 48,3 % de sa hauteur (TD6)
    "Lunettes de soleil": ("lunettes_soleil.png", 0.0, 1 / 0.505, (0.5, 0.483)),
    "Lunettes rondes": ("lunettes_rondes.png", 0.0, 2.0, (0.5, 0.5)),
    "Moustache": ("moustache.png", 0.83, 1.7, (0.5, 0.5)),             # entre le nez et la bouche
    "Nez rouge": ("nez_rouge.png", 0.6, 0.6, (0.5, 0.52)),             # sur le bout du nez
    "Visière cyber": ("visiere_cyber.png", 0.0, 2.5, (0.5, 0.52)),
    "Cache-œil": ("cache_oeil.png", 0.0, 1 / 0.4286, (0.5, 0.577)),
    "Crocs de vampire": ("crocs_vampire.png", 0.8, 1.25, (0.5, 0.08)), # sous la lèvre du haut
    "Masque de héros": ("masque_heros.png", 0.0, 1 / 0.389, (0.5, 0.52)),
}


class Accessoires:
    """Accessoires placés à partir des points du visage (voir detection.Visage.point)."""

    def __init__(self):
        self.visage = list(ACCESSOIRES_VISAGE)          # 1) sur le visage
        self.parties = list(ACCESSOIRES_PARTIES)        # 2) sur les yeux, le nez ou la bouche
        for fichier, *_ in list(ACCESSOIRES_VISAGE.values()) + list(ACCESSOIRES_PARTIES.values()):
            charger(fichier)

    @staticmethod
    def dessiner(image, v, nom, masque=None):
        fichier, k, largeur, ancre = ACCESSOIRES_VISAGE.get(nom) or ACCESSOIRES_PARTIES[nom]
        incruster(image, charger(fichier), v.point(k), largeur * v.ecart_yeux(), v.angle, ancre, masque)
