# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
« Pouvoirs » : effets lumineux qui partent du visage, déclenchés par le sourire
(yeux laser, souffle de feu, aura magique), par le mouvement de la tête
(onomatopées de bande dessinée) ou toujours actifs (yeux brillants).

Les effets lumineux sont dessinés sur un calque noir puis AJOUTÉS à l'image
(addition saturée : les zones qui se superposent deviennent blanches, comme une
vraie lumière), avec un halo obtenu en floutant ce calque.
"""
import math
import random

import cv2
import numpy as np

from incrustation import charger, incruster

POUVOIRS = ["Yeux laser", "Souffle de feu", "Aura magique", "Onomatopées", "Yeux brillants"]
DECLENCHEURS = {"Yeux laser": "sourire", "Souffle de feu": "sourire", "Aura magique": "sourire",
                "Onomatopées": "mouvement", "Yeux brillants": "toujours"}
BULLES = ["bulle_boum.png", "bulle_paf.png", "bulle_wizz.png", "bulle_bing.png", "bulle_vlan.png"]


def halo(image, couche, force=1.6):
    """image + couche + version floutée de la couche (calculée en quart de taille)."""
    h, w = image.shape[:2]
    petit = cv2.resize(couche, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    flou = cv2.resize(cv2.GaussianBlur(petit, (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR)
    sortie = cv2.add(image, couche)
    return cv2.addWeighted(sortie, 1.0, flou, force, 0)


def tourner(vecteur, degres):
    a = math.radians(degres)
    x, y = vecteur
    return np.array([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)])


class Pouvoirs:
    def __init__(self):
        self.feu = []                   # particules : [x, y, vx, vy, age, duree, taille]
        self.bulles = []                # [image, x, y, angle, taille, age, duree]
        self.attente_bulle = 0
        self.intensite = 0.0            # montée et descente progressives de l'effet
        self.images_bulles = [charger(nom) for nom in BULLES]

    def actifs(self):
        return bool(self.feu or self.bulles or self.intensite > 0.02)

    def appliquer(self, image, nom, visage, actif, t, masque):
        """Dessine le pouvoir nom (si actif), puis fait vivre les effets déjà lancés."""
        h, w = image.shape[:2]
        couche = np.zeros_like(image)
        self.intensite += (1.0 - self.intensite) * 0.35 if actif else -self.intensite * 0.25
        if visage is not None:
            if nom == "Yeux laser" and self.intensite > 0.05:
                self.laser(couche, visage, t)
            elif nom == "Aura magique" and self.intensite > 0.05:
                self.aura(couche, visage, t)
            elif nom == "Yeux brillants":
                self.yeux_brillants(couche, visage, t)
            elif nom == "Souffle de feu" and actif:
                self.emettre_feu(visage)
            elif nom == "Onomatopées" and actif:
                self.lancer_bulle(visage)
        self.dessiner_feu(couche, visage)
        if couche.any():
            np.maximum(masque, couche.max(axis=2), out=masque)
            image = halo(image, couche)
        self.dessiner_bulles(image, masque)
        return image

    # --- yeux laser ----------------------------------------------------------------------
    def laser(self, couche, v, t):
        """Deux rayons partent des yeux vers un point devant la personne. Pencher la tête
        oriente les rayons (angle de la tête amplifié) ; ils balayent aussi doucement."""
        d = v.ecart_yeux()
        k = self.intensite
        direction = tourner(v.vers_le_bas(), 2.5 * v.angle + 22 * math.sin(t * 1.7))
        cible = v.milieu_yeux() + direction * 9 * d
        cx, cy = int(cible[0]), int(cible[1])
        xg, yg, xd, yd = v.yeux
        for ex, ey in ((xg, yg), (xd, yd)):
            depart = (int(ex), int(ey))
            cv2.line(couche, depart, (cx, cy), (0, 0, int(255 * k)), max(2, int(0.2 * d * k)), cv2.LINE_AA)
            cv2.line(couche, depart, (cx, cy), (int(150 * k), int(150 * k), int(255 * k)), max(1, int(0.06 * d)),
                     cv2.LINE_AA)
            cv2.circle(couche, depart, int(0.28 * d * k) + 1, (int(90 * k), int(90 * k), int(255 * k)), -1, cv2.LINE_AA)
        # étincelles au point d'impact
        for _ in range(12):
            a = random.uniform(0, 2 * math.pi)
            longueur = random.uniform(0.3, 1.2) * d
            fin = (int(cx + longueur * math.cos(a)), int(cy + longueur * math.sin(a)))
            cv2.line(couche, (cx, cy), fin, (0, int(180 * k), int(255 * k)), 2, cv2.LINE_AA)
        cv2.circle(couche, (cx, cy), int(0.5 * d * k) + 1, (int(120 * k), int(200 * k), int(255 * k)), -1, cv2.LINE_AA)

    # --- souffle de feu : système de particules --------------------------------------------
    def emettre_feu(self, v):
        d = v.ecart_yeux()
        bouche = v.point(1.0)
        direction = tourner(v.vers_le_bas(), 1.5 * v.angle)
        normale = np.array([-direction[1], direction[0]])
        for _ in range(18):
            vitesse = random.uniform(0.16, 0.3) * d
            ecart = random.uniform(-0.45, 0.45) * vitesse
            vx, vy = direction * vitesse + normale * ecart
            self.feu.append([bouche[0], bouche[1], vx, vy, 0, random.randint(16, 28), d])
        self.feu = self.feu[-600:]

    def dessiner_feu(self, couche, v):
        """Chaque particule grossit, monte un peu (air chaud) et change de couleur :
        blanc-jaune (très chaud) -> orange -> rouge -> fumée qui disparaît."""
        restantes = []
        for p in self.feu:
            p[0] += p[2]
            p[1] += p[3]
            p[3] -= 0.006 * p[6]
            p[4] += 1
            f = p[4] / p[5]
            if f >= 1:
                continue
            if f < 0.15:
                couleur = (170, 250, 255)
            elif f < 0.4:
                couleur = (20, 190, 255)
            elif f < 0.7:
                couleur = (0, 90, 240)
            else:
                couleur = (0, 20, 120)
            attenuation = 1 - f * 0.7
            couleur = tuple(int(c * attenuation * 0.65) for c in couleur)
            rayon = int(p[6] * (0.08 + 0.42 * f))
            cv2.circle(couche, (int(p[0]), int(p[1])), max(rayon, 1), couleur, -1, cv2.LINE_AA)
            restantes.append(p)
        self.feu = restantes

    # --- aura magique -----------------------------------------------------------------------
    def aura(self, couche, v, t):
        """Étincelles qui tournent autour de la tête sur deux anneaux (sens opposés)."""
        x, y, fw, fh = v.rect
        cx, cy = x + fw / 2, y + 0.45 * fh
        d = v.ecart_yeux()
        k = self.intensite
        couleurs = [(60, 210, 255), (255, 120, 210), (255, 235, 120)]
        for i in range(30):
            sens = 1 if i % 2 == 0 else -1
            a = i * 2 * math.pi / 30 + sens * t * 1.4
            rx, ry = (0.95 * fw, 1.15 * fh) if sens == 1 else (1.2 * fw, 0.9 * fh)
            px = int(cx + rx * math.cos(a))
            py = int(cy + ry * math.sin(a) + 0.08 * fh * math.sin(t * 3 + i))
            taille = max(2, int(0.12 * d * k * (1 + 0.5 * math.sin(t * 7 + i))))
            c = tuple(int(v_ * k) for v_ in couleurs[i % 3])
            cv2.line(couche, (px - taille, py), (px + taille, py), c, 2, cv2.LINE_AA)
            cv2.line(couche, (px, py - taille), (px, py + taille), c, 2, cv2.LINE_AA)
            cv2.circle(couche, (px, py), max(1, taille // 3), (255, 255, 255), -1, cv2.LINE_AA)

    # --- yeux brillants ------------------------------------------------------------------------
    @staticmethod
    def yeux_brillants(couche, v, t):
        d = v.ecart_yeux()
        pulsation = 0.8 + 0.2 * math.sin(t * 5)
        xg, yg, xd, yd = v.yeux
        for ex, ey in ((xg, yg), (xd, yd)):
            cv2.circle(couche, (int(ex), int(ey)), int(0.2 * d * pulsation) + 1, (10, 10, 200), -1, cv2.LINE_AA)
            cv2.circle(couche, (int(ex), int(ey)), int(0.08 * d) + 1, (120, 120, 255), -1, cv2.LINE_AA)

    # --- onomatopées de bande dessinée -----------------------------------------------------------
    def lancer_bulle(self, v):
        self.attente_bulle -= 1
        if self.attente_bulle > 0 or len(self.bulles) >= 3:
            return
        x, y, fw, fh = v.rect
        cx, cy = x + fw / 2, y + 0.5 * fh
        dx, dy = random.choice([(-1.45, -0.2), (1.45, -0.2), (-1.2, 0.9), (1.2, 0.9), (0, -1.25)])
        self.bulles.append([random.choice(self.images_bulles), cx + dx * fw, cy + dy * fh,
                            random.uniform(-15, 15), fw * random.uniform(1.0, 1.35), 0, 24])
        self.attente_bulle = 9

    def dessiner_bulles(self, image, masque):
        """Apparition avec rebond (la bulle grossit, dépasse sa taille puis revient) et
        disparition en fondu."""
        restantes = []
        for b in self.bulles:
            img, x, y, angle, taille, age, duree = b
            b[5] += 1
            if age >= duree:
                continue
            if age < 4:
                echelle = 0.3 + 0.85 * age / 4
            elif age < 7:
                echelle = 1.15 - 0.05 * (age - 4)
            else:
                echelle = 1.0
            opacite = 1.0 if age < duree - 6 else (duree - age) / 6
            incruster(image, img, (x, y), taille * echelle, angle, (0.5, 0.5), masque, opacite)
            restantes.append(b)
        self.bulles = restantes
