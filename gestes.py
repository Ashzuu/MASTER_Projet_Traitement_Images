# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Boutons virtuels : on agite la main devant une zone de l'image pour « appuyer »,
sans toucher le clavier.

Détection du mouvement par différence entre deux images successives (comme la
différence avec le fond du TD4, mais avec l'image précédente) : un pixel « bouge »
si sa valeur change de plus de 25. Si assez de pixels bougent dans la zone pendant
plusieurs images, la jauge se remplit ; pleine, l'action est déclenchée. La zone du
visage est ignorée, pour que les mouvements de la tête ne déclenchent rien.
"""
import cv2
import numpy as np

from texte import ecrire


class BoutonsVirtuels:
    def __init__(self):
        self.precedente = None
        #               libellé             action      zone (fractions de la largeur et de la hauteur)
        self.zones = [["Univers", "univers", (0.02, 0.05, 0.2, 0.32), 0.0, 0],
                      ["Photo", "photo", (0.8, 0.05, 0.98, 0.32), 0.0, 0]]

    def mettre_a_jour(self, image, visage):
        """Renvoie la liste des actions déclenchées à cette image."""
        petit = cv2.cvtColor(cv2.resize(image, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA),
                             cv2.COLOR_BGR2GRAY)
        petit = cv2.GaussianBlur(petit, (5, 5), 0)
        actions = []
        if self.precedente is None or self.precedente.shape != petit.shape:
            self.precedente = petit
            return actions
        bouge = cv2.threshold(cv2.absdiff(petit, self.precedente), 25, 255, cv2.THRESH_BINARY)[1]
        self.precedente = petit
        if visage is not None:                       # on ignore la tête (et un peu autour)
            x, y, fw, fh = (visage.rect * 0.25).astype(int)
            bouge[max(0, y - fh // 2):y + 2 * fh, max(0, x - fw // 2):x + fw + fw // 2] = 0
        hp, wp = bouge.shape
        for zone in self.zones:
            x0, y0, x1, y1 = zone[2]
            part = bouge[int(y0 * hp):int(y1 * hp), int(x0 * wp):int(x1 * wp)]
            proportion = part.mean() / 255 if part.size else 0
            if zone[4] > 0:                          # pause après un déclenchement
                zone[4] -= 1
                zone[3] = 0.0
            elif proportion > 0.06:
                zone[3] += 0.12
            else:
                zone[3] = max(0.0, zone[3] - 0.04)
            if zone[3] >= 1:
                actions.append(zone[1])
                zone[3], zone[4] = 0.0, 25
        return actions

    def dessiner(self, image):
        h, w = image.shape[:2]
        for libelle, _, (x0, y0, x1, y1), charge, pause in self.zones:
            a, b = (int(x0 * w), int(y0 * h)), (int(x1 * w), int(y1 * h))
            morceau = image[a[1]:b[1], a[0]:b[0]]
            couleur = (90, 200, 90) if pause > 0 else (70, 45, 30)
            cv2.addWeighted(morceau, 0.6, np.full_like(morceau, couleur), 0.4, 0, morceau)
            cv2.rectangle(image, a, b, (255, 255, 255), 1, cv2.LINE_AA)
            centre = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2 + 8)
            rayon = int(0.28 * min(b[0] - a[0], b[1] - a[1]))
            cv2.circle(image, centre, rayon, (200, 200, 200), 2, cv2.LINE_AA)
            if charge > 0:
                cv2.ellipse(image, centre, (rayon, rayon), -90, 0, 360 * min(charge, 1), (80, 230, 120), 5, cv2.LINE_AA)
            taille = max(10, (b[0] - a[0]) // 9)
            ecrire(image, libelle, centre[0], a[1] + 4, taille, (255, 255, 255), True, 2, "centre")
            ecrire(image, "agiter la main", centre[0], b[1] - taille - 6, max(9, taille - 3), (220, 230, 240), False, 1,
                   "centre")
