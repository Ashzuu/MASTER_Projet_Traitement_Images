# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Animations interactives en arrière-plan, déclenchées par le sourire ou par le
mouvement de la tête : objets qui tombent (ou qui montent) et objets qui traversent
la scène de la droite vers la gauche.

Chaque animation dessine ses objets sur un calque transparent (couleurs + alpha).
Le calque est ensuite fusionné avec l'image, derrière la personne grâce à son masque.
Les objets déjà lancés finissent toujours leur course, même si le sourire s'arrête.
"""
import math
import random

import cv2
import numpy as np

from incrustation import charger, incruster


class Calque:
    """Image transparente (BGR + alpha) sur laquelle on dessine les animations."""

    def __init__(self, h, w):
        self.bgr = np.zeros((h, w, 3), np.uint8)
        self.alpha = np.zeros((h, w), np.uint8)


class Animation:
    """Base commune : cadence = nombre d'objets créés par image tant que l'événement dure."""
    nom = ""
    cadence = 1.0

    def __init__(self):
        self.objets = []
        self.reste = 0.0

    def ajouter(self, h, w):
        self.reste += self.cadence
        n = int(self.reste)
        self.reste -= n
        for _ in range(n):
            self.objets.append(self.nouveau(h, w))

    def avancer(self, calque, t):
        h, w = calque.alpha.shape
        self.objets = [o for o in self.objets if self.dessiner(calque, o, t, h, w)]

    def vide(self):
        return not self.objets


# --- Objets qui tombent ---------------------------------------------------------------------
class Neige(Animation):
    nom, cadence = "Neige", 3

    def nouveau(self, h, w):         # [x, y, vitesse, rayon, phase]
        return [random.uniform(0, w), random.uniform(-0.1 * h, 0), random.uniform(0.004, 0.009) * h,
                random.uniform(0.004, 0.011) * w, random.uniform(0, 6.28)]

    def dessiner(self, calque, f, t, h, w):
        f[1] += f[2]
        x = int(f[0] + 0.015 * w * math.sin(t * 2 + f[4]))          # léger balancement
        cv2.circle(calque.bgr, (x, int(f[1])), int(f[3]), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(calque.alpha, (x, int(f[1])), int(f[3]), 230, -1, cv2.LINE_AA)
        return f[1] - f[3] < h


class Pluie(Animation):
    nom, cadence = "Pluie", 9

    def nouveau(self, h, w):         # [x, y, vitesse, longueur]
        return [random.uniform(0, w * 1.1), random.uniform(-0.2 * h, 0), random.uniform(0.03, 0.05) * h,
                random.uniform(0.03, 0.06) * h]

    def dessiner(self, calque, g, t, h, w):
        g[1] += g[2]
        g[0] -= 0.15 * g[2]                                         # pluie un peu oblique
        p1 = (int(g[0]), int(g[1]))
        p2 = (int(g[0] + 0.15 * g[3]), int(g[1] - g[3]))
        cv2.line(calque.bgr, p1, p2, (255, 220, 180), 2, cv2.LINE_AA)
        cv2.line(calque.alpha, p1, p2, 200, 2, cv2.LINE_AA)
        return g[1] - g[3] < h


class Confettis(Animation):
    """Petits rectangles de couleur qui tournent sur eux-mêmes en tombant : leur largeur
    varie comme |cos| pour imiter une rotation en 3D (le papier se retourne)."""
    nom, cadence = "Confettis", 4
    COULEURS = [(60, 60, 240), (40, 215, 250), (90, 200, 60), (230, 140, 40), (190, 90, 240), (220, 220, 60)]

    def nouveau(self, h, w):         # [x, y, vx, vy, angle, vitesse angle, phase, couleur, taille]
        return [random.uniform(0, w), random.uniform(-0.1 * h, 0), random.uniform(-0.002, 0.002) * w,
                random.uniform(0.006, 0.012) * h, random.uniform(0, 180), random.uniform(-8, 8),
                random.uniform(0, 6.28), random.choice(self.COULEURS), random.uniform(0.01, 0.018) * w]

    def dessiner(self, calque, c, t, h, w):
        c[0] += c[2] + 0.004 * w * math.sin(t * 3 + c[6])
        c[1] += c[3]
        c[4] += c[5]
        largeur = c[8] * max(0.15, abs(math.cos(t * 6 + c[6])))
        a = math.radians(c[4])
        ux, uy = math.cos(a), math.sin(a)
        coins = np.array([[sx * largeur / 2 * ux - sy * c[8] * 0.3 * uy + c[0],
                           sx * largeur / 2 * uy + sy * c[8] * 0.3 * ux + c[1]]
                          for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], np.int32)
        cv2.fillPoly(calque.bgr, [coins], c[7], cv2.LINE_AA)
        cv2.fillPoly(calque.alpha, [coins], 255, cv2.LINE_AA)
        return c[1] - c[8] < h


class Sprites(Animation):
    """Images PNG qui tombent (sens = 1) ou qui montent (sens = -1) en se balançant,
    avec rotation éventuelle. Plusieurs images = animation image par image (pièce qui tourne)."""

    def __init__(self, nom, fichiers_ou_images, taille, vitesse, cadence, sens=1, rotation=0.0, balancement=0.015,
                 vitesse_images=10):
        super().__init__()
        self.nom, self.cadence, self.sens = nom, cadence, sens
        self.images = [charger(f) if isinstance(f, str) else f for f in fichiers_ou_images]
        self.taille, self.vitesse, self.rotation = taille, vitesse, rotation
        self.balancement, self.vitesse_images = balancement, vitesse_images

    def nouveau(self, h, w):         # [x, y, largeur, vitesse, phase, angle, vitesse angle]
        larg = random.uniform(*self.taille) * w
        y = -larg if self.sens > 0 else h + 1.5 * larg
        return [random.uniform(0.03, 0.97) * w, y, larg, random.uniform(*self.vitesse) * h,
                random.uniform(0, 6.28), random.uniform(-25, 25), random.uniform(-self.rotation, self.rotation)]

    def dessiner(self, calque, o, t, h, w):
        o[1] += self.sens * o[3]
        o[5] += o[6]
        x = o[0] + self.balancement * w * math.sin(t * 2 + o[4])
        image = self.images[int(t * self.vitesse_images + o[4] * 3) % len(self.images)]
        incruster(calque.bgr, image, (x, o[1]), o[2], o[5] if self.rotation else 0, (0.5, 0.5), calque.alpha)
        return (o[1] - 1.5 * o[2] < h) if self.sens > 0 else (o[1] + 1.5 * o[2] > 0)


def piece_qui_tourne(nombre=8):
    """Images d'une pièce qui tourne : l'image est écrasée horizontalement d'un facteur |cos|."""
    piece = charger("piece_or.png")
    h, w = piece.shape[:2]
    images = []
    for k in range(nombre):
        largeur = max(2, int(w * abs(math.cos(k * math.pi / nombre))))
        etroite = cv2.resize(piece, (largeur, h), interpolation=cv2.INTER_AREA)
        image = np.zeros_like(piece)
        x0 = (w - largeur) // 2
        image[:, x0:x0 + largeur] = etroite
        images.append(image)
    return images


# --- Objets qui traversent la scène de la droite vers la gauche --------------------------
class Traversee(Animation):
    def __init__(self, nom, fichiers, taille, zone, vitesse, cadence, ondulation=0.01, inclinaison=0.0,
                 battements=8):
        super().__init__()
        self.nom, self.cadence = nom, cadence
        self.images = [charger(f) for f in fichiers]   # plusieurs images = battement d'ailes
        self.taille, self.zone, self.vitesse = taille, zone, vitesse
        self.ondulation, self.inclinaison, self.battements = ondulation, inclinaison, battements

    def nouveau(self, h, w):         # [x, y, largeur, vitesse, phase]
        larg = random.uniform(*self.taille) * w
        return [w + larg, random.uniform(*self.zone) * h, larg, random.uniform(*self.vitesse) * w,
                random.randint(0, 9)]

    def dessiner(self, calque, o, t, h, w):
        o[0] -= o[3]
        image = self.images[(int(t * self.battements) + o[4]) % len(self.images)]
        y = o[1] + self.ondulation * w * math.sin(t * 5 + o[4])
        angle = self.inclinaison * math.sin(t * 5 + o[4] + 1.5)
        incruster(calque.bgr, image, (o[0], y), o[2], angle, (0.5, 0.5), calque.alpha)
        return o[0] + o[2] > 0


class EtoilesFilantes(Animation):
    """Une étoile suivie d'une traînée lumineuse qui s'estompe."""
    nom, cadence = "Étoiles filantes", 0.2

    def __init__(self):
        super().__init__()
        self.etoile = charger("etoile.png")

    def nouveau(self, h, w):         # [x, y, vx, vy, longueur]
        return [w + 20, random.uniform(0.03, 0.5) * h, -random.uniform(0.025, 0.04) * w,
                random.uniform(0.004, 0.012) * w, random.uniform(0.12, 0.22) * w]

    def dessiner(self, calque, e, t, h, w):
        e[0] += e[2]
        e[1] += e[3]
        n = math.hypot(e[2], e[3])
        dx, dy = -e[2] / n, -e[3] / n
        for k in range(10, 0, -1):                       # traînée : de la queue vers la tête
            p1 = (int(e[0] + dx * e[4] * k / 10), int(e[1] + dy * e[4] * k / 10))
            p2 = (int(e[0] + dx * e[4] * (k - 1) / 10), int(e[1] + dy * e[4] * (k - 1) / 10))
            force = 1 - k / 10
            cv2.line(calque.bgr, p1, p2, (int(150 + 100 * force), 255, 255), max(1, int(5 * force)), cv2.LINE_AA)
            cv2.line(calque.alpha, p1, p2, int(255 * force), max(1, int(5 * force)), cv2.LINE_AA)
        incruster(calque.bgr, self.etoile, (e[0], e[1]), 0.035 * w, t * 200, (0.5, 0.5), calque.alpha)
        return e[0] + e[4] > 0 and e[1] - e[4] < h


class Meteorites(Animation):
    """Météorites en diagonale ; l'image est tournée pour que la traînée de feu soit
    toujours à l'opposé du mouvement."""
    nom, cadence = "Météorites", 0.12

    def __init__(self):
        super().__init__()
        self.image = charger("meteorite.png")

    def nouveau(self, h, w):         # [x, y, vx, vy, largeur]
        return [w + 0.05 * w, random.uniform(-0.1, 0.35) * h, -random.uniform(0.012, 0.02) * w,
                random.uniform(0.008, 0.014) * w, random.uniform(0.06, 0.1) * w]

    def dessiner(self, calque, m, t, h, w):
        m[0] += m[2]
        m[1] += m[3]
        # la traînée (en haut de l'image d'origine) doit pointer dans la direction -vitesse
        angle = math.degrees(math.atan2(-m[2], m[3]))
        incruster(calque.bgr, self.image, (m[0], m[1]), m[4], angle, (0.5, 0.72), calque.alpha)
        return m[0] + m[4] > 0 and m[1] - m[4] < h


class Animations:
    """Catalogue des animations. Le sourire et le mouvement de la tête peuvent chacun
    déclencher n'importe laquelle (choix dans le menu)."""

    def __init__(self):
        self.catalogue = [
            Neige(), Pluie(), Confettis(),
            Sprites("Pièces d'or", piece_qui_tourne(), (0.035, 0.05), (0.008, 0.013), 0.6),
            Sprites("Cœurs", ["coeur.png"], (0.03, 0.055), (0.004, 0.008), 0.5, rotation=1.5),
            Sprites("Étoiles", ["etoile.png"], (0.03, 0.05), (0.006, 0.01), 0.6, rotation=4),
            Sprites("Ballons", ["ballon_rouge.png", "ballon_bleu.png", "ballon_jaune.png", "ballon_vert.png"],
                    (0.05, 0.07), (0.006, 0.01), 0.25, sens=-1, balancement=0.01, vitesse_images=0),
            Traversee("Oiseaux", ["oiseau_1.png", "oiseau_2.png"], (0.06, 0.1), (0.08, 0.45), (0.008, 0.014), 0.125),
            Traversee("Voitures", ["voiture.png"], (0.2, 0.26), (0.86, 0.9), (0.012, 0.02), 0.1, ondulation=0),
            Traversee("Chauves-souris", ["chauve_souris_1.png", "chauve_souris_2.png"], (0.06, 0.09), (0.05, 0.5),
                      (0.012, 0.02), 0.2, ondulation=0.02, battements=14),
            Traversee("Soucoupes volantes", ["soucoupe.png"], (0.1, 0.14), (0.08, 0.4), (0.008, 0.012), 0.1,
                      ondulation=0.015, inclinaison=10),
            EtoilesFilantes(),
            Meteorites(),
        ]
        self.noms = [a.nom for a in self.catalogue]

    def mettre_a_jour(self, h, w, declenchees, t):
        """declenchees : numéros des animations dont l'événement est détecté à cette image."""
        for k in set(declenchees):
            self.catalogue[k].ajouter(h, w)
        calque = Calque(h, w)
        for anim in self.catalogue:
            if not anim.vide():
                anim.avancer(calque, t)
        return calque

    def active(self):
        return not all(a.vide() for a in self.catalogue)

    def vider(self):
        for a in self.catalogue:
            a.objets = []
