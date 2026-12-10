# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Chaîne de traitement appliquée à chaque image de la vidéo. Elle ne dépend pas de la
fenêtre : elle est utilisée par main.py (webcam ou vidéo) et par demo_automatique.py.

Ordre des traitements pour une image (tout peut être actif en même temps) :
   1. détection du visage, des yeux, du sourire et du mouvement de la tête ;
   2. masque de la personne (silhouette, GrabCut ou différence avec le fond) ;
   3. fond virtuel (remplacé ou flouté) ;
   4. animations, placées derrière la personne grâce à son masque ;
   5. effet sur le visage (déformation, pixelisation, couleur, échange) ;
   6. accessoires (visage, puis yeux / nez / bouche) sur tous les visages ;
   7. pouvoir (effets lumineux) ;
   8. filtre sur l'image entière, avec son intensité ;
   9. mini-jeu et boutons virtuels ;
  10. dessin des détections (mode « débogage »).
"""
import cv2
import numpy as np

from animations import Animations
from detection import Detecteur
from effets import EFFETS, FONDS, Fonds, appliquer_effet
from filtres import NOMS_FILTRES, appliquer as appliquer_filtre
from gestes import BoutonsVirtuels
from incrustation import Accessoires, melanger
from jeu import MiniJeu
from personne import Detourage
from pouvoirs import DECLENCHEURS, POUVOIRS, Pouvoirs
from texte import ecrire
from univers import UNIVERS, appliquer_univers

OPTIONS = ["detection", "filtre", "visage", "parties", "sourire", "mouvement", "pouvoir", "effet", "fond",
           "derriere", "jeu", "gestes", "selfie", "comparer"]
AVEC_CHOIX = ["univers", "filtre", "visage", "parties", "sourire", "mouvement", "pouvoir", "effet", "fond"]
TOUT = ["filtre", "visage", "parties", "sourire", "mouvement", "pouvoir", "effet", "fond", "derriere"]


class Etat:
    """Ce qui est activé dans le menu, et le choix fait pour chaque option."""

    def __init__(self):
        self.actif = dict.fromkeys(OPTIONS, False)
        self.actif["detection"] = True
        self.actif["derriere"] = True                # animations derrière la personne
        self.choix = dict.fromkeys(AVEC_CHOIX, 0)
        self.intensite = 100                         # intensité du filtre en %
        self.declencher = 0                          # déclenchement manuel (nombre d'images)


class Traitement:
    def __init__(self, dossier="."):
        self.detecteur = Detecteur()
        self.accessoires = Accessoires()
        self.animations = Animations()
        self.pouvoirs = Pouvoirs()
        self.fonds = Fonds()
        self.detourage = Detourage()
        self.jeu = MiniJeu(dossier)
        self.gestes = BoutonsVirtuels()
        self.catalogues = {
            "univers": list(UNIVERS), "filtre": NOMS_FILTRES, "visage": self.accessoires.visage,
            "parties": self.accessoires.parties, "sourire": self.animations.noms, "mouvement": self.animations.noms,
            "pouvoir": POUVOIRS, "effet": EFFETS, "fond": FONDS,
        }
        self.etat = Etat()
        self.etat.choix["mouvement"] = self.animations.noms.index("Oiseaux")
        self.fond_capture = None                     # image du fond sans personne (touche B)
        self.masques = {}
        self.message = ""                            # information à afficher (ex. : il faut 2 visages)
        self.actions = []                            # actions demandées par les boutons virtuels
        self.image_propre = None                     # image finale sans les dessins de détection
        self.sourire = self.bouge = False            # détectés (ou déclenchés avec Espace)
        self._derniere = None

    # --- menu ----------------------------------------------------------------------------
    def nom(self, cle):
        return self.catalogues[cle][self.etat.choix[cle]]

    def basculer(self, cle):
        e = self.etat
        if cle == "univers":
            self.appliquer_univers(0 if e.choix["univers"] else 1)
        else:
            e.actif[cle] = not e.actif[cle]

    def changer(self, cle, pas):
        """Choix suivant (pas = 1) ou précédent (pas = -1) ; choisir active l'option."""
        e = self.etat
        n = len(self.catalogues[cle])
        if cle == "univers":
            self.appliquer_univers((e.choix["univers"] + pas) % n)
        else:
            e.choix[cle] = (e.choix[cle] + pas) % n
            e.actif[cle] = True

    def appliquer_univers(self, k):
        appliquer_univers(self.etat, self.catalogues, list(UNIVERS)[k])
        self.pouvoirs.intensite = 0.0

    def tout(self, actif):
        for cle in TOUT:
            self.etat.actif[cle] = actif

    def capturer_fond(self, image):
        self.fond_capture = image.copy()

    # --- traitement d'une image ----------------------------------------------------------
    def traiter(self, image, t):
        e, a = self.etat, self.etat.actif
        h, w = image.shape[:2]
        sortie = image.copy()
        self.message = ""

        # 1. Détection
        visages = self.detecteur.analyser(image)
        v = self.detecteur.visage_principal()
        manuel = e.declencher > 0
        e.declencher = max(0, e.declencher - 1)
        sourire = (v is not None and v.sourire) or manuel
        bouge = (v is not None and v.bouge) or manuel
        self.sourire, self.bouge = sourire, bouge

        # 2. Masque de la personne (GrabCut seulement si un fond virtuel est utilisé)
        personne = self.detourage.masque(image, v, self.fond_capture, precis=a["fond"])

        # 3. Fond virtuel
        if a["fond"]:
            sortie = self.fonds.appliquer(sortie, self.nom("fond"), cv2.GaussianBlur(personne, (0, 0), 2), v)

        # 4. Animations interactives en arrière-plan
        declenchees = []
        if a["sourire"] and sourire:
            declenchees.append(e.choix["sourire"])
        if a["mouvement"] and bouge:
            declenchees.append(e.choix["mouvement"])
        calque = self.animations.mettre_a_jour(h, w, declenchees, t)
        alpha = calque.alpha
        if a["derriere"]:                            # les objets passent derrière la personne
            alpha = cv2.multiply(alpha, cv2.bitwise_not(personne), scale=1 / 255)
        if alpha.any():
            sortie = melanger(calque.bgr, sortie, alpha)

        # 5. Effet sur le visage
        masque_effet = np.zeros((h, w), np.uint8)
        if a["effet"]:
            self.message = appliquer_effet(sortie, self.nom("effet"), visages, masque_effet)

        # 6. Incrustations (tous les visages confirmés)
        masque_visage = np.zeros((h, w), np.uint8)
        masque_parties = np.zeros((h, w), np.uint8)
        for visage in visages:
            if a["visage"]:
                self.accessoires.dessiner(sortie, visage, self.nom("visage"), masque_visage)
            if a["parties"]:
                self.accessoires.dessiner(sortie, visage, self.nom("parties"), masque_parties)

        # 7. Pouvoir
        masque_pouvoir = np.zeros((h, w), np.uint8)
        if a["pouvoir"] or self.pouvoirs.actifs():
            nom = self.nom("pouvoir") if a["pouvoir"] else ""
            declencheur = DECLENCHEURS.get(nom)
            actif = declencheur == "toujours" or (declencheur == "sourire" and sourire) or \
                (declencheur == "mouvement" and bouge)
            sortie = self.pouvoirs.appliquer(sortie, nom, v, actif, t, masque_pouvoir)

        # 8. Filtre sur l'image entière
        if a["filtre"]:
            sortie = appliquer_filtre(sortie, e.choix["filtre"], e.intensite)

        # 9. Mini-jeu (démarré quand on l'active, désactivé à la fin de la partie)
        if a["jeu"] and self.jeu.etat == "arret":
            self.jeu.demarrer(t)
        elif not a["jeu"] and self.jeu.etat in ("preparation", "partie"):
            self.jeu.arreter()
        if self.jeu.etat != "arret":
            sortie = self.jeu.mettre_a_jour(sortie, v, sourire, t)
            if self.jeu.etat == "arret":
                a["jeu"] = False
        self.actions = []
        if a["gestes"]:
            self.actions = self.gestes.mettre_a_jour(image, v)
            self.gestes.dessiner(sortie)
        else:
            self.gestes.precedente = None

        # 10. Détections (on garde aussi l'image sans ces dessins pour les photos)
        self.image_propre = sortie
        if a["detection"]:
            self.image_propre = sortie.copy()
            self.dessiner_detections(sortie, visages)

        self._derniere = (image, visages)
        self.masques = {
            "Image originale": image,
            "Détections": None,                      # calculée seulement si on l'affiche
            "Masque personne (%s)" % self.detourage.methode: personne,
            "Masque accessoire visage": masque_visage,
            "Masque yeux / nez / bouche": masque_parties,
            "Masque animations": alpha,
            "Masque effet visage": masque_effet,
            "Masque pouvoir": masque_pouvoir,
            "Image finale": sortie,
        }
        return sortie

    # --- affichage des détections ----------------------------------------------------------
    @staticmethod
    def dessiner_detections(image, visages):
        """Rectangle du visage, yeux (bleu : détectés, gris : position estimée), zone du
        sourire, nez et bouche estimés, axe du visage (inclinaison), flèche du mouvement
        et jauge du sourire (nombre de détections sur les 7 dernières images)."""
        for k, v in enumerate(visages):
            x, y, w, h = v.rect.astype(int)
            couleur = (255, 0, 255) if k == 0 else (200, 120, 255)
            cv2.rectangle(image, (x, y), (x + w, y + h), couleur, 2, cv2.LINE_AA)
            ecrire(image, "Visage %d" % (k + 1), x + 3, y + 3, 13, couleur, True, 2)
            haut, bas = v.point(-1.6).astype(int), v.point(2.3).astype(int)
            cv2.line(image, tuple(haut), tuple(bas), (0, 255, 255), 1, cv2.LINE_AA)
            xg, yg, xd, yd = v.yeux.astype(int)
            couleur_yeux = (255, 128, 0) if v.yeux_detectes else (160, 160, 160)
            for cx, cy in ((xg, yg), (xd, yd)):
                cv2.circle(image, (cx, cy), max(3, w // 14), couleur_yeux, 2, cv2.LINE_AA)
            for p in (v.point(0.6), v.point(1.0)):          # nez et bouche
                cv2.drawMarker(image, tuple(p.astype(int)), (0, 255, 255), cv2.MARKER_CROSS, max(6, w // 10), 2)
            if v.rect_sourire is not None:
                sx, sy, sw, sh = v.rect_sourire.astype(int)
                cv2.rectangle(image, (sx, sy), (sx + sw, sy + sh), (0, 220, 0) if v.sourire else (0, 160, 255), 2)
            if len(v.historique_centre) >= 2:
                c0 = v.historique_centre[0]
                c1 = v.historique_centre[-1]
                fin = c1 + 3 * (c1 - c0)
                cv2.arrowedLine(image, tuple(c1.astype(int)), tuple(fin.astype(int)),
                                (0, 200, 255) if v.bouge else (200, 200, 200), 2, cv2.LINE_AA, tipLength=0.3)
            # jauge du sourire sous le visage : 4 cases remplies sur 7 = sourire validé
            n = sum(v.historique_sourire)
            for i in range(7):
                x0 = x + i * (w // 7)
                remplie = i < n
                cv2.rectangle(image, (x0 + 1, y + h + 6), (x0 + w // 7 - 1, y + h + 14),
                              (0, 220, 0) if remplie else (90, 90, 90), -1)
            cv2.line(image, (x + 4 * (w // 7), y + h + 3), (x + 4 * (w // 7), y + h + 17), (255, 255, 255), 1)
            etiquettes = (["Sourire"] if v.sourire else []) + (["Mouvement"] if v.bouge else [])
            if etiquettes:
                ecrire(image, " + ".join(etiquettes), x, y + h + 20, 15, (0, 230, 0), True, 2)

    def image_detections(self, image, visages):
        """Image en niveaux de gris avec les zones de recherche : visage, yeux, sourire."""
        gris = cv2.cvtColor(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        for v in visages:
            x, y, w, h = v.rect.astype(int)
            cv2.rectangle(gris, (x, y), (x + w, y + h), (255, 0, 255), 2)
            cv2.rectangle(gris, (x, y + int(0.18 * h)), (x + w, y + int(0.58 * h)), (255, 128, 0), 1)
            cv2.rectangle(gris, (x + int(0.15 * w), y + int(0.58 * h)), (x + int(0.85 * w), y + h), (0, 200, 255), 1)
            for r in v.rects_yeux:
                ex, ey, ew, eh = np.array(r).astype(int)
                cv2.rectangle(gris, (ex, ey), (ex + ew, ey + eh), (255, 0, 0), 2)
            if v.rect_sourire is not None:
                sx, sy, sw, sh = v.rect_sourire.astype(int)
                cv2.rectangle(gris, (sx, sy), (sx + sw, sy + sh), (0, 220, 0), 2)
        return gris

    def tous_les_masques(self):
        """Dictionnaire titre -> image, avec l'image des détections calculée."""
        masques = dict(self.masques)
        if self._derniere is not None:
            masques["Détections"] = self.image_detections(*self._derniere)
        return {k: m for k, m in masques.items() if m is not None}

    def mosaique(self, largeur=1200):
        """Tous les masques dans une seule image (fenêtre « Masques » et captures)."""
        masques = self.tous_les_masques()
        if not masques:
            return None
        cases = []
        cote = largeur // 3
        for titre, m in masques.items():
            if m.ndim == 2:
                m = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
            hauteur = int(m.shape[0] * cote / m.shape[1])
            titre_img = np.full((28, cote, 3), (60, 38, 28), np.uint8)
            ecrire(titre_img, titre, 8, 5, 15, (255, 255, 255), True)
            case = np.vstack([titre_img, cv2.resize(m, (cote, hauteur), interpolation=cv2.INTER_AREA)])
            cv2.rectangle(case, (0, 0), (cote - 1, case.shape[0] - 1), (110, 110, 110), 1)
            cases.append(case)
        while len(cases) % 3:
            cases.append(np.zeros_like(cases[0]))
        return np.vstack([np.hstack(cases[k:k + 3]) for k in range(0, len(cases), 3)])
