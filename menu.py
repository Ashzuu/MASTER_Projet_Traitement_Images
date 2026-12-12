# Projet Traitement d'images - Valentin PERROUX & Evan DYNAK
# M1 Informatique en alternance - Université Lyon 2

import cv2
import numpy as np

LARGEUR_MENU = 280

# Univers : combinaisons toutes pretes (touche U ou clic sur la ligne)
UNIVERS = {
    "Aucun": {},
    "Pirate": {"visage": "Pirate", "parties": "Cache-oeil", "fond": "Ile", "sourire": "Pieces",
               "mouvement": "Oiseaux", "filtre": "Vintage", "intensite": 50},
    "Astronaute": {"visage": "Casque", "fond": "Espace", "sourire": "Etoiles", "mouvement": "Soucoupes"},
    "Super-heros": {"parties": "Masque heros", "fond": "Nuit", "sourire": "Etoiles", "mouvement": "Voitures",
                    "filtre": "Cartoon"},
    "Fete": {"visage": "Fete", "parties": "Lunettes", "fond": "Flou", "sourire": "Coeurs",
             "mouvement": "Ballons", "filtre": "Contraste"},
    "Photomaton": {"parties": "Nez rouge", "effet": "Gros yeux", "sourire": "Coeurs", "filtre": "Photomaton"},
}


class Menu:
    def __init__(self, catalogues):
        self.catalogues = catalogues
        self.actif = {
            "univers": False,
            "debug": True,
            "filtre": False,
            "visage": False,
            "parties": False,
            "sourire": False,
            "mouvement": False,
            "fond": False,
            "effet": False,
            "miroir": False,
        }
        self.choix = {
            "univers": 0,
            "filtre": 0,
            "visage": 0,
            "parties": 0,
            "sourire": 0,
            "mouvement": 0,
            "fond": 0,
            "effet": 0,
        }
        self.intensite = 100   # intensite du filtre en %
        self.lignes = [
            ("U", "Univers", "univers", True),
            ("1", "Detection", "debug", False),
            ("2", "Filtre (F)", "filtre", True),
            ("", "Intensite (K/L)", "intensite", None),
            ("3", "Visage (V)", "visage", True),
            ("4", "Parties (P)", "parties", True),
            ("5", "Sourire (N)", "sourire", True),
            ("6", "Mouvement (O)", "mouvement", True),
            ("7", "Fond (B)", "fond", True),
            ("8", "Effet (E)", "effet", True),
            ("9", "Miroir", "miroir", False),
        ]
        self.zones = []
        self.demande_action = None

    def basculer(self, cle):
        if cle == "univers":
            self.appliquer_univers(0 if self.choix["univers"] else 1)
        else:
            self.actif[cle] = not self.actif[cle]

    def suivant(self, cle, pas=1):
        n = len(self.catalogues[cle])
        if cle == "univers":
            self.appliquer_univers((self.choix["univers"] + pas) % n)
            return
        self.choix[cle] = (self.choix[cle] + pas) % n
        self.actif[cle] = True

    def changer_intensite(self, pas):
        self.intensite = int(np.clip(self.intensite + 10 * pas, 10, 100))
        self.actif["filtre"] = True

    def appliquer_univers(self, index):
        self.choix["univers"] = index
        self.actif["univers"] = index != 0
        reglages = UNIVERS[self.catalogues["univers"][index]]
        for cle in ("filtre", "visage", "parties", "sourire", "mouvement", "fond", "effet"):
            nom = reglages.get(cle)
            self.actif[cle] = nom is not None
            if nom is not None:
                self.choix[cle] = self.catalogues[cle].index(nom)
        self.intensite = reglages.get("intensite", 100)

    def tout_activer(self):
        for cle in ("filtre", "visage", "parties", "sourire", "mouvement", "fond", "effet"):
            self.actif[cle] = True

    def reset(self):
        # tout desactiver sauf le miroir (sinon l'image de la webcam se retourne d'un coup)
        for cle in self.actif:
            if cle != "miroir":
                self.actif[cle] = False
        self.choix["univers"] = 0
        self.intensite = 100

    def nom_choix(self, cle):
        return self.catalogues[cle][self.choix[cle]]

    def clic(self, x, y, droit=False):
        for x0, y0, x1, y1, action in self.zones:
            if x0 <= x <= x1 and y0 <= y <= y1:
                action(droit)
                return

    def dessiner(self, hauteur, infos):
        img = np.full((hauteur, LARGEUR_MENU, 3), (42, 30, 24), dtype=np.uint8)
        cv2.line(img, (LARGEUR_MENU - 1, 0), (LARGEUR_MENU - 1, hauteur), (90, 75, 65), 2)

        cv2.putText(img, "Projet Traitement Images", (12, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)

        self.zones = []
        y = 38
        h_ligne = 24

        for num, label, cle, a_choix in self.lignes:
            if a_choix is None:
                # ligne de reglage de l'intensite du filtre : boutons - et +
                cv2.putText(img, f"    {label}: {self.intensite}%", (32, y + 17),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 210, 220), 1)
                for i, (signe, pas) in enumerate((("-", -1), ("+", 1))):
                    bx = 218 + i * 28
                    cv2.rectangle(img, (bx, y + 4), (bx + 22, y + 20), (220, 220, 220), 1)
                    cv2.putText(img, signe, (bx + 6, y + 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    self.zones.append((bx, y, bx + 24, y + h_ligne - 1,
                                       lambda _droit, p=pas: self.changer_intensite(p)))
                y += h_ligne
                continue

            on = self.actif[cle]
            # Case a cocher
            cv2.rectangle(img, (10, y + 5), (24, y + 19), (220, 220, 220), 1)
            if on:
                cv2.rectangle(img, (12, y + 7), (22, y + 17), (90, 220, 110), -1)

            texte = f"[{num}] {label}"
            if a_choix:
                texte += ": " + self.nom_choix(cle)
            couleur = (255, 255, 255) if on else (160, 160, 160)
            cv2.putText(img, texte, (32, y + 17),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, couleur, 1)

            if a_choix:
                self.zones.append((0, y, 155, y + h_ligne - 1,
                                   lambda droit, c=cle: self.suivant(c, 1) if droit else self.basculer(c)))
                self.zones.append((156, y, LARGEUR_MENU, y + h_ligne - 1,
                                   lambda _droit, c=cle: self.suivant(c, 1)))
            else:
                self.zones.append((0, y, LARGEUR_MENU, y + h_ligne - 1,
                                   lambda _droit, c=cle: self.basculer(c)))
            y += h_ligne

        # Boutons d'action
        y += 8
        boutons = [
            ("Photo (S)", "photo"),
            ("Stop (C)" if infos.get("rec") else "Video (C)", "video"),
            ("Tout (A)", "tout"),
            ("Reset (R)", "reset"),
            ("Quitter (Q)", "quitter"),
        ]
        bw = (LARGEUR_MENU - 30) // 2
        for i, (titre, action) in enumerate(boutons):
            bx = 10 + (i % 2) * (bw + 10)
            by = y + (i // 2) * 30
            fond = (40, 40, 190) if action == "video" and infos.get("rec") else (95, 70, 55)
            cv2.rectangle(img, (bx, by), (bx + bw, by + 24), fond, -1)
            cv2.rectangle(img, (bx, by), (bx + bw, by + 24), (170, 150, 130), 1)
            cv2.putText(img, titre, (bx + 12, by + 17),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 1)

            def make_btn(act=action):
                return lambda _droit: setattr(self, "demande_action", act)

            self.zones.append((bx, by, bx + bw, by + 24, make_btn()))

        # Infos en bas
        y += 3 * 30 + 14
        lignes_info = [
            f"{infos['source']} | FPS: {infos['fps']:.0f} | Visages: {infos['visages']}",
            f"Sourire: {'OUI' if infos['sourire'] else 'non'} | Bouge: {'OUI' if infos['bouge'] else 'non'}",
            "Espace: tester animations",
            "Clic gauche: on/off | Clic droit: suivant",
        ]
        for txt in lignes_info:
            if y + 12 < hauteur:
                cv2.putText(img, txt, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (200, 210, 220), 1)
                y += 16

        return img
