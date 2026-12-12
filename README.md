# Projet Traitement d'Images

Binôme : **Valentin PERROUX** et **Evan DYNAK** – M1 Informatique en alternance, Université Lyon 2

Application de traitement vidéo en temps réel avec OpenCV (détection de visage par cascades de Haar, filtres, incrustations PNG transparentes, animations interactives et menu). Utilisable sur **Windows, Linux et macOS**.

## Installation et lancement

```bash
pip install -r requirements.txt
python main.py                        # choix entre webcam et video de test
python main.py --webcam               # lancer directement la webcam
python main.py --video medias/video1.mp4
```

Dépendances : uniquement `opencv-python` et `numpy` (aucun `.gif`, aucune bibliothèque graphique externe).

## Fonctionnalités

1. **Univers en un clic** `[U]` : combinaisons prêtes (Pirate, Astronaute, Super-héros, Fête, Photomaton) qui règlent d'un coup accessoires, fond, animations, effet et filtre.
2. **Détection (Debug)** `[1]` / `[D]` : détection du visage, des yeux, du sourire et du mouvement de la tête (cascades de Haar) avec affichage des rectangles.
3. **Filtres sur l'image entière** `[2]` / `[F]` : Sépia, Contraste, Noir & Blanc, Négatif, Cartoon, Crayon (TD4), Vintage, Photomaton (TD2), avec une intensité réglable `[K]` / `[L]`.
4. **Incrustation sur le visage** `[3]` / `[V]` : Chapeau, Pirate, Chat, Couronne, Casque, Fête (suit la position, la taille et l'inclinaison de la tête).
5. **Incrustation yeux / nez / bouche** `[4]` / `[P]` : Lunettes, Moustache, Nez rouge, Masque héros, Cache-œil.
6. **Animation au sourire (chute)** `[5]` / `[N]` : Neige, Étoiles, Cœurs, Pièces tombent en arrière-plan quand l'utilisateur sourit.
7. **Animation au mouvement de tête (traversée)** `[6]` / `[O]` : Oiseaux (2 images PNG alternées), Voitures, Soucoupes, Ballons traversent de droite à gauche quand la tête bouge.
8. **Fond** `[7]` / `[B]` : fond flou (mode portrait) ou remplacé par une image (espace, île, nuit étoilée). La personne est détourée avec GrabCut, initialisé par un masque simple tête + épaules (qui sert aussi à faire passer les animations derrière la personne).
9. **Effets sur le visage** `[8]` / `[E]` : Pixelisation, Gros yeux.
10. **Miroir, photo et vidéo** `[9]` / `[I]`, `[S]` et `[C]` : effet miroir, capture PNG dans `captures/` et enregistrement de la fenêtre en vidéo dans `enregistrements/`.

## Commandes clavier et souris

- **Souris dans le menu (à gauche)** : clic gauche sur une ligne = activer / désactiver ; clic sur le nom d'un choix (ou clic droit) = passer au choix suivant ; boutons `-` / `+` pour l'intensité du filtre.
- **Clavier** :
  - `1` à `9` : activer / désactiver les 9 options (fonctionne en QWERTY et AZERTY)
  - `U` : univers suivant
  - `F`, `V`, `P`, `N`, `O`, `B`, `E` : changer le choix (Filtre, Visage, Parties, Sourire, Mouvement, Fond, Effet)
  - `K` / `L` : baisser / augmenter l'intensité du filtre
  - `S` : prendre une capture photo (`captures/`)
  - `C` : démarrer / arrêter l'enregistrement vidéo (`enregistrements/`)
  - `A` : tout activer en même temps
  - `R` : tout désactiver (reset)
  - `Espace` : déclencher manuellement les animations (pratique pour tester)
  - `Q` ou `Échap` : quitter

## Structure du projet

- `main.py` : écran d'accueil, boucle vidéo, clavier/souris et assemblage des traitements
- `menu.py` : menu interactif OpenCV et univers
- `detection.py` : détection visage, yeux, sourire, inclinaison et mouvement
- `filtres.py` : filtres sur l'image entière
- `incrustation.py` : chargement et incrustation des PNG avec canal alpha et rotation
- `animations.py` : objets animés en arrière-plan
- `effets.py` : masque de la personne (simple ou GrabCut), fonds (flou, espace, île, nuit), pixelisation et gros yeux
