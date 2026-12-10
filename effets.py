# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Effets sur le visage (déformations, pixelisation, couleur de peau, échange de visages)
et fonds virtuels (le fond derrière la personne est remplacé ou flouté).
"""
import cv2
import numpy as np

from incrustation import charger, melanger


# =====================================================================================
#  Effets sur le visage
# =====================================================================================
_deplacements = {}


def _deplacement(r, force):
    """Décalages (dx, dy) de la déformation « loupe » dans un carré de rayon r.
    Un pixel à la distance d (normalisée, 0 au centre, 1 au bord) va chercher le pixel
    situé à la distance d.f(d), avec f(d) = 1 - force.(1 - d)^2 :
      force > 0 : on prend des pixels plus proches du centre -> la zone grossit ;
      force < 0 : on prend des pixels plus loin              -> la zone rétrécit.
    f(1) = 1 : rien ne bouge au bord du cercle (pas de cassure). Les grilles sont
    gardées en mémoire (le rayon ne change presque pas d'une image à l'autre)."""
    cle = (r, round(force, 2))
    if cle not in _deplacements:
        ys, xs = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        d = np.sqrt(xs ** 2 + ys ** 2) / r
        poids = np.where(d < 1, (1 - d) ** 2, 0).astype(np.float32)
        f = 1 - force * poids
        _deplacements[cle] = (xs * f, ys * f, (poids * 255).astype(np.uint8))
        if len(_deplacements) > 300:
            _deplacements.clear()
            return _deplacement(r, force)
    return _deplacements[cle]


def deformer(image, centre, rayon, force, masque=None):
    """Déformation locale (loupe ou pincement) par cv2.remap, en place."""
    r = int(rayon)
    if r < 6:
        return
    cx, cy = int(centre[0]), int(centre[1])
    dx, dy, poids = _deplacement(r, force)
    zone = cv2.remap(image, dx + cx, dy + cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    H, W = image.shape[:2]
    x0, y0 = cx - r, cy - r
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + 2 * r + 1, W), min(y0 + 2 * r + 1, H)
    if xa >= xb or ya >= yb:
        return
    image[ya:yb, xa:xb] = zone[ya - y0:yb - y0, xa - x0:xb - x0]
    if masque is not None:
        np.maximum(masque[ya:yb, xa:xb], poids[ya - y0:yb - y0, xa - x0:xb - x0], out=masque[ya:yb, xa:xb])


def ellipse_visage(h, w, v, marge=1.0, flou=True, interieur=False):
    """Masque (0-255) de l'ovale du visage, bords adoucis. interieur=True : seulement le
    centre du visage (yeux, nez, bouche), sans les joues ni les cheveux."""
    masque = np.zeros((h, w), np.uint8)
    x, y, fw, fh = v.rect
    if interieur:
        centre, axes, douceur = (x + fw / 2, y + 0.56 * fh), (0.33 * fw, 0.44 * fh), fw / 12
    else:
        centre, axes, douceur = (x + fw / 2, y + 0.52 * fh), (0.42 * fw * marge, 0.56 * fh * marge), fw / 18
    cv2.ellipse(masque, (int(centre[0]), int(centre[1])), (int(axes[0]), int(axes[1])), v.angle, 0, 360, 255, -1)
    if flou:
        masque = cv2.GaussianBlur(masque, (0, 0), max(2, douceur))
    return masque


def pixeliser(image, v, masque):
    """Anonymisation : le visage est réduit à 12 pixels de large puis agrandi sans lissage."""
    h, w = image.shape[:2]
    x, y, fw, fh = v.rect.astype(int)
    x0, y0, x1, y1 = max(x - fw // 10, 0), max(y - fh // 10, 0), min(x + fw * 11 // 10, w), min(y + fh * 11 // 10, h)
    if x1 - x0 < 12 or y1 - y0 < 12:
        return
    roi = image[y0:y1, x0:x1]
    petit = cv2.resize(roi, (12, max(1, 12 * (y1 - y0) // (x1 - x0))), interpolation=cv2.INTER_LINEAR)
    gros = cv2.resize(petit, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    m = ellipse_visage(h, w, v, 1.15, flou=False)
    image[y0:y1, x0:x1] = melanger(gros, roi, m[y0:y1, x0:x1])
    np.maximum(masque, m, out=masque)


def teinter(image, v, masque, teinte):
    """Change la couleur de la peau dans l'ovale du visage (espace HSV) :
    « alien » : teinte verte saturée ; « vampire » : peau pâle et bleutée."""
    h, w = image.shape[:2]
    m = ellipse_visage(h, w, v, 1.08)
    x, y, fw, fh = v.rect.astype(int)
    x0, y0, x1, y1 = max(x - fw // 4, 0), max(y - fh // 4, 0), min(x + fw * 5 // 4, w), min(y + fh * 5 // 4, h)
    if x0 >= x1 or y0 >= y1:
        return
    roi = image[y0:y1, x0:x1]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    if teinte == "alien":
        hsv[:, :, 0] = 58                                           # vert (0-180 dans OpenCV)
        hsv[:, :, 1] = cv2.add(cv2.multiply(hsv[:, :, 1], 1.4), 50)
    else:
        hsv[:, :, 0] = 105                                          # bleu, très peu saturé
        hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], 0.25)
        hsv[:, :, 2] = cv2.add(cv2.multiply(hsv[:, :, 2], 1.05), 25)
    image[y0:y1, x0:x1] = melanger(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), roi, m[y0:y1, x0:x1])
    np.maximum(masque, m, out=masque)


def _similitude(source, cible):
    """Matrice 2x3 (rotation + échelle + translation) qui envoie les deux yeux
    du visage source sur les deux yeux du visage cible."""
    (xa, ya, xb, yb), (xc, yc, xd, yd) = source.yeux, cible.yeux
    vs, vc = complex(xb - xa, yb - ya), complex(xd - xc, yd - yc)
    z = vc / vs if abs(vs) > 1 else 1                              # rotation + échelle
    t = complex(xc, yc) - z * complex(xa, ya)
    return np.float32([[z.real, -z.imag, t.real], [z.imag, z.real, t.imag]])


def _transfert_couleur(source, cible, masque):
    """Même moyenne et même écart-type de couleur (espace Lab) que la cible, dans le masque."""
    zone = masque > 128
    if zone.sum() < 50:
        return source
    s = cv2.cvtColor(source, cv2.COLOR_BGR2LAB).astype(np.float32)
    c = cv2.cvtColor(cible, cv2.COLOR_BGR2LAB).astype(np.float32)
    for k in range(3):
        ms, es = s[:, :, k][zone].mean(), s[:, :, k][zone].std() + 1e-3
        mc, ec = c[:, :, k][zone].mean(), c[:, :, k][zone].std() + 1e-3
        s[:, :, k] = (s[:, :, k] - ms) * (ec / es) + mc
    return cv2.cvtColor(np.clip(s, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def echanger(image, a, b, masque):
    """Échange les visages a et b : chaque visage est aligné sur l'autre grâce aux yeux,
    sa couleur est adaptée à la peau de l'autre, puis il est collé avec des bords adoucis."""
    h, w = image.shape[:2]
    original = image.copy()
    for source, cible in ((a, b), (b, a)):
        colle = cv2.warpAffine(original, _similitude(source, cible), (w, h), borderMode=cv2.BORDER_REFLECT)
        m = ellipse_visage(h, w, cible, interieur=True)
        colle = _transfert_couleur(colle, original, m)
        image[:] = melanger(colle, image, m)
        np.maximum(masque, m, out=masque)


EFFETS = ["Grosse tête", "Petite tête", "Gros yeux", "Pixelisation", "Peau d'alien", "Teint de vampire",
          "Échange de visages"]


def appliquer_effet(image, nom, visages, masque):
    """Applique l'effet nom à tous les visages confirmés. Renvoie un message éventuel."""
    if nom == "Échange de visages":
        if len(visages) < 2:
            return "Échange de visages : il faut 2 visages"
        echanger(image, visages[0], visages[1], masque)
        return ""
    for v in visages:
        x, y, fw, fh = v.rect
        if nom == "Grosse tête":
            deformer(image, (x + fw / 2, y + 0.5 * fh), 1.25 * fw, 0.55, masque)
        elif nom == "Petite tête":
            deformer(image, (x + fw / 2, y + 0.5 * fh), 1.2 * fw, -0.5, masque)
        elif nom == "Gros yeux":
            xg, yg, xd, yd = v.yeux
            for cx, cy in ((xg, yg), (xd, yd)):
                deformer(image, (cx, cy), 0.65 * v.ecart_yeux(), 0.7, masque)
        elif nom == "Pixelisation":
            pixeliser(image, v, masque)
        elif nom == "Peau d'alien":
            teinter(image, v, masque, "alien")
        elif nom == "Teint de vampire":
            teinter(image, v, masque, "vampire")
    return ""


# =====================================================================================
#  Fonds virtuels
# =====================================================================================
FONDS = ["Flou (portrait)", "Espace", "Île au trésor", "Nuit étoilée", "Couleur sur la personne"]
FICHIERS_FONDS = {"Espace": "fond_espace.png", "Île au trésor": "fond_ile.png", "Nuit étoilée": "fond_nuit.png"}


class Fonds:
    """Remplace le fond derrière la personne. Les images de fond sont un peu plus grandes
    que la vidéo et se déplacent légèrement à l'opposé de la tête : effet de
    parallaxe, le fond semble loin derrière la personne (impression de profondeur)."""

    MARGE = 1.12            # le fond est 12 % plus grand que l'image
    PARALLAXE = 0.15

    def __init__(self):
        self.cache = {}

    def _image(self, nom, h, w):
        cle = (nom, h, w)
        if cle not in self.cache:
            img = charger(FICHIERS_FONDS[nom])[:, :, :3]
            self.cache[cle] = cv2.resize(img, (int(w * self.MARGE), int(h * self.MARGE)), interpolation=cv2.INTER_AREA)
        return self.cache[cle]

    def appliquer(self, image, nom, personne, visage):
        """personne : masque 0-255 de la personne (bords adoucis)."""
        h, w = image.shape[:2]
        if nom == "Flou (portrait)":
            petit = cv2.resize(image, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
            fond = cv2.resize(cv2.GaussianBlur(petit, (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR)
        elif nom == "Couleur sur la personne":
            fond = cv2.cvtColor(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        else:
            grand = self._image(nom, h, w)
            mx, my = grand.shape[1] - w, grand.shape[0] - h
            ox, oy = mx / 2, my / 2
            if visage is not None:
                cx, cy = visage.centre()
                ox -= self.PARALLAXE * (cx - w / 2)
                oy -= self.PARALLAXE * (cy - h / 2)
            ox, oy = int(np.clip(ox, 0, mx)), int(np.clip(oy, 0, my))
            fond = grand[oy:oy + h, ox:ox + w]
        return melanger(image, fond, personne)
