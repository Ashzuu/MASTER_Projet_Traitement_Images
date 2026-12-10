# Todo – Projet Traitement d'images

## 1. Flux vidéo & Détection
- [x] Télécharger les cascades de Haar nécessaires (visage, yeux, bouche, nez, sourire) depuis OpenCV
  → `haarcascades/` : visage (`frontalface_alt2`), yeux (`eye_tree_eyeglasses`), sourire (`smile`) ; le nez et la bouche sont placés à partir des yeux (plus stable)
- [x] Ajouter la détection de visage et éléments (yeux, nez, bouche)
- [x] Dessiner des carrés pour ces détections autour (mode debug activable/désactivable) → option `1 Détection`
- [x] Faire en sorte de détecter également les expressions de visage (sourire) et les mouvements de tête (variation de position du visage)
- [x] Lisser les coordonnées détectées (moyenne glissante) pour éviter le tremblement des masques

## 2. Filtres sur l'image entière
- [x] Implémenter plusieurs filtres sélectionnables (`filtres.py`, 15 filtres) :
  - [x] Sépia
  - [x] Modification de contraste / luminosité
  - [x] Niveaux de gris / Noir & blanc
  - [x] Effet Cartoon / Détection de contours (dessin animé, crayon, bande dessinée)
  - [x] Négatif / Inversé
  - [x] Flou / Vignette (vintage, fond flou en mode portrait)

## 3. Incrustation d'images
- [x] Créer une fonction d'incrustation gérant la transparence (canal Alpha des PNG) et le redimensionnement dynamique (sans `.gif`)
- [x] Prévoir plusieurs images à incruster **sur le visage** (8 : chat, chapeaux, couronne, casque d'astronaute…)
- [x] Prévoir plusieurs images à incruster **sur les yeux / le nez / la bouche** (8 : lunettes, moustache, nez rouge, crocs…)
- [x] *(Bonus)* Orienter les masques selon l'inclinaison de la tête (angle entre les deux yeux)
- [x] *(Bonus)* Supporter plusieurs visages simultanément à l'écran (3 au maximum)

## 4. Animations interactives en arrière-plan
- [x] Créer un système d'objets mobiles en PNG (interdiction d'utiliser des `.gif`)
- [x] Déclencher les animations quand l'utilisateur **sourit** ou **bouge la tête**
- [x] Effets qui tombent (neige, pluie, confettis, pièces d'or, cœurs, étoiles, ballons qui montent)
- [x] Effets qui traversent l'écran de droite à gauche (oiseaux, voitures, chauves-souris, soucoupes, étoiles filantes, météorites)
- [x] *(Optionnel)* Effacer/atténuer l'animation après un délai si l'utilisateur ne sourit/bouge plus (les objets lancés finissent leur course)

## 5. Menu interactif & Cumul des effets
- [x] Créer un menu interactif permettant de lancer **plusieurs opérations en même temps** (filtre + masque visage + accessoire yeux/nez/bouche + animation de fond)
- [x] Choisir l'approche UI → panneau OpenCV à gauche de la vidéo (souris + clavier + flèches), sans bibliothèque en plus
- [x] Ajouter une option pour basculer entre la webcam et une vidéo de test (`medias/video1.mp4`) → écran d'accueil

## 6. Initiatives personnelles (Bonus)
- [x] Bouton / raccourci pour prendre une photo (capture d'écran) ou enregistrer un extrait vidéo (`S`, `R`)
- [x] Affichage des FPS et de l'état des détections (sourire détecté, mouvement détecté)
- [x] Floutage de l'arrière-plan en gardant le visage net (effet portrait)
- [x] Miroir / réglage dynamique de l'intensité du filtre (boutons − / + et flèches du clavier)

### Bonus supplémentaires
- [x] 10 univers en un clic (extraterrestre, astronaute, pirate, sorcier, vampire, super-héros, cirque, fête, grimaces, arcade rétro)
- [x] Fonds virtuels (espace, île, nuit étoilée, flou, couleur sur la personne) avec détourage GrabCut et effet de parallaxe
- [x] Pouvoirs : yeux laser, souffle de feu, aura magique, onomatopées de BD, yeux brillants
- [x] Effets visage : grosse tête, petite tête, gros yeux, pixelisation, peau d'alien, teint de vampire, échange de visages
- [x] Mini-jeu « Attrape les étoiles » joué avec la tête (meilleur score enregistré)
- [x] Boutons virtuels : on agite la main devant une zone pour changer d'univers ou prendre une photo
- [x] Selfie automatique au sourire (compte à rebours, flash, cadre photo)
- [x] Tatouage invisible des captures (TD3) : `python tatouage.py capture.png`
- [x] Comparaison avant / après (séparation déplaçable à la souris), aide intégrée (`?`), fenêtre des masques (`M`)
- [x] Détection accélérée : recherche du visage autour de sa position précédente (environ 3 fois plus rapide)

## 7. Rendu & Livrables
- [x] Nettoyer le dépôt : garder uniquement les fichiers `.py`, les cascades XML et les images utilisées (pas de `.gif`)
- [ ] Rédiger le rapport (max 5 pages) : noms du binôme (Valentin PERROUX, Evan DYNAK), explications des traitements, captures d'écran des masques générés, problèmes rencontrés
- [ ] Enregistrer une vidéo de démonstration montrant le menu et la combinaison des effets (`demo_automatique.py` ou touche `R`)
- [ ] Créer l'archive `VosNoms_Projet.zip` et la déposer sur Moodle (1 dépôt par binôme)
