# Projet Traitement d'Images (M1 Informatique - Lyon 2)

Binôme : **Valentin PERROUX** et **Evan DYNAK**

Application de traitement vidéo en temps réel avec OpenCV (détection de visage par cascades de Haar, filtres, incrustations PNG transparentes, animations interactives et menu). Utilisable sur **Windows, Linux et macOS**.

## Installation et lancement

```bash
pip install -r requirements.txt
python main.py                        # choix entre webcam et video de test
python main.py --webcam               # lancer directement la webcam
python main.py --video medias/video1.mp4
```

Dépendances : uniquement `opencv-python` et `numpy` (aucun `.gif`, aucune bibliothèque graphique externe).

## Les 9 fonctionnalités

1. **Détection (Debug)** `[1]` / `[D]` : détection du visage, des yeux, du sourire et du mouvement de la tête (cascades de Haar) avec affichage des rectangles.
2. **Filtres sur l'image entière** `[2]` / `[F]` : Sépia, Contraste, Noir & Blanc, Négatif, Cartoon.
3. **Incrustation sur le visage** `[3]` / `[V]` : Chapeau, Pirate, Chat, Couronne (suit la position, la taille et l'inclinaison de la tête).
4. **Incrustation yeux / nez / bouche** `[4]` / `[P]` : Lunettes, Moustache, Nez rouge, Masque héros.
5. **Animation au sourire (chute)** `[5]` / `[N]` : Neige, Étoiles, Cœurs tombent en arrière-plan quand l'utilisateur sourit.
6. **Animation au mouvement de tête (traversée)** `[6]` / `[O]` : Oiseaux (2 images PNG alternées), Voitures, Soucoupes traversent de droite à gauche quand la tête bouge.
7. **Flou arrière-plan (Mode portrait)** `[7]` / `[B]` : floute le fond en gardant la personne nette grâce à un masque simple tête + épaules (qui sert aussi à faire passer les animations derrière la personne).
8. **Effets sur le visage** `[8]` / `[E]` : Pixelisation, Gros yeux.
9. **Miroir & Capture photo** `[9]` / `[I]` et `[S]` : effet miroir et sauvegarde d'une capture PNG dans `captures/`.

## Commandes clavier et souris

- **Souris dans le menu (à gauche)** : clic gauche sur une ligne = activer / désactiver ; clic sur le nom d'un choix (ou clic droit) = passer au choix suivant.
- **Clavier** :
  - `1` à `9` : activer / désactiver les 9 options (fonctionne en QWERTY et AZERTY)
  - `F`, `V`, `P`, `N`, `O`, `E` : changer le choix (Filtre, Visage, Parties, Sourire, Mouvement, Effet)
  - `S` : prendre une capture photo (`captures/`)
  - `A` : tout activer en même temps
  - `R` : tout désactiver (reset)
  - `Espace` : déclencher manuellement les animations (pratique pour tester)
  - `Q` ou `Échap` : quitter

## Structure du projet

- `main.py` : écran d'accueil, boucle vidéo, clavier/souris et assemblage des traitements
- `menu.py` : menu interactif OpenCV
- `detection.py` : détection visage, yeux, sourire, inclinaison et mouvement
- `filtres.py` : filtres sur l'image entière
- `incrustation.py` : chargement et incrustation des PNG avec canal alpha et rotation
- `animations.py` : objets animés en arrière-plan
- `effets.py` : masque de la personne, flou portrait, pixelisation et gros yeux
