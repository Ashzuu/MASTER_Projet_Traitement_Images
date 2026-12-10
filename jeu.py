# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Mini-jeu « Attrape les étoiles » : on joue avec la tête, sans clavier ni souris.
Des étoiles et des météorites tombent ; la tête (détectée par le classifieur de Haar)
attrape les étoiles (+1 point, +2 en souriant) et doit éviter les météorites
(-3 points, l'écran tremble). Une partie dure 30 secondes ; le meilleur score est
enregistré dans meilleur_score.txt.
"""
import math
import os
import random

import cv2
import numpy as np

from incrustation import charger, incruster
from texte import ecrire

DUREE = 30.0
PREPARATION = 3.0          # « 3, 2, 1, partez ! »
AFFICHAGE_RESULTAT = 4.0


class MiniJeu:
    def __init__(self, dossier):
        self.fichier_record = os.path.join(dossier, "meilleur_score.txt")
        self.record = self.lire_record()
        self.etoile = charger("etoile.png")
        self.meteorite = charger("meteorite.png")
        self.etat = "arret"                 # arret -> preparation -> partie -> resultat -> arret
        self.score = 0
        self.objets, self.effets = [], []
        self.debut = self.precedent = self.prochain = 0.0
        self.secousse = self.flash = 0
        self.nouveau_record = False

    def lire_record(self):
        try:
            with open(self.fichier_record, encoding="utf-8") as f:
                return int(f.read().strip() or 0)
        except (OSError, ValueError):
            return 0

    def demarrer(self, t):
        self.etat = "preparation"
        self.debut = self.precedent = self.prochain = t
        self.score = 0
        self.objets, self.effets = [], []
        self.nouveau_record = False

    def arreter(self):
        self.etat = "arret"
        self.objets, self.effets = [], []

    # ------------------------------------------------------------------------------------
    def mettre_a_jour(self, image, visage, sourire, t):
        h, w = image.shape[:2]
        dt = min(max(t - self.precedent, 0.0), 0.1)        # temps écoulé depuis l'image précédente
        self.precedent = t
        ecoule = t - self.debut
        if self.etat == "preparation":
            if ecoule >= PREPARATION:
                self.etat, self.debut = "partie", t
            else:
                n = int(PREPARATION - ecoule) + 1
                self.bandeau(image, "Attrape les étoiles avec ta tête !", "Sourire = points x2   ·   évite les météorites")
                ecrire(image, str(n), w // 2, h // 2 - 60, 110, (80, 230, 255), True, 5, "centre")
                return image
        elif self.etat == "partie":
            if ecoule >= DUREE:
                self.terminer(t)
            else:
                self.jouer(image, visage, sourire, t, dt, ecoule)
        if self.etat == "resultat":
            if t - self.debut >= AFFICHAGE_RESULTAT:
                self.etat = "arret"
            else:
                titre = "Nouveau record : %d !" % self.score if self.nouveau_record else "Score : %d" % self.score
                self.bandeau(image, "Partie terminée !  " + titre, "Meilleur score : %d   ·   J pour rejouer" % self.record)
        return image

    def terminer(self, t):
        self.etat, self.debut = "resultat", t
        self.objets = []
        if self.score > self.record:
            self.record, self.nouveau_record = self.score, True
            try:
                with open(self.fichier_record, "w", encoding="utf-8") as f:
                    f.write(str(self.score))
            except OSError:
                pass

    def jouer(self, image, visage, sourire, t, dt, ecoule):
        h, w = image.shape[:2]
        difficulte = 1 + ecoule / 15                        # ça tombe de plus en plus vite
        if t >= self.prochain:
            meteorite = random.random() < 0.25
            taille = (0.07 if meteorite else 0.05) * w
            self.objets.append([meteorite, random.uniform(0.08, 0.92) * w, -taille,
                                random.uniform(0.22, 0.34) * h * difficulte, taille, random.uniform(0, 360)])
            self.prochain = t + random.uniform(0.35, 0.7) / difficulte
        # zone d'attrapage : un cercle autour de la tête
        tete = None
        if visage is not None:
            x, y, fw, fh = visage.rect
            tete = (x + fw / 2, y + 0.45 * fh, 0.7 * fw)
        restants = []
        for o in self.objets:
            meteorite, ox, oy, vitesse, taille, angle = o
            o[2] += vitesse * dt
            o[5] += 200 * dt
            if tete is not None and math.hypot(ox - tete[0], o[2] - tete[1]) < tete[2] + taille / 2:
                if meteorite:
                    self.score = max(0, self.score - 3)
                    self.secousse, self.flash = 10, 8
                    self.effets.append(["-3", ox, o[2], t, (60, 60, 255)])
                else:
                    gain = 2 if sourire else 1
                    self.score += gain
                    self.effets.append(["+%d%s" % (gain, "  sourire !" if sourire else ""), ox, o[2], t, (80, 240, 255)])
                continue
            if o[2] - taille < h:
                restants.append(o)
                if meteorite:   # traînée vers le haut : la météorite tombe tout droit
                    incruster(image, self.meteorite, (ox, o[2]), taille, 0, (0.5, 0.72))
                else:
                    incruster(image, self.etoile, (ox, o[2]), taille, angle, (0.5, 0.5))
        self.objets = restants
        # points gagnés ou perdus : le texte monte et disparaît en 0,8 s
        effets = []
        for texte, ex, ey, t0, couleur in self.effets:
            age = t - t0
            if age < 0.8:
                ecrire(image, texte, int(ex), int(ey - 120 * age), 30, couleur, True, 3, "centre", 1 - age / 0.8)
                effets.append([texte, ex, ey, t0, couleur])
        self.effets = effets
        if tete is not None:
            cv2.circle(image, (int(tete[0]), int(tete[1])), int(tete[2]), (80, 230, 255), 2, cv2.LINE_AA)
        # tableau des scores
        restant = max(0.0, DUREE - ecoule)
        ecrire(image, "Score : %d" % self.score, w // 2, 10, 34, (255, 255, 255), True, 3, "centre")
        ecrire(image, "Record : %d" % self.record, w - 14, 14, 20, (200, 230, 255), True, 2, "droite")
        x0, x1, yb = w // 2 - 120, w // 2 + 120, 58
        cv2.rectangle(image, (x0, yb), (x1, yb + 10), (60, 40, 30), -1)
        couleur = (80, 220, 120) if restant > 10 else (60, 60, 255)
        cv2.rectangle(image, (x0, yb), (x0 + int((x1 - x0) * restant / DUREE), yb + 10), couleur, -1)
        cv2.rectangle(image, (x0, yb), (x1, yb + 10), (255, 255, 255), 1)
        # coup de météorite : flash rouge et tremblement de l'image
        if self.flash > 0:
            rouge = np.zeros_like(image)
            rouge[:] = (0, 0, 255)
            image[:] = cv2.addWeighted(image, 1.0, rouge, 0.06 * self.flash, 0)
            self.flash -= 1
        if self.secousse > 0:
            dx, dy = random.randint(-self.secousse, self.secousse), random.randint(-self.secousse, self.secousse)
            M = np.float32([[1, 0, dx], [0, 1, dy]])
            image[:] = cv2.warpAffine(image, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
            self.secousse -= 1

    @staticmethod
    def bandeau(image, ligne1, ligne2):
        h, w = image.shape[:2]
        zone = image[h - 92:h - 12, 20:w - 20]
        cv2.addWeighted(zone, 0.35, np.full_like(zone, (60, 35, 25)), 0.65, 0, zone)
        ecrire(image, ligne1, w // 2, h - 86, 26, (255, 255, 255), True, 2, "centre")
        ecrire(image, ligne2, w // 2, h - 48, 18, (200, 230, 255), False, 2, "centre")
