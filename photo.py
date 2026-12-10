# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Photos : selfie automatique quand on sourit (compte à rebours 3, 2, 1, flash) et
mise en forme « photo instantanée » (cadre blanc et légende). Toutes les images
enregistrées sont signées de façon invisible (tatouage du TD3).
"""
import time

import cv2
import numpy as np

import tatouage
from texte import ecrire

AUTEURS = "Valentin PERROUX et Evan DYNAK"


def signature(details=""):
    return "%s - M1 Informatique en alternance - Université Lyon 2 - %s%s" % (
        AUTEURS, time.strftime("%d/%m/%Y %H:%M:%S"), (" - " + details) if details else "")


def enregistrer(chemin, image, details=""):
    """PNG (sans perte) avec la signature cachée dans les bits de poids faible."""
    tatouage.enregistrer(chemin, image, signature(details))


def polaroid(image, legende):
    """Cadre blanc plus large en bas, avec la légende écrite à la main... ou presque."""
    h, w = image.shape[:2]
    bord = max(12, w // 28)
    bas = max(60, h // 6)
    cadre = np.full((h + bord + bas, w + 2 * bord, 3), (245, 248, 250), np.uint8)
    cadre[bord:bord + h, bord:bord + w] = image
    ecrire(cadre, legende, cadre.shape[1] // 2, bord + h + bas // 2 - 18, 26, (70, 50, 40), True, 0, "centre")
    ecrire(cadre, time.strftime("%d/%m/%Y"), cadre.shape[1] - bord, bord + h + bas - 26, 14, (120, 110, 100),
           False, 0, "droite")
    return cadre


class Selfie:
    """attente --(sourire)--> compte à rebours (3 s) --> photo + flash --> pause (4 s) --> attente"""

    def __init__(self):
        self.etat = "attente"
        self.debut = 0.0
        self.fin_pause = 0.0
        self.flash = -10.0

    def mettre_a_jour(self, actif, sourire, t):
        """Renvoie True à l'instant où la photo doit être prise."""
        if not actif:
            self.etat = "attente"
            return False
        if self.etat == "attente" and sourire and t >= self.fin_pause:
            self.etat, self.debut = "compte", t
        elif self.etat == "compte" and t - self.debut >= 3:
            self.etat = "attente"
            self.fin_pause = t + 4
            self.flash = t
            return True
        return False

    def dessiner(self, image, t, actif):
        h, w = image.shape[:2]
        if actif and self.etat == "attente" and t >= self.fin_pause:
            ecrire(image, "Selfie : souris !", w - 12, 44, 20, (255, 255, 255), True, 2, "droite")
        if self.etat == "compte":
            n = 3 - int(t - self.debut)
            fraction = (t - self.debut) % 1                      # le chiffre rétrécit pendant la seconde
            ecrire(image, str(n), w // 2, h // 2 - 90, int(150 - 50 * fraction), (255, 255, 255), True, 6, "centre")
        ecoule = t - self.flash
        if 0 <= ecoule < 0.6:                                     # flash blanc qui s'estompe
            blanc = np.full_like(image, 255)
            image[:] = cv2.addWeighted(image, 1.0, blanc, 1 - ecoule / 0.6, 0)
