# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import math
import os
import cv2
import numpy as np

DOSSIER = os.path.dirname(os.path.abspath(__file__))


def charger_cascade(nom):
    chemin = os.path.join(DOSSIER, "haarcascades", nom)
    if not os.path.exists(chemin):
        chemin = os.path.join(cv2.data.haarcascades, nom)
    cascade = cv2.CascadeClassifier(chemin)
    if cascade.empty():
        raise FileNotFoundError("Cascade introuvable : " + nom)
    return cascade


class Detecteur:
    def __init__(self):
        self.cascade_visage = charger_cascade("haarcascade_frontalface_alt2.xml")
        self.cascade_yeux = charger_cascade("haarcascade_eye_tree_eyeglasses.xml")
        self.cascade_sourire = charger_cascade("haarcascade_smile.xml")
        self.visages = []
        self.compteur = 0

    def analyser(self, image):
        gris = cv2.equalizeHist(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY))
        echelle = min(1.0, 480.0 / gris.shape[1])
        petit = cv2.resize(gris, None, fx=echelle, fy=echelle) if echelle < 1 else gris

        # Recherche dans toute l'image 1 fois sur 8 (ou si aucun visage n'est suivi),
        # sinon seulement autour des visages deja trouves : beaucoup plus rapide
        self.compteur += 1
        if self.compteur % 8 == 0 or not self.visages:
            rects = self.cascade_visage.detectMultiScale(petit, 1.15, 5, minSize=(45, 45))
            rects = [np.array(r, dtype=float) / echelle for r in rects]
        else:
            rects = self._chercher_autour(petit, echelle)
        rects.sort(key=lambda r: -r[2] * r[3])

        # Association simple avec les visages de l'image precedente pour lisser
        anciens = list(self.visages)
        nouveaux = []
        for r in rects[:3]:
            cx, cy = r[0] + r[2] / 2, r[1] + r[3] / 2
            meilleur = None
            dist_min = 0.55 * r[2]
            for v in anciens:
                vx, vy, vw, vh = v["rect"]
                d = math.hypot(cx - (vx + vw / 2), cy - (vy + vh / 2))
                if d < dist_min:
                    dist_min = d
                    meilleur = v
            if meilleur is None:
                v = {
                    "rect": r,
                    "yeux": None,
                    "angle": 0.0,
                    "sourire_cpt": 0,
                    "bouge_cpt": 0,
                    "perdu": 0,
                    "prev_centre": np.array([cx, cy]),
                    "yeux_rects": [],
                    "sourire_rect": None,
                }
            else:
                anciens.remove(meilleur)
                v = meilleur
                v["rect"] = 0.55 * v["rect"] + 0.45 * r
                v["perdu"] = 0
            nouveaux.append(v)

        for v in anciens:
            v["perdu"] += 1
            if v["perdu"] <= 3:
                nouveaux.append(v)

        for v in nouveaux:
            self._analyser_details(gris, v)

        self.visages = nouveaux
        return self.visages

    def _chercher_autour(self, petit, echelle):
        rects = []
        H, W = petit.shape
        for v in self.visages:
            x, y, w, h = v["rect"] * echelle
            x0, y0 = max(0, int(x - w / 2)), max(0, int(y - h / 2))
            x1, y1 = min(W, int(x + 1.5 * w)), min(H, int(y + 1.5 * h))
            if x1 - x0 < 20 or y1 - y0 < 20:
                continue
            trouves = self.cascade_visage.detectMultiScale(
                petit[y0:y1, x0:x1], 1.1, 5,
                minSize=(int(0.7 * w), int(0.7 * w)), maxSize=(int(1.4 * w) + 1, int(1.4 * w) + 1)
            )
            for (rx, ry, rw, rh) in trouves:
                r = np.array([rx + x0, ry + y0, rw, rh], dtype=float) / echelle
                # pas deux fois le meme visage (si deux zones de recherche se chevauchent)
                if all(abs(r[0] - q[0]) > 0.3 * q[2] or abs(r[1] - q[1]) > 0.3 * q[3] for q in rects):
                    rects.append(r)
        return rects

    def _analyser_details(self, gris, v):
        x, y, w, h = v["rect"].astype(int)
        H, W = gris.shape
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)

        # 1. Yeux (moitie superieure du visage)
        yeux_y0 = max(0, y + int(0.18 * h))
        yeux_y1 = min(H, y + int(0.58 * h))
        roi_yeux = gris[yeux_y0:yeux_y1, x0:x1]
        v["yeux_rects"] = []
        paire = None
        if roi_yeux.size > 0:
            yeux = self.cascade_yeux.detectMultiScale(roi_yeux, 1.1, 3, minSize=(20, 20))
            v["yeux_rects"] = [(x0 + ex, yeux_y0 + ey, ew, eh) for (ex, ey, ew, eh) in yeux]
            gauche = [e for e in v["yeux_rects"] if e[0] + e[2] / 2 < x + w / 2]
            droite = [e for e in v["yeux_rects"] if e[0] + e[2] / 2 >= x + w / 2]
            if gauche and droite:
                g = max(gauche, key=lambda e: e[2])
                d = max(droite, key=lambda e: e[2])
                cgx, cgy = g[0] + g[2] / 2, g[1] + g[3] / 2
                cdx, cdy = d[0] + d[2] / 2, d[1] + d[3] / 2
                if 0.2 * w < cdx - cgx < 0.65 * w and abs(cdy - cgy) < 0.25 * w:
                    paire = np.array([cgx, cgy, cdx, cdy], dtype=float)

        estimation = np.array([x + 0.32 * w, y + 0.40 * h, x + 0.68 * w, y + 0.40 * h], dtype=float)
        cible = paire if paire is not None else estimation
        if v["yeux"] is None:
            v["yeux"] = cible
        else:
            alpha = 0.5 if paire is not None else 0.25
            v["yeux"] = (1 - alpha) * v["yeux"] + alpha * cible

        xg, yg, xd, yd = v["yeux"]
        angle = math.degrees(math.atan2(yd - yg, xd - xg))
        v["angle"] = float(np.clip(0.6 * v["angle"] + 0.4 * angle, -35, 35))
        v["ecart"] = max(math.hypot(xd - xg, yd - yg), 1.0)
        v["milieu_yeux"] = np.array([(xg + xd) / 2, (yg + yd) / 2])

        # 2. Sourire (moitie inferieure du visage)
        s_x0, s_x1 = max(0, x + int(0.15 * w)), min(W, x + int(0.85 * w))
        s_y0, s_y1 = max(0, y + int(0.58 * h)), y1
        roi_sourire = gris[s_y0:s_y1, s_x0:s_x1]
        v["sourire_rect"] = None
        if roi_sourire.size > 0:
            s = self.cascade_sourire.detectMultiScale(
                roi_sourire, 1.35, 18, minSize=(max(15, int(0.3 * w)), max(10, int(0.15 * h)))
            )
            if len(s) > 0:
                sx, sy, sw, sh = max(s, key=lambda e: e[2])
                v["sourire_rect"] = (s_x0 + sx, s_y0 + sy, sw, sh)
                v["sourire_cpt"] = 5
            else:
                v["sourire_cpt"] = max(0, v["sourire_cpt"] - 1)
        v["sourire"] = v["sourire_cpt"] > 0

        # 3. Mouvement de la tete
        centre = np.array([x + w / 2, y + h / 2], dtype=float)
        deplacement = np.linalg.norm(centre - v["prev_centre"]) / max(w, 1)
        v["prev_centre"] = centre
        if deplacement > 0.045:
            v["bouge_cpt"] = 8
        else:
            v["bouge_cpt"] = max(0, v["bouge_cpt"] - 1)
        v["bouge"] = v["bouge_cpt"] > 0


def point_visage(v, k):
    """Point le long de l'axe du visage (k=0 : milieu des yeux, k>0 : vers le bas)."""
    a = math.radians(v["angle"])
    bas = np.array([-math.sin(a), math.cos(a)])
    return v["milieu_yeux"] + bas * k * v["ecart"]


def dessiner_debug(image, visages):
    for v in visages:
        x, y, w, h = v["rect"].astype(int)
        cv2.rectangle(image, (x, y), (x + w, y + h), (255, 0, 255), 2)
        xg, yg, xd, yd = v["yeux"].astype(int)
        cv2.circle(image, (xg, yg), max(4, w // 14), (255, 140, 0), 2)
        cv2.circle(image, (xd, yd), max(4, w // 14), (255, 140, 0), 2)

        nez = point_visage(v, 0.6).astype(int)
        bouche = point_visage(v, 1.0).astype(int)
        cv2.drawMarker(image, tuple(nez), (0, 255, 255), cv2.MARKER_CROSS, 10, 2)
        cv2.drawMarker(image, tuple(bouche), (0, 255, 255), cv2.MARKER_CROSS, 10, 2)

        if v["sourire_rect"] is not None:
            sx, sy, sw, sh = v["sourire_rect"]
            cv2.rectangle(image, (sx, sy), (sx + sw, sy + sh), (0, 220, 0), 2)

        etat = []
        if v["sourire"]:
            etat.append("Sourire")
        if v["bouge"]:
            etat.append("Mouvement")
        if etat:
            cv2.putText(image, " + ".join(etat), (x, y + h + 22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 230, 0), 2)
