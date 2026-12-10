# Todo – Projet Traitement d'images

## 1. Flux vidéo & Détection
- [ ] Télécharger les cascades de Haar nécessaires (visage, yeux, bouche, nez, sourire) depuis OpenCV
- [ ] Ajouter la détection de visage et éléments (yeux, nez, bouche)
- [ ] Dessiner des carrés pour ces détections autour (mode debug activable/désactivable)
- [ ] Faire en sorte de détecter également les expressions de visage (sourire) et les mouvements de tête (variation de position du visage)
- [ ] Lisser les coordonnées détectées (moyenne glissante) pour éviter le tremblement des masques

## 2. Filtres sur l'image entière
- [ ] Implémenter plusieurs filtres sélectionnables dans `_apply_filter` :
  - [ ] Sépia
  - [ ] Modification de contraste / luminosité
  - [ ] Niveaux de gris / Noir & blanc
  - [ ] Effet Cartoon / Détection de contours
  - [ ] Négatif / Inversé
  - [ ] Flou / Vignette

## 3. Incrustation d'images
- [ ] Créer une fonction d'incrustation gérant la transparence (canal Alpha des PNG) et le redimensionnement dynamique (sans `.gif`)
- [ ] Prévoir plusieurs images à incruster **sur le visage** (ex. : masque, barbe, chapeau)
- [ ] Prévoir plusieurs images à incruster **sur les yeux / le nez / la bouche** (ex. : lunettes, moustache, nez de clown)
- [ ] *(Bonus)* Orienter les masques selon l'inclinaison de la tête (angle entre les deux yeux)
- [ ] *(Bonus)* Supporter plusieurs visages simultanément à l'écran

## 4. Animations interactives en arrière-plan
- [ ] Créer un système d'objets mobiles en PNG (interdiction d'utiliser des `.gif`)
- [ ] Déclencher les animations quand l'utilisateur **sourit** ou **bouge la tête**
- [ ] Effets qui tombent (neige, pluie, confettis, étoiles…)
- [ ] Effets qui traversent l'écran de droite à gauche (oiseaux, voitures, nuages…)
- [ ] *(Optionnel)* Effacer/atténuer l'animation après un délai si l'utilisateur ne sourit/bouge plus

## 5. Menu interactif & Cumul des effets
- [ ] Créer un menu interactif permettant de lancer **plusieurs opérations en même temps** (filtre + masque visage + accessoire yeux/nez/bouche + animation de fond)
- [ ] Choisir l'approche UI : menu graphique (Tkinter / PyQt / CustomTkinter) ou HUD OpenCV + raccourcis clavier / trackbars
- [ ] Ajouter une option pour basculer entre la webcam et une vidéo de test (ex. `medias/video1.mp4`)

## 6. Initiatives personnelles (Bonus)
- [ ] Bouton / raccourci pour prendre une photo (capture d'écran) ou enregistrer un extrait vidéo
- [ ] Affichage des FPS et de l'état des détections (sourire détecté, mouvement détecté)
- [ ] Floutage de l'arrière-plan en gardant le visage net (effet portrait)
- [ ] Miroir / rotation ou réglage dynamique de l'intensité du filtre via curseur (trackbar)

## 7. Rendu & Livrables
- [ ] Nettoyer le dépôt : garder uniquement les fichiers `.py`, les cascades XML et les images utilisées (pas de `.gif`)
- [ ] Rédiger le rapport (max 5 pages) : noms du binôme (Valentin PERROUX, Evan DYNAK), explications des traitements, captures d'écran des masques générés, problèmes rencontrés
- [ ] Enregistrer une vidéo de démonstration montrant le menu et la combinaison des effets
- [ ] Créer l'archive `VosNoms_Projet.zip` et la déposer sur Moodle (1 dépôt par binôme)
