# MASTER Projet Traitement d'images

Valentin PERROUX et Evan DYNAK · M1 Informatique en alternance · Université Lyon 2

Application de traitement vidéo en temps réel (Python + OpenCV) : détection du visage
(classifieurs de Haar), filtres, incrustation d'accessoires, animations déclenchées par le
sourire ou le mouvement de la tête, et un menu pour tout combiner. Deux sources au choix :
la **webcam en temps réel** ou une **vidéo enregistrée**.

## Installation et lancement

```bash
pip install -r requirements.txt      # opencv-python, numpy, pillow
python main.py                       # écran d'accueil : Webcam ou Vidéo enregistrée
python main.py --webcam              # directement la webcam (numéro 0)
python main.py --video medias/video1.mp4
```

Les images des accessoires sont fournies dans `images/` ; `python generer_images.py` les
redessine toutes (aucune image téléchargée, aucun `.gif`).

## Ce que fait le programme

| Partie du sujet | Réalisation |
|---|---|
| Q1 – Flux + détection | Visage, yeux et sourire (Haar), nez et bouche placés à partir des yeux, inclinaison de la tête, mouvement de la tête, lissage, suivi de 3 visages |
| Q2a – Filtre | 15 filtres avec intensité réglable : sépia, contraste, noir et blanc, négatif, crayon, dessin animé, vintage, thermique, hologramme, bande dessinée, aquarelle, vision nocturne, glitch VHS, rétro 8 bits, photomaton (TD2) |
| Q2b – Incrustations | 8 accessoires sur le visage et 8 sur les yeux / le nez / la bouche, qui suivent la position, la taille et l'inclinaison de la tête |
| Q2c – Animations | 13 animations (neige, confettis, pièces d'or, oiseaux, soucoupes, météorites…) déclenchées par le sourire ou le mouvement, qui passent derrière la personne |
| Q3 – Menu | Panneau à gauche de la vidéo : tout peut être actif en même temps (souris, clavier, flèches) |

**Bonus** : 10 univers en un clic (extraterrestre, astronaute, pirate, sorcier, vampire,
super-héros, cirque, fête, grimaces, arcade rétro), fonds virtuels avec détourage GrabCut et
parallaxe, pouvoirs (yeux laser, souffle de feu, aura magique, onomatopées, yeux brillants),
effets sur le visage (grosse tête, gros yeux, pixelisation, peau d'alien, échange de
visages…), mini-jeu « Attrape les étoiles » joué avec la tête, boutons virtuels activés en
agitant la main, selfie automatique au sourire, comparaison avant / après, captures de tous
les masques, enregistrement vidéo et tatouage invisible des captures (TD3).

## Commandes

| Touche | Action | Touche | Action |
|---|---|---|---|
| `U` | univers suivant | `A` | tout activer / désactiver |
| `1` | détection (mode débogage) | `Espace` | déclencher sourire + mouvement |
| `2` / `F` | filtre : activer / suivant | `K` / `L` | seuil du sourire − / + |
| `3` / `V` | accessoire du visage | `<` / `>` | seuil du mouvement − / + |
| `4` / `P` | accessoire yeux / nez / bouche | `B` / `X` | capturer le fond vide / l'oublier |
| `5` / `N` | animation au sourire | `S` | capture d'écran + tous les masques |
| `6` / `O` | animation quand la tête bouge | `R` | enregistrer la vidéo |
| `7` / `W` | pouvoir | `M` | fenêtre des masques |
| `8` / `E` | effet sur le visage | `I` | miroir |
| `9` / `Z` | fond virtuel | `H` | cacher le menu |
| `0` | animations derrière la personne | `?` / `F1` | aide |
| `J` `G` `T` `C` | mini-jeu, boutons virtuels, selfie, avant / après | `Q` / `Échap` | quitter |

Sur un clavier AZERTY, les touches `1` à `0` fonctionnent avec ou sans Maj. Au clavier,
les flèches `↑ ↓` choisissent une ligne du menu, `← →` changent le choix et `Entrée`
active ou désactive. À la souris : case = activer, nom = choix suivant, clic droit = choix
précédent.

## Fichiers

| Fichier | Rôle |
|---|---|
| `main.py` | écran d'accueil, fenêtre, souris, clavier, captures, enregistrement |
| `traitement.py` | chaîne de traitement d'une image (ordre des étapes, masques) |
| `detection.py` | détection et suivi du visage, des yeux, du sourire, du mouvement |
| `filtres.py` | filtres sur l'image entière |
| `incrustation.py` | incrustation des PNG transparents (alpha blending), accessoires |
| `animations.py` | objets qui tombent ou qui traversent la scène |
| `personne.py` | masque de la personne (silhouette, GrabCut, différence avec le fond) |
| `effets.py` | effets sur le visage et fonds virtuels |
| `pouvoirs.py` | effets lumineux (laser, feu, aura) et onomatopées |
| `univers.py` | combinaisons prêtes à l'emploi |
| `jeu.py`, `gestes.py`, `photo.py` | mini-jeu, boutons virtuels, selfie |
| `tatouage.py` | signature invisible des captures (`python tatouage.py capture.png`) |
| `menu.py`, `texte.py` | interface et texte avec accents |
| `generer_images.py` | dessin de toutes les images de `images/` |
| `demo_automatique.py` | génère la vidéo de démonstration à partir de `medias/video1.mp4` |
