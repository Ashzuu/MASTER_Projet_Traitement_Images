# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Interface : panneau de menu à gauche de la vidéo, écran d'aide et écran d'accueil.

Le menu s'utilise :
  - à la souris : case = activer / désactiver, nom = choix suivant,
    clic droit = choix précédent, flèches ‹ › et boutons − + ;
  - au clavier : touche indiquée devant chaque ligne, ou flèches
    (↑ ↓ choisir une ligne, ← → changer le choix, Entrée = activer / désactiver).
Le panneau n'est redessiné que lorsque son contenu change (mise en cache).
"""
import cv2
import numpy as np

from incrustation import charger, incruster
from texte import ecrire, largeur as largeur_texte

LARGEUR = 300
FOND = (46, 28, 20)                 # bleu nuit (BGR)
BLEU_NUIT = (68, 42, 31)
SELECTION = (100, 66, 46)
DORE = (110, 215, 255)
VERT = (120, 220, 130)
GRIS = (165, 165, 165)
BLANC = (255, 255, 255)
BLEU_CLAIR = (240, 215, 185)

AIDE = [
    ("Options", [
        ("U", "univers suivant (clic droit : précédent)"),
        ("1", "détection (mode débogage)"),
        ("2  F", "filtre : activer  /  suivant"),
        ("3  V", "accessoire sur le visage"),
        ("4  P", "accessoire yeux / nez / bouche"),
        ("5  N", "animation déclenchée par le sourire"),
        ("6  O", "animation quand la tête bouge"),
        ("7  W", "pouvoir"),
        ("8  E", "effet sur le visage"),
        ("9  Z", "fond virtuel"),
        ("0", "animations derrière la personne"),
        ("J  G", "mini-jeu  /  boutons virtuels"),
        ("T  C", "selfie au sourire  /  avant-après"),
    ]),
    ("Actions", [
        ("A", "tout activer / désactiver"),
        ("Espace", "déclencher sourire + mouvement"),
        ("K  L", "seuil du sourire  -  /  +"),
        ("<  >", "seuil du mouvement  -  /  +"),
        ("B  X", "capturer le fond vide  /  l'oublier"),
        ("S", "capture d'écran + tous les masques"),
        ("R", "enregistrer la vidéo"),
        ("M", "fenêtre des masques"),
        ("I", "miroir"),
        ("H", "cacher / afficher le menu"),
        ("?  F1", "cette aide"),
        ("Q  Échap", "quitter"),
        ("↑ ↓ ← →", "naviguer dans le menu, Entrée : on/off"),
    ]),
]


class Menu:
    HAUT = 50
    LIGNE = 22

    def __init__(self, traitement, actions):
        """actions : fonctions de l'application pour les boutons (tout, aide, photo, rec)."""
        self.t = traitement
        self.actions = actions
        self.visible = True
        self.selection = 0
        self.zones = []
        self._signature = None
        self._image = None
        e, d = traitement.etat, traitement.detecteur

        def option(touche, libelle, cle, choix=True):
            return {"type": "option", "touche": touche, "libelle": libelle, "cle": cle, "choix": choix}

        def reglage(touche, libelle, valeur, pas):
            return {"type": "reglage", "touche": touche, "libelle": libelle, "valeur": valeur, "pas": pas}

        def intensite(s):
            e.intensite = int(np.clip(e.intensite + 10 * s, 10, 100))
            e.actif["filtre"] = True

        def seuil_sourire(s):           # minNeighbors : plus petit = plus sensible
            d.sensibilite_sourire = int(np.clip(d.sensibilite_sourire + 2 * s, 4, 60))

        def seuil_mouvement(s):         # déplacement minimal (en largeurs de visage)
            d.seuil_mouvement = round(float(np.clip(d.seuil_mouvement + 0.01 * s, 0.05, 0.5)), 2)

        self.regler_sourire = seuil_sourire
        self.regler_mouvement = seuil_mouvement
        self.lignes = [
            option("U", "Univers", "univers"),
            option("1", "Détection", "detection", False),
            option("2", "Filtre", "filtre"),
            reglage("", "Intensité du filtre", lambda: "%d %%" % e.intensite, intensite),
            option("3", "Visage", "visage"),
            option("4", "Yeux/nez/bouche", "parties"),
            option("5", "Sourire →", "sourire"),
            option("6", "Tête bouge →", "mouvement"),
            option("7", "Pouvoir", "pouvoir"),
            option("8", "Effet visage", "effet"),
            option("9", "Fond", "fond"),
            option("0", "Derrière la personne", "derriere", False),
            option("J", "Mini-jeu des étoiles", "jeu", False),
            option("G", "Boutons virtuels", "gestes", False),
            option("T", "Selfie au sourire", "selfie", False),
            option("C", "Avant / après", "comparer", False),
            reglage("K L", "Seuil sourire", lambda: "%d" % d.sensibilite_sourire, seuil_sourire),
            reglage("< >", "Seuil mouvement", lambda: "%.2f" % d.seuil_mouvement, seuil_mouvement),
        ]

    # --- actions sur une ligne ------------------------------------------------------------------
    def actif(self, ligne):
        e = self.t.etat
        if ligne["type"] == "reglage":
            return True
        if ligne["cle"] == "univers":
            return e.choix["univers"] != 0
        return e.actif[ligne["cle"]]

    def changer(self, ligne, pas):
        if ligne["type"] == "reglage":
            ligne["pas"](pas)
        elif ligne["choix"]:
            self.t.changer(ligne["cle"], pas)
        else:
            self.t.basculer(ligne["cle"])

    def basculer(self, ligne):
        if ligne["type"] == "option":
            self.t.basculer(ligne["cle"])

    def clavier(self, fleche):
        """fleche : 'haut', 'bas', 'gauche', 'droite' ou 'entree'."""
        ligne = self.lignes[self.selection]
        if fleche == "haut":
            self.selection = (self.selection - 1) % len(self.lignes)
        elif fleche == "bas":
            self.selection = (self.selection + 1) % len(self.lignes)
        elif fleche == "gauche":
            self.changer(ligne, -1)
        elif fleche == "droite":
            self.changer(ligne, 1)
        elif fleche == "entree":
            self.basculer(ligne)

    def clic(self, x, y, droit=False):
        for x0, y0, x1, y1, gauche, action_droite in reversed(self.zones):
            if x0 <= x < x1 and y0 <= y < y1:
                action = action_droite if droit else gauche
                if action is not None:
                    action()
                return True
        return False

    # --- dessin -----------------------------------------------------------------------------------
    def texte_choix(self, ligne):
        if ligne["type"] == "reglage":
            return ligne["valeur"]()
        if ligne["choix"]:
            return self.t.nom(ligne["cle"])
        return ""

    def panneau(self, hauteur, infos):
        """Image du panneau (hauteur x LARGEUR). Redessinée seulement si quelque chose a changé."""
        lignes = [(l["touche"], l["libelle"], self.texte_choix(l), self.actif(l)) for l in self.lignes]
        signature = (hauteur, tuple(lignes), self.selection, infos.get("rec"), tuple(infos.get("etat", ())))
        if signature != self._signature:
            self._signature = signature
            self._image = self.dessiner(hauteur, lignes, infos)
        return self._image

    def dessiner(self, hauteur, lignes, infos):
        img = np.full((hauteur, LARGEUR, 3), FOND, np.uint8)
        img[:, -2:] = (90, 60, 45)
        zones = []
        ecrire(img, "Projet Traitement d'images", 12, 7, 15, BLANC, True)
        ecrire(img, "Valentin PERROUX · Evan DYNAK", 12, 28, 11, BLEU_CLAIR)
        y = self.HAUT
        for k, (ligne, (touche, libelle, choix, actif)) in enumerate(zip(self.lignes, lignes)):
            if k == self.selection:
                cv2.rectangle(img, (2, y), (LARGEUR - 4, y + self.LIGNE - 1), SELECTION, -1)
            yt = y + 3
            if ligne["type"] == "option":
                cv2.rectangle(img, (8, y + 5), (20, y + 17), BLANC, 1)
                if actif:
                    cv2.rectangle(img, (10, y + 7), (18, y + 15), VERT, -1)
                cv2.rectangle(img, (25, y + 3), (45, y + 19), (110, 75, 55), -1)
                ecrire(img, touche, 35, yt + 1, 11, BLANC, True, ancre="centre")
                couleur = BLANC if actif else GRIS
                x = 50 + ecrire(img, libelle, 50, yt, 13, couleur)
                limite = 262 if ligne["choix"] else LARGEUR - 6
                if choix:
                    separateur = " " if libelle.endswith("→") else " : "
                    x += ecrire(img, separateur, x, yt, 13, couleur)
                    while choix and x + largeur_texte(choix, 13) > limite:
                        choix = choix[:-2] + "…"
                    ecrire(img, choix, x, yt, 13, DORE if actif else (110, 150, 170))
                    ecrire(img, "‹", 268, yt - 2, 16, BLANC, True)
                    ecrire(img, "›", 286, yt - 2, 16, BLANC, True)
                    zones.append((262, y, 281, y + self.LIGNE, self._action(ligne, -1), None))
                    zones.append((281, y, LARGEUR, y + self.LIGNE, self._action(ligne, 1), None))
                    zones.append((24, y, 262, y + self.LIGNE, self._action(ligne, 1), self._action(ligne, -1)))
                else:
                    zones.append((24, y, LARGEUR, y + self.LIGNE, self._bascule(ligne), None))
                zones.append((0, y, 24, y + self.LIGNE, self._bascule(ligne), None))
            else:
                if touche:
                    cv2.rectangle(img, (25, y + 3), (45, y + 19), (110, 75, 55), -1)
                    ecrire(img, touche, 35, yt + 1, 10, BLANC, True, ancre="centre")
                x = 50 + ecrire(img, ligne["libelle"] + " : ", 50, yt, 13, BLEU_CLAIR)
                ecrire(img, choix, x, yt, 13, DORE, True)
                for j, (signe, pas) in enumerate((("−", -1), ("+", 1))):
                    x0 = 242 + 26 * j
                    cv2.rectangle(img, (x0, y + 3), (x0 + 22, y + 19), BLANC, 1, cv2.LINE_AA)
                    ecrire(img, signe, x0 + 11, yt - 1, 14, BLANC, True, ancre="centre")
                    zones.append((x0, y, x0 + 24, y + self.LIGNE, self._action(ligne, pas), None))
            y += self.LIGNE
        # boutons d'action
        y += 6
        boutons = [("Tout (A)", "tout"), ("Aide (?)", "aide"), ("Photo (S)", "photo"),
                   ("● REC" if infos.get("rec") else "REC (R)", "rec")]
        largeur_bouton = (LARGEUR - 12 - 3 * 4) // 4
        for j, (texte_bouton, nom) in enumerate(boutons):
            x0 = 6 + j * (largeur_bouton + 4)
            couleur = (40, 40, 200) if (nom == "rec" and infos.get("rec")) else (120, 80, 55)
            cv2.rectangle(img, (x0, y), (x0 + largeur_bouton, y + 24), couleur, -1)
            cv2.rectangle(img, (x0, y), (x0 + largeur_bouton, y + 24), (200, 170, 140), 1)
            ecrire(img, texte_bouton, x0 + largeur_bouton // 2, y + 5, 11, BLANC, True, ancre="centre")
            zones.append((x0, y, x0 + largeur_bouton, y + 24, self.actions.get(nom), None))
        y += 32
        # état de la détection
        for texte_etat in infos.get("etat", ()):
            if y + 15 > hauteur:
                break
            ecrire(img, texte_etat, 10, y, 11, BLEU_CLAIR)
            y += 16
        if hauteur - y > 40:
            ecrire(img, "Souris : case on/off · nom suivant · clic droit précédent", 10, hauteur - 38, 10, GRIS)
            ecrire(img, "Clavier : ↑ ↓ ligne · ← → choix · Entrée on/off", 10, hauteur - 22, 10, GRIS)
        self.zones = zones
        return img

    def _action(self, ligne, pas):
        def f():
            self.selection = self.lignes.index(ligne)
            self.changer(ligne, pas)
        return f

    def _bascule(self, ligne):
        def f():
            self.selection = self.lignes.index(ligne)
            self.basculer(ligne)
        return f


# --- éléments affichés sur la vidéo ---------------------------------------------------------------
def bulle_message(image, texte, y=None):
    """Message dans un cadre, centré en bas de l'image (le haut est occupé par les chapeaux)."""
    if not texte:
        return
    h, w = image.shape[:2]
    y = h - 100 if y is None else y
    lt = largeur_texte(texte, 18, True)
    x0, x1 = w // 2 - lt // 2 - 14, w // 2 + lt // 2 + 14
    zone = image[y:y + 34, max(x0, 0):min(x1, w)]
    cv2.addWeighted(zone, 0.3, np.full_like(zone, BLEU_NUIT), 0.7, 0, zone)
    cv2.rectangle(image, (x0, y), (x1, y + 34), DORE, 1, cv2.LINE_AA)
    ecrire(image, texte, w // 2, y + 6, 18, BLANC, True, ancre="centre")


def dessiner_aide(image):
    """Liste des commandes, par-dessus la vidéo."""
    h, w = image.shape[:2]
    x0, y0, x1, y1 = 30, 20, w - 30, h - 20
    zone = image[y0:y1, x0:x1]
    cv2.addWeighted(zone, 0.15, np.full_like(zone, FOND), 0.85, 0, zone)
    cv2.rectangle(image, (x0, y0), (x1, y1), DORE, 1, cv2.LINE_AA)
    ecrire(image, "Aide - toutes les commandes", w // 2, y0 + 12, 22, BLANC, True, ancre="centre")
    colonne = (x1 - x0) // 2
    pas = min(30, (y1 - y0 - 110) // 13)
    for c, (titre, liste) in enumerate(AIDE):
        x = x0 + 24 + c * colonne
        ecrire(image, titre, x, y0 + 52, 16, DORE, True)
        for k, (touches, description) in enumerate(liste):
            yy = y0 + 82 + k * pas
            ecrire(image, touches, x, yy, 13, BLANC, True)
            ecrire(image, description, x + 82, yy, 13, BLEU_CLAIR)
    ecrire(image, "Appuyer sur ? ou F1 (ou cliquer) pour fermer", w // 2, y1 - 26, 12, GRIS, ancre="centre")


def resume():
    """Ce que contient le programme (compté à partir des catalogues)."""
    from animations import Animations
    from effets import EFFETS, FONDS
    from filtres import FILTRES
    from incrustation import ACCESSOIRES_PARTIES, ACCESSOIRES_VISAGE
    from pouvoirs import POUVOIRS
    from univers import UNIVERS
    return "%d univers · %d filtres · %d accessoires · %d animations · %d pouvoirs · %d effets · %d fonds · mini-jeu" % (
        len(UNIVERS) - 1, len(FILTRES), len(ACCESSOIRES_VISAGE) + len(ACCESSOIRES_PARTIES),
        len(Animations().noms), len(POUVOIRS), len(EFFETS), len(FONDS))


def ecran_accueil(largeur=960, hauteur=540, auteurs=""):
    """Écran de départ : choix de la source vidéo, décoré avec nos accessoires."""
    degrade = np.linspace(0, 1, hauteur)[:, None, None]
    img = ((1 - degrade) * np.array(BLEU_NUIT) + degrade * np.array((25, 14, 10))).astype(np.uint8)
    img = np.ascontiguousarray(np.repeat(img, largeur, axis=1))
    rng = np.random.default_rng(3)
    for _ in range(int(140 * largeur / 960)):                # ciel étoilé
        x, y = int(rng.uniform(0, largeur)), int(rng.uniform(0, hauteur))
        cv2.circle(img, (x, y), int(rng.integers(1, 3)), (230, 230, 255), -1, cv2.LINE_AA)
    cx = largeur // 2
    loin, pres = int(0.39 * largeur), int(0.19 * largeur)
    decor = [("chapeau_pirate.png", (cx - loin, 95), 150, -12), ("casque_astronaute.png", (cx + loin, 105), 150, 10),
             ("soucoupe.png", (cx - loin, 440), 150, -8), ("chapeau_sorcier.png", (cx + loin, 430), 120, 12),
             ("couronne.png", (cx - pres, 470), 80, -10), ("chapeau_fete.png", (cx + pres, 475), 55, 15)]
    for fichier, centre, taille, angle in decor:
        incruster(img, charger(fichier), centre, taille, angle)
    ecrire(img, "Projet Traitement d'images", cx, 70, 40, BLANC, True, 2, "centre")
    ecrire(img, auteurs, cx, 126, 20, BLEU_CLAIR, False, 0, "centre")
    ecrire(img, "M1 Informatique en alternance · Université Lyon 2", cx, 154, 15, GRIS, False, 0, "centre")
    boutons = {
        "webcam": (cx - 290, 215, cx - 10, 345, "Webcam", "en temps réel  (touche 1)"),
        "video": (cx + 10, 215, cx + 290, 345, "Vidéo enregistrée", "fichier vidéo  (touche 2)"),
    }
    for x0, y0, x1, y1, titre, sous_titre in boutons.values():
        cv2.rectangle(img, (x0, y0), (x1, y1), (125, 85, 60), -1)
        cv2.rectangle(img, (x0, y0), (x1, y1), DORE, 2, cv2.LINE_AA)
        ecrire(img, titre, (x0 + x1) // 2, y0 + 40, 24, BLANC, True, 0, "centre")
        ecrire(img, sous_titre, (x0 + x1) // 2, y0 + 82, 14, BLEU_CLAIR, False, 0, "centre")
    ecrire(img, resume(), cx, 380, 13, DORE, False, 0, "centre")
    ecrire(img, "Q : quitter", cx, 412, 13, GRIS, False, 0, "centre")
    return img, {k: v[:4] for k, v in boutons.items()}
