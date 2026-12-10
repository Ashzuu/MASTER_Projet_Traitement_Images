# -*- coding: utf-8 -*-
"""
Projet - Traitement d'images
Génération des images utilisées pour les incrustations (dessins originaux).
Auteurs : Valentin PERROUX et Evan DYNAK - M1 Informatique en alternance - Université Lyon 2

Les images sont des PNG avec un canal alpha (transparence). Elles sont dessinées
4 fois plus grandes puis réduites, pour avoir des bords lisses (anticrénelage).
Les images sont déjà fournies dans le dossier images/ : ce script ne sert qu'à
les régénérer. Nécessite Pillow (pip install pillow).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(DOSSIER, exist_ok=True)
S = 4                                         # facteur de sur-échantillonnage


def toile(largeur, hauteur):
    img = Image.new("RGBA", (largeur * S, hauteur * S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def sauver(img, nom):
    img = img.resize((img.width // S, img.height // S), Image.LANCZOS)
    img.save(os.path.join(DOSSIER, nom))
    print("image créée :", nom, img.size)


def p(*valeurs):                              # coordonnées -> échelle de dessin
    return [v * S for v in valeurs]


# --- Chapeau haut-de-forme (posé au-dessus de la tête) ----------------------
def chapeau():
    img, d = toile(400, 300)
    d.rounded_rectangle(p(100, 20, 300, 240), radius=14 * S, fill=(25, 25, 30, 255))
    d.rectangle(p(100, 185, 300, 225), fill=(170, 20, 40, 255))               # ruban
    d.ellipse(p(10, 220, 390, 290), fill=(20, 20, 25, 255))                 # bord
    d.ellipse(p(100, 205, 300, 245), fill=(25, 25, 30, 255))
    d.rounded_rectangle(p(120, 35, 140, 180), radius=8 * S, fill=(70, 70, 80, 255))  # reflet
    sauver(img, "chapeau.png")


# --- Couronne -----------------------------------------------------------------
def couronne():
    img, d = toile(400, 240)
    or_ = (240, 190, 40, 255)
    pointes = [(20, 220), (20, 70), (95, 150), (140, 30), (200, 130), (260, 30), (305, 150), (380, 70), (380, 220)]
    d.polygon([tuple(p(x, y)) for x, y in pointes], fill=or_)
    d.rectangle(p(20, 180, 380, 225), fill=(220, 160, 20, 255))
    for x, y in [(20, 70), (140, 30), (260, 30), (380, 70)]:
        d.ellipse(p(x - 14, y - 14, x + 14, y + 14), fill=(250, 220, 90, 255))
    for x, couleur in [(90, (200, 30, 50, 255)), (200, (30, 110, 210, 255)), (310, (40, 160, 70, 255))]:
        d.ellipse(p(x - 20, 182, x + 20, 222), fill=couleur)
        d.ellipse(p(x - 9, 189, x + 1, 199), fill=(255, 255, 255, 180))
    sauver(img, "couronne.png")


# --- Oreilles et moustaches de chat (sur tout le visage) ---------------------
def chat():
    # image de la largeur du visage x 1,5 ; le centre du visage est au centre de l'image
    img, d = toile(600, 600)
    gris, rose = (120, 110, 115, 255), (240, 150, 170, 255)
    d.polygon([tuple(p(x, y)) for x, y in [(95, 170), (150, 20), (240, 115)]], fill=gris)
    d.polygon([tuple(p(x, y)) for x, y in [(505, 170), (450, 20), (360, 115)]], fill=gris)
    d.polygon([tuple(p(x, y)) for x, y in [(125, 150), (155, 60), (210, 118)]], fill=rose)
    d.polygon([tuple(p(x, y)) for x, y in [(475, 150), (445, 60), (390, 118)]], fill=rose)
    # truffe (au niveau du nez : 60 % de la hauteur du visage)
    d.polygon([tuple(p(x, y)) for x, y in [(272, 335), (328, 335), (300, 362)]], fill=(230, 110, 140, 255))
    # moustaches
    for sens in (-1, 1):
        for k, dy in enumerate((-18, 0, 18)):
            x0, y0 = 300 + sens * 45, 360 + dy / 2
            x1, y1 = 300 + sens * 230, 340 + dy * 2.2
            d.line(p(x0, y0, x1, y1), fill=(40, 40, 40, 255), width=5 * S)
    sauver(img, "chat.png")


# --- Moustache (sous le nez) -------------------------------------------------
def moustache():
    img, d = toile(400, 130)
    noir = (35, 25, 20, 255)
    for sens in (-1, 1):
        haut, bas = [], []
        for k in range(0, 101):
            t = k / 100
            x = 200 + sens * 185 * t
            centre = 62 + 22 * math.sin(math.pi * t * 0.9) - 48 * t ** 4   # pointe relevée
            ep = 30 * (1 - t) ** 0.7 + 3                                     # épaisse au centre
            haut.append((x, centre - ep / 2 - 6 * (1 - t)))
            bas.append((x, centre + ep / 2))
        d.polygon([tuple(p(x, y)) for x, y in haut + bas[::-1]], fill=noir)
        x_fin, y_fin = haut[-1]
        d.ellipse(p(x_fin - 9, y_fin - 6, x_fin + 9, y_fin + 12), fill=noir)
    sauver(img, "moustache.png")


# --- Nez rouge ------------------------------------------------------------------
def nez_rouge():
    img, d = toile(200, 200)
    for r in range(90, 0, -2):                              # dégradé radial
        f = r / 90
        c = (int(150 + 100 * (1 - f)), int(10 + 40 * (1 - f)), int(20 + 30 * (1 - f)), 255)
        d.ellipse(p(100 - r, 105 - r, 100 + r, 105 + r), fill=c)
    d.ellipse(p(55, 50, 95, 85), fill=(255, 255, 255, 200))
    sauver(img, "nez_rouge.png")


# --- Lunettes rondes ---------------------------------------------------------------
def lunettes_rondes():
    img, d = toile(600, 220)
    monture = (60, 35, 20, 255)
    for cx in (150, 450):                                   # centres des verres : 25 % et 75 %
        d.ellipse(p(cx - 105, 5, cx + 105, 215), fill=(180, 220, 255, 90))
        d.ellipse(p(cx - 105, 5, cx + 105, 215), outline=monture, width=16 * S)
    d.arc(p(255, 70, 345, 150), start=200, end=340, fill=monture, width=14 * S)
    d.line(p(0, 90, 50, 100), fill=monture, width=14 * S)
    d.line(p(550, 100, 600, 90), fill=monture, width=14 * S)
    sauver(img, "lunettes_rondes.png")


# --- Oiseau (2 positions d'ailes pour l'animation) ----------------------------
def oiseau(nom, ailes_hautes):
    img, d = toile(160, 110)
    noir = (30, 30, 40, 255)
    d.ellipse(p(45, 48, 125, 78), fill=noir)                 # corps (tête à gauche : vole vers la gauche)
    d.ellipse(p(30, 42, 60, 68), fill=noir)                  # tête
    d.polygon([tuple(p(x, y)) for x, y in [(32, 52), (14, 57), (32, 60)]], fill=(240, 170, 30, 255))  # bec
    d.polygon([tuple(p(x, y)) for x, y in [(118, 60), (155, 45), (150, 75)]], fill=noir)              # queue
    if ailes_hautes:
        aile = [(68, 58), (82, 30), (100, 8), (118, 2), (110, 30), (104, 60)]
    else:
        aile = [(68, 66), (84, 88), (100, 104), (118, 108), (110, 82), (104, 66)]
    d.polygon([tuple(p(x, y)) for x, y in aile], fill=(55, 55, 70, 255))
    sauver(img, nom)


# --- Voiture (roule vers la gauche) -------------------------------------------------
def voiture():
    img, d = toile(320, 150)
    d.rounded_rectangle(p(10, 60, 310, 115), radius=20 * S, fill=(210, 40, 45, 255))
    d.polygon([tuple(p(x, y)) for x, y in [(70, 62), (105, 15), (215, 15), (260, 62)]], fill=(210, 40, 45, 255))
    d.polygon([tuple(p(x, y)) for x, y in [(90, 60), (115, 25), (160, 25), (160, 60)]], fill=(170, 215, 240, 255))
    d.polygon([tuple(p(x, y)) for x, y in [(170, 60), (170, 25), (210, 25), (240, 60)]], fill=(170, 215, 240, 255))
    d.ellipse(p(14, 72, 34, 88), fill=(255, 240, 150, 255))   # phare avant (à gauche)
    for cx in (75, 245):
        d.ellipse(p(cx - 30, 90, cx + 30, 150), fill=(25, 25, 25, 255))
        d.ellipse(p(cx - 13, 107, cx + 13, 133), fill=(170, 170, 170, 255))
    sauver(img, "voiture.png")


if __name__ == "__main__":
    chapeau()
    couronne()
    chat()
    moustache()
    nez_rouge()
    lunettes_rondes()
    oiseau("oiseau_1.png", True)
    oiseau("oiseau_2.png", False)
    voiture()
