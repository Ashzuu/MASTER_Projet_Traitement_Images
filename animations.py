# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import math
import random
import cv2

from incrustation import charger_png, incruster

ANIMATIONS_SOURIRE = ["Neige", "Etoiles", "Coeurs", "Pieces"]
ANIMATIONS_MOUVEMENT = ["Oiseaux", "Voitures", "Soucoupes", "Ballons"]


class Animations:
    def __init__(self):
        self.tombants = []      # [type, x, y, vx, vy, taille, angle, phase]
        self.traversants = []   # [type, x, y, vx, taille, phase]
        self.compteur = 0
        self.etoile = charger_png("etoile.png")
        self.coeur = charger_png("coeur.png")
        self.oiseaux = [charger_png("oiseau_1.png"), charger_png("oiseau_2.png")]
        self.voiture = charger_png("voiture.png")
        self.soucoupe = charger_png("soucoupe.png")
        self.piece = charger_png("piece_or.png")
        self.ballons = [charger_png("ballon_" + c + ".png") for c in ("rouge", "bleu", "jaune", "vert")]

    def mettre_a_jour(self, image, declencher_sourire, nom_sourire, declencher_mouv, nom_mouv):
        h, w = image.shape[:2]
        self.compteur += 1

        # 1. Ajout de nouveaux objets si evenement detecte
        if declencher_sourire:
            if nom_sourire == "Neige":
                for _ in range(3):
                    self.tombants.append([
                        "Neige", random.uniform(0, w), -10.0,
                        0.0, random.uniform(3.0, 6.5), random.uniform(3, 8), 0.0, random.uniform(0, 6.28)
                    ])
            elif random.random() < 0.45:
                self.tombants.append([
                    nom_sourire, random.uniform(0.05, 0.95) * w, -30.0,
                    0.0, random.uniform(3.5, 7.0), random.uniform(0.035, 0.055) * w,
                    random.uniform(-20, 20), random.uniform(0, 6.28)
                ])

        if declencher_mouv and self.compteur % 7 == 0:
            if nom_mouv == "Oiseaux":
                y = random.uniform(0.08, 0.45) * h
                taille = random.uniform(0.06, 0.10) * w
            elif nom_mouv == "Voitures":
                y = random.uniform(0.84, 0.90) * h
                taille = random.uniform(0.18, 0.24) * w
            elif nom_mouv == "Ballons":
                y = random.uniform(0.15, 0.60) * h
                taille = random.uniform(0.05, 0.07) * w
            else:  # Soucoupes
                y = random.uniform(0.10, 0.40) * h
                taille = random.uniform(0.09, 0.13) * w
            self.traversants.append([
                nom_mouv, w + taille, y, random.uniform(0.008, 0.015) * w, taille, random.uniform(0, 6.28)
            ])

        # 2. Deplacement et dessin des objets qui tombent
        restants_tombants = []
        for obj in self.tombants:
            kind, x, y, vx, vy, taille, angle, phase = obj
            obj[2] += vy
            obj[6] += 3.0
            px = x + 12.0 * math.sin(self.compteur * 0.08 + phase)
            if kind == "Neige":
                cv2.circle(image, (int(px), int(obj[2])), int(taille), (255, 255, 255), -1)
            elif kind == "Etoiles":
                incruster(image, self.etoile, (px, obj[2]), taille, obj[6])
            elif kind == "Coeurs":
                incruster(image, self.coeur, (px, obj[2]), taille, 10 * math.sin(self.compteur * 0.1 + phase))
            elif kind == "Pieces":
                incruster(image, self.piece, (px, obj[2]), taille)
            if obj[2] - taille < h:
                restants_tombants.append(obj)
        self.tombants = restants_tombants

        # 3. Deplacement et dessin des objets qui traversent de droite a gauche
        restants_trav = []
        for obj in self.traversants:
            kind, x, y, vx, taille, phase = obj
            obj[1] -= vx
            if kind == "Oiseaux":
                py = y + 8.0 * math.sin(self.compteur * 0.2 + phase)
                img_oiseau = self.oiseaux[(self.compteur // 4 + int(phase)) % 2]
                incruster(image, img_oiseau, (obj[1], py), taille)
            elif kind == "Voitures":
                incruster(image, self.voiture, (obj[1], y), taille)
            elif kind == "Soucoupes":
                py = y + 10.0 * math.sin(self.compteur * 0.15 + phase)
                angle = 8.0 * math.cos(self.compteur * 0.15 + phase)
                incruster(image, self.soucoupe, (obj[1], py), taille, angle)
            elif kind == "Ballons":
                py = y + 12.0 * math.sin(self.compteur * 0.1 + phase)
                ballon = self.ballons[int(phase * 10) % 4]   # couleur choisie au hasard
                incruster(image, ballon, (obj[1], py), taille, 6.0 * math.sin(self.compteur * 0.1 + phase))
            if obj[1] + taille > 0:
                restants_trav.append(obj)
        self.traversants = restants_trav
