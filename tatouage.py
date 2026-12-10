# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2
Tatouage invisible des captures (reprise du TD3 : bits de poids faible).

Le message (auteurs, date, réglages) est écrit dans le bit de poids faible du canal
bleu des premiers pixels : chaque valeur change au plus de 1 sur 255, ce qui est
invisible à l'oeil. Format : « TD3 » (3 octets), longueur du message (4 octets),
puis le message en UTF-8. Il faut enregistrer en PNG (sans perte) : la compression
JPEG détruirait ces bits.

Lecture d'une capture :  python tatouage.py captures/capture_xxx.png
"""
import sys

import cv2
import numpy as np

SIGNATURE = b"TD3"


def cacher(image, message):
    """Renvoie une copie de image (BGR) contenant message dans les bits de poids faible du bleu."""
    donnees = message.encode("utf-8")
    octets = SIGNATURE + len(donnees).to_bytes(4, "big") + donnees
    bits = np.unpackbits(np.frombuffer(octets, np.uint8))
    sortie = image.copy()
    bleu = sortie[:, :, 0].flatten()
    if bits.size > bleu.size:
        raise ValueError("Message trop long pour cette image")
    bleu[:bits.size] = (bleu[:bits.size] & 0xFE) | bits      # on remplace le dernier bit
    sortie[:, :, 0] = bleu.reshape(sortie.shape[:2])
    return sortie


def lire(image):
    """Message caché dans image, ou None s'il n'y en a pas."""
    bits = image[:, :, 0].flatten() & 1
    if bits.size < 56 or np.packbits(bits[:24]).tobytes() != SIGNATURE:
        return None
    n = int.from_bytes(np.packbits(bits[24:56]).tobytes(), "big")
    if 56 + 8 * n > bits.size:
        return None
    return np.packbits(bits[56:56 + 8 * n]).tobytes().decode("utf-8", errors="replace")


def enregistrer(chemin, image, message):
    """Enregistre image en PNG avec le message caché."""
    cv2.imwrite(chemin, cacher(image, message))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python tatouage.py image.png")
        sys.exit(1)
    for fichier in sys.argv[1:]:
        img = cv2.imread(fichier)
        if img is None:
            print(fichier, ": image illisible")
            continue
        message = lire(img)
        print(fichier, ":", message if message else "aucun tatouage trouvé")
