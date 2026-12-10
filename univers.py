# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Univers : des combinaisons toutes prêtes (accessoires, fond, animations, pouvoir,
effet et filtre) qui s'activent en un seul clic. Chaque réglage reste modifiable
ensuite dans le menu. Les univers sont tous originaux (dessins faits par nous).
"""

UNIVERS = {
    "Aucun": {},
    "Extraterrestre": {"visage": "Antennes d'alien", "parties": "Visière cyber", "effet": "Peau d'alien",
                       "fond": "Espace", "sourire": "Étoiles", "mouvement": "Soucoupes volantes"},
    "Astronaute": {"visage": "Casque d'astronaute", "fond": "Espace", "sourire": "Étoiles",
                   "mouvement": "Météorites"},
    "Pirate": {"visage": "Chapeau de pirate", "parties": "Cache-œil", "fond": "Île au trésor",
               "sourire": "Pièces d'or", "mouvement": "Oiseaux", "filtre": ("Vintage", 50)},
    "Sorcier": {"visage": "Chapeau de sorcier", "fond": "Nuit étoilée", "pouvoir": "Aura magique",
                "sourire": "Étoiles", "mouvement": "Étoiles filantes"},
    "Vampire": {"parties": "Crocs de vampire", "effet": "Teint de vampire", "pouvoir": "Yeux brillants",
                "fond": "Nuit étoilée", "sourire": "Chauves-souris", "mouvement": "Pluie"},
    "Super-héros": {"parties": "Masque de héros", "pouvoir": "Yeux laser", "mouvement": "Étoiles filantes",
                    "filtre": ("Bande dessinée", 100)},
    "Cirque": {"visage": "Chapeau", "parties": "Moustache", "pouvoir": "Souffle de feu",
               "mouvement": "Confettis", "filtre": ("Vintage", 40)},
    "Fête": {"visage": "Chapeau de fête", "parties": "Lunettes de soleil", "sourire": "Confettis",
             "mouvement": "Ballons", "fond": "Flou (portrait)", "filtre": ("Contraste", 100)},
    "Grimaces": {"effet": "Gros yeux", "parties": "Nez rouge", "sourire": "Cœurs", "pouvoir": "Onomatopées",
                 "filtre": ("Dessin animé", 100)},
    "Arcade rétro": {"visage": "Couronne", "sourire": "Pièces d'or", "mouvement": "Soucoupes volantes",
                     "filtre": ("Rétro 8 bits", 100)},
}
CLES_UNIVERS = ["filtre", "visage", "parties", "sourire", "mouvement", "pouvoir", "effet", "fond"]


def appliquer_univers(etat, catalogues, nom):
    """Active les réglages de l'univers nom et désactive tous les autres."""
    reglages = UNIVERS[nom]
    etat.intensite = 100
    for cle in CLES_UNIVERS:
        valeur = reglages.get(cle)
        if isinstance(valeur, tuple):                # filtre : (nom, intensité en %)
            valeur, etat.intensite = valeur
        etat.actif[cle] = valeur is not None
        if valeur is not None:
            etat.choix[cle] = catalogues[cle].index(valeur)
    etat.actif["derriere"] = True
    etat.choix["univers"] = list(UNIVERS).index(nom)
