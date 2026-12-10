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


# =============================================================================
# Univers : accessoires (dessins originaux)
# =============================================================================
def lueur(img, rayon):
    """Halo lumineux : copie floutée de l'image, placée sous l'image."""
    halo = img.filter(ImageFilter.GaussianBlur(rayon * S))
    return Image.alpha_composite(halo, img)


def etoile_points(cx, cy, r_ext, r_int, n=5, rotation=-90):
    pts = []
    for k in range(2 * n):
        r = r_ext if k % 2 == 0 else r_int
        a = math.radians(rotation + k * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return [tuple(p(x, y)) for x, y in pts]


def disque_degrade(d, cx, cy, r, centre, bord, decalage=(0, 0)):
    """Disque dont la couleur passe de « centre » (près du reflet) à « bord »."""
    for k in range(int(r), 0, -1):
        f = k / r
        c = tuple(int(bord[i] * f + centre[i] * (1 - f)) for i in range(4))
        ox, oy = decalage[0] * (1 - f), decalage[1] * (1 - f)
        d.ellipse(p(cx - k + ox, cy - k + oy, cx + k + ox, cy + k + oy), fill=c)


# --- Casque d'astronaute (bulle de verre autour de la tête) --------------------------
def casque_astronaute():
    img, d = toile(700, 760)
    d.ellipse(p(30, 30, 670, 670), fill=(190, 225, 255, 40))                 # verre
    d.arc(p(70, 60, 630, 620), start=195, end=262, fill=(255, 255, 255, 170), width=22 * S)   # reflets
    d.arc(p(120, 110, 580, 570), start=205, end=232, fill=(255, 255, 255, 110), width=10 * S)
    d.arc(p(60, 60, 640, 640), start=20, end=50, fill=(255, 255, 255, 90), width=8 * S)
    d.ellipse(p(30, 30, 670, 670), outline=(225, 235, 250, 220), width=12 * S)
    d.rounded_rectangle(p(130, 600, 570, 710), radius=45 * S, fill=(236, 238, 243, 255),
                        outline=(150, 156, 168, 255), width=5 * S)                 # col
    d.rectangle(p(132, 642, 568, 664), fill=(35, 90, 200, 255))
    for x, c in ((200, (255, 80, 60)), (240, (255, 200, 40)), (460, (70, 220, 120)), (500, (60, 160, 255))):
        d.ellipse(p(x - 11, 675, x + 11, 697), fill=c + (255,))
    sauver(img, "casque_astronaute.png")


# --- Antennes d'extraterrestre (serre-tête) --------------------------------------
def antennes_alien():
    img, d = toile(600, 420)
    vert, vert_fonce = (90, 200, 60, 255), (40, 120, 30, 255)
    d.arc(p(70, 290, 530, 560), start=198, end=342, fill=vert_fonce, width=30 * S)      # serre-tête
    d.arc(p(70, 290, 530, 560), start=198, end=342, fill=vert, width=18 * S)
    for sens in (-1, 1):
        pts = []
        for k in range(31):
            t = k / 30
            x = 300 + sens * (95 + 120 * t + 40 * math.sin(t * math.pi))
            y = 318 - 250 * t
            pts.append((x, y))
        d.line([tuple(p(x, y)) for x, y in pts], fill=vert_fonce, width=12 * S, joint="curve")
        cx, cy = pts[-1]
        couche = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(couche)
        disque_degrade(dc, cx, cy, 42, (230, 255, 120, 255), (60, 170, 40, 255), (-14, -14))
        dc.ellipse(p(cx - 22, cy - 26, cx - 6, cy - 10), fill=(255, 255, 255, 210))
        img = Image.alpha_composite(img, lueur(couche, 10))
        d = ImageDraw.Draw(img)
    sauver(img, "antennes_alien.png")


# --- Visière futuriste (sur les yeux) -----------------------------------------------
def visiere_cyber():
    img, d = toile(720, 210)
    forme = [(15, 75), (110, 28), (610, 28), (705, 75), (692, 150), (600, 188), (120, 188), (28, 150)]
    d.polygon([tuple(p(x, y)) for x, y in forme], fill=(52, 58, 70, 248), outline=(150, 160, 175, 255))
    d.line(p(130, 42, 590, 42), fill=(185, 195, 210, 160), width=5 * S)
    bande = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(bande).rounded_rectangle(p(85, 82, 635, 136), radius=26 * S, fill=(0, 235, 255, 235))
    img = Image.alpha_composite(img, lueur(bande, 9))
    d = ImageDraw.Draw(img)
    for x in range(110, 620, 36):                                # lignes de balayage
        d.line(p(x, 88, x + 14, 130), fill=(190, 255, 255, 120), width=3 * S)
    d.ellipse(p(648, 92, 662, 106), fill=(255, 60, 60, 255))
    d.ellipse(p(648, 116, 662, 130), fill=(80, 255, 120, 255))
    sauver(img, "visiere_cyber.png")


# --- Chapeau de pirate (tricorne) ------------------------------------------------------
def chapeau_pirate():
    img, d = toile(620, 340)
    noir, or_ = (24, 22, 28, 255), (225, 175, 50, 255)
    d.ellipse(p(140, 30, 480, 290), fill=noir)
    bord = [(10, 250), (70, 165), (190, 212), (310, 196), (430, 212), (550, 165), (610, 250),
            (470, 305), (310, 285), (150, 305)]
    d.polygon([tuple(p(x, y)) for x, y in bord], fill=noir)
    d.line([tuple(p(x, y)) for x, y in bord + [bord[0]]], fill=or_, width=9 * S, joint="curve")
    for a, b in (((262, 112), (358, 190)), ((358, 112), (262, 190))):            # os croisés
        d.line(p(*a, *b), fill=(245, 245, 240, 255), width=15 * S)
        for x, y in (a, b):
            d.ellipse(p(x - 11, y - 11, x + 11, y + 11), fill=(245, 245, 240, 255))
    d.ellipse(p(274, 92, 346, 160), fill=(245, 245, 240, 255))                     # crâne
    d.rounded_rectangle(p(290, 140, 330, 172), radius=6 * S, fill=(245, 245, 240, 255))
    for x in (296, 324):
        d.ellipse(p(x - 9, 113, x + 9, 133), fill=noir)
    d.polygon([tuple(p(x, y)) for x, y in [(310, 136), (304, 148), (316, 148)]], fill=noir)
    sauver(img, "chapeau_pirate.png")


# --- Cache-œil de pirate (sur l'œil droit de l'image) -------------------------------
def cache_oeil():
    img, d = toile(700, 260)
    d.line(p(0, 32, 700, 197), fill=(30, 25, 25, 255), width=14 * S)
    d.ellipse(p(420, 92, 580, 214), fill=(22, 20, 24, 255), outline=(70, 65, 70, 255), width=5 * S)
    d.arc(p(440, 105, 560, 200), start=200, end=260, fill=(110, 110, 120, 200), width=6 * S)
    sauver(img, "cache_oeil.png")


# --- Chapeau de sorcier --------------------------------------------------------------
def chapeau_sorcier():
    img, d = toile(520, 600)
    violet, violet_fonce, or_ = (78, 46, 140, 255), (52, 28, 100, 255), (235, 190, 50, 255)
    d.ellipse(p(10, 430, 510, 565), fill=violet_fonce)
    cone = [(112, 472), (205, 300), (255, 160), (318, 62), (430, 48), (360, 112), (338, 260), (408, 472)]
    d.polygon([tuple(p(x, y)) for x, y in cone], fill=violet)
    d.ellipse(p(108, 448, 412, 500), fill=violet)
    d.polygon([tuple(p(x, y)) for x, y in [(126, 430), (394, 430), (402, 468), (116, 468)]], fill=or_)
    d.rectangle(p(232, 428, 288, 470), outline=(120, 80, 20, 255), width=6 * S)
    for cx, cy, r in ((250, 330, 22), (318, 205, 17), (205, 395, 13), (360, 395, 11)):
        d.polygon(etoile_points(cx, cy, r, r * 0.45), fill=(255, 225, 90, 255))
    d.ellipse(p(300, 300, 350, 350), fill=(255, 225, 90, 255))                    # lune
    d.ellipse(p(314, 292, 362, 340), fill=violet)
    sauver(img, "chapeau_sorcier.png")


# --- Crocs de vampire --------------------------------------------------------------------
def crocs_vampire():
    img, d = toile(300, 160)
    for cx in (100, 200):
        croc = [(cx - 26, 8), (cx + 26, 8), (cx + 9, 112), (cx, 134), (cx - 9, 112)]
        d.polygon([tuple(p(x, y)) for x, y in croc], fill=(250, 250, 245, 255), outline=(170, 170, 165, 255))
    d.ellipse(p(193, 136, 207, 156), fill=(200, 20, 30, 255))                     # goutte
    d.polygon([tuple(p(x, y)) for x, y in [(200, 124), (194, 142), (206, 142)]], fill=(200, 20, 30, 255))
    sauver(img, "crocs_vampire.png")


# --- Masque de super-héros (loup) ------------------------------------------------------
def masque_heros():
    img, d = toile(720, 260)
    rouge, contour = (205, 30, 45, 255), (110, 10, 25, 255)
    for boite in ((70, 45, 370, 225), (350, 45, 650, 225)):
        d.ellipse(p(*boite), fill=rouge)
    d.rectangle(p(300, 85, 420, 175), fill=rouge)
    d.polygon([tuple(p(x, y)) for x, y in [(80, 105), (8, 70), (40, 165)]], fill=rouge)      # pointes
    d.polygon([tuple(p(x, y)) for x, y in [(640, 105), (712, 70), (680, 165)]], fill=rouge)
    for cx in (220, 500):                                                        # trous des yeux
        d.ellipse(p(cx - 78, 92, cx + 78, 178), fill=contour)
        d.ellipse(p(cx - 70, 98, cx + 70, 172), fill=(0, 0, 0, 0))
    d.arc(p(90, 55, 340, 215), start=200, end=250, fill=(255, 120, 130, 200), width=7 * S)
    sauver(img, "masque_heros.png")


# --- Chapeau de fête (cône rayé) ---------------------------------------------------------
def chapeau_fete():
    img, d = toile(320, 450)
    cone = [(160, 40), (38, 430), (282, 430)]
    rayures = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(rayures)
    couleurs = [(255, 90, 120, 255), (255, 210, 60, 255), (80, 190, 255, 255), (120, 220, 110, 255)]
    for k in range(-6, 14):
        y = 40 + k * 45
        dr.polygon([tuple(p(x, yy)) for x, yy in [(0, y), (320, y - 110), (320, y - 65), (0, y + 45)]],
                   fill=couleurs[k % 4])
    masque = Image.new("L", img.size, 0)
    ImageDraw.Draw(masque).polygon([tuple(p(x, y)) for x, y in cone], fill=255)
    img.paste(rayures, (0, 0), masque)
    d = ImageDraw.Draw(img)
    d.line([tuple(p(x, y)) for x, y in cone + [cone[0]]], fill=(120, 60, 140, 255), width=5 * S)
    for k in range(9):                                                            # pompon
        a = k * 40
        x, y = 160 + 20 * math.cos(math.radians(a)), 36 + 20 * math.sin(math.radians(a))
        d.ellipse(p(x - 20, y - 20, x + 20, y + 20), fill=(255, 255, 255, 255))
    d.ellipse(p(140, 16, 180, 56), fill=(255, 240, 120, 255))
    sauver(img, "chapeau_fete.png")


# =============================================================================
# Univers : objets animés
# =============================================================================
def chauve_souris(nom, ailes_hautes):
    img, d = toile(220, 130)
    corps = (40, 25, 55, 255)
    if ailes_hautes:
        aile_g = [(95, 60), (60, 15), (20, 5), (35, 40), (12, 50), (40, 62), (25, 80), (70, 72)]
    else:
        aile_g = [(95, 62), (60, 80), (25, 120), (40, 95), (12, 100), (45, 82), (30, 75), (75, 66)]
    aile_d = [(220 - x, y) for x, y in aile_g]
    d.polygon([tuple(p(x, y)) for x, y in aile_g], fill=corps)
    d.polygon([tuple(p(x, y)) for x, y in aile_d], fill=corps)
    d.ellipse(p(88, 45, 132, 95), fill=corps)
    d.polygon([tuple(p(x, y)) for x, y in [(92, 52), (96, 30), (106, 48)]], fill=corps)
    d.polygon([tuple(p(x, y)) for x, y in [(128, 52), (124, 30), (114, 48)]], fill=corps)
    for x in (102, 118):
        d.ellipse(p(x - 5, 58, x + 5, 68), fill=(255, 220, 60, 255))
    sauver(img, nom)


def soucoupe():
    img, d = toile(280, 170)
    d.ellipse(p(92, 18, 188, 110), fill=(170, 235, 255, 210))                    # dôme
    d.ellipse(p(120, 42, 160, 82), fill=(110, 210, 90, 255))                     # petit passager
    for x in (132, 148):
        d.ellipse(p(x - 6, 52, x + 6, 66), fill=(20, 20, 20, 255))
    d.ellipse(p(108, 28, 135, 48), fill=(255, 255, 255, 160))
    d.ellipse(p(10, 72, 270, 138), fill=(165, 172, 186, 255))                   # coque
    d.ellipse(p(10, 98, 270, 142), fill=(118, 124, 138, 255))
    d.ellipse(p(30, 78, 250, 118), fill=(190, 196, 208, 255))
    for k, c in enumerate([(255, 220, 60), (255, 80, 80), (90, 255, 120), (80, 170, 255), (255, 220, 60)]):
        x = 50 + k * 45
        d.ellipse(p(x - 9, 112, x + 9, 130), fill=c + (255,))
    sauver(img, "soucoupe.png")


def ballon(nom, couleur):
    img, d = toile(140, 270)
    d.line([tuple(p(70 + 8 * math.sin(k / 3), 150 + k * 4)) for k in range(30)], fill=(90, 90, 90, 255), width=2 * S)
    d.polygon([tuple(p(x, y)) for x, y in [(62, 152), (78, 152), (70, 140)]], fill=couleur)
    d.ellipse(p(15, 10, 125, 146), fill=couleur)
    d.ellipse(p(36, 30, 62, 66), fill=(255, 255, 255, 150))
    sauver(img, nom)


def piece_or():
    img, d = toile(120, 120)
    disque_degrade(d, 60, 60, 56, (255, 240, 150, 255), (200, 140, 20, 255), (-15, -15))
    d.ellipse(p(14, 14, 106, 106), outline=(170, 110, 10, 255), width=4 * S)
    d.polygon(etoile_points(60, 62, 30, 13), fill=(215, 155, 25, 255))
    d.arc(p(18, 18, 102, 102), start=200, end=250, fill=(255, 255, 230, 220), width=4 * S)
    sauver(img, "piece_or.png")


def coeur():
    img, d = toile(120, 110)
    rouge = (235, 45, 85, 255)
    d.ellipse(p(8, 8, 64, 64), fill=rouge)
    d.ellipse(p(56, 8, 112, 64), fill=rouge)
    d.polygon([tuple(p(x, y)) for x, y in [(12, 48), (108, 48), (60, 104)]], fill=rouge)
    d.ellipse(p(24, 20, 44, 38), fill=(255, 200, 215, 220))
    sauver(img, "coeur.png")


def etoile():
    img, d = toile(120, 120)
    couche = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(couche)
    dc.polygon(etoile_points(60, 63, 52, 22), fill=(255, 215, 40, 255), outline=(240, 140, 20, 255))
    dc.polygon(etoile_points(60, 63, 30, 13), fill=(255, 245, 160, 255))
    sauver(lueur(couche, 5), "etoile.png")


def meteorite():
    img, d = toile(150, 180)
    flammes = Image.new("RGBA", img.size, (0, 0, 0, 0))
    df = ImageDraw.Draw(flammes)
    df.polygon([tuple(p(x, y)) for x, y in [(40, 120), (60, 10), (75, 70), (95, 0), (110, 120)]], fill=(255, 120, 30, 200))
    df.polygon([tuple(p(x, y)) for x, y in [(52, 122), (70, 45), (80, 85), (92, 40), (100, 122)]], fill=(255, 220, 80, 230))
    img = Image.alpha_composite(img, lueur(flammes, 6))
    d = ImageDraw.Draw(img)
    roche = [(42, 128), (55, 102), (85, 96), (110, 112), (114, 140), (98, 168), (64, 170), (40, 152)]
    d.polygon([tuple(p(x, y)) for x, y in roche], fill=(120, 100, 85, 255))
    for x, y, r in ((65, 125, 9), (92, 140, 7), (70, 152, 5)):
        d.ellipse(p(x - r, y - r, x + r, y + r), fill=(85, 70, 60, 255))
    sauver(img, "meteorite.png")


def police_grasse(taille):
    from PIL import ImageFont
    for nom in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "arialbd.ttf", "C:/Windows/Fonts/arialbd.ttf", "/Library/Fonts/Arial Bold.ttf"):
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            pass
    return ImageFont.load_default(taille)


def bulle_bd(nom, texte, fond, couleur_texte, graine):
    """Bulle d'onomatopée de bande dessinée : étoile irrégulière et texte en gras."""
    import random
    hasard = random.Random(graine)
    img, d = toile(340, 230)
    pts = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        r = (1.0 if k % 2 == 0 else 0.72) * hasard.uniform(0.9, 1.05)
        pts.append((170 + 160 * r * math.cos(a), 115 + 105 * r * math.sin(a)))
    d.polygon([tuple(p(x, y)) for x, y in pts], fill=(20, 20, 20, 255))
    d.polygon([tuple(p(170 + (x - 170) * 0.93, 115 + (y - 115) * 0.92)) for x, y in pts], fill=fond)
    police = police_grasse(64 * S)
    boite = d.textbbox((0, 0), texte, font=police, stroke_width=5 * S)
    x = (img.width - (boite[2] - boite[0])) / 2 - boite[0]
    y = (img.height - (boite[3] - boite[1])) / 2 - boite[1]
    d.text((x, y), texte, font=police, fill=couleur_texte, stroke_width=5 * S, stroke_fill=(20, 20, 20, 255))
    sauver(img.rotate(hasard.uniform(-12, 12), resample=Image.BICUBIC), nom)


# =============================================================================
# Fonds virtuels (1280 x 720, opaques)
# =============================================================================
def degrade_vertical(largeur, hauteur, haut, bas):
    img = Image.new("RGB", (largeur, hauteur))
    d = ImageDraw.Draw(img)
    for y in range(hauteur):
        t = y / (hauteur - 1)
        d.line([(0, y), (largeur, y)], fill=tuple(int(haut[i] * (1 - t) + bas[i] * t) for i in range(3)))
    return img


def ciel_etoile(img, nombre, graine, hauteur_max=None):
    import random
    hasard = random.Random(graine)
    d = ImageDraw.Draw(img)
    h = hauteur_max or img.height
    for _ in range(nombre):
        x, y = hasard.uniform(0, img.width), hasard.uniform(0, h)
        b = hasard.randint(120, 255)
        r = hasard.choice([0.6, 0.8, 1.0, 1.0, 1.4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 20)))
    for _ in range(nombre // 40):                                           # étoiles brillantes
        x, y = hasard.uniform(0, img.width), hasard.uniform(0, h)
        d.line([(x - 7, y), (x + 7, y)], fill=(255, 255, 255), width=1)
        d.line([(x, y - 7), (x, y + 7)], fill=(255, 255, 255), width=1)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255))


def fond_espace():
    w, h = 1280, 720
    img = degrade_vertical(w, h, (6, 8, 26), (18, 10, 42)).convert("RGBA")
    nebuleuse = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dn = ImageDraw.Draw(nebuleuse)
    for x, y, rx, ry, c in ((300, 250, 330, 170, (120, 40, 170, 120)), (520, 380, 300, 140, (30, 90, 210, 110)),
                            (900, 520, 360, 160, (170, 40, 120, 90)), (1100, 150, 200, 120, (40, 140, 200, 70))):
        dn.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)
    img = Image.alpha_composite(img, nebuleuse.filter(ImageFilter.GaussianBlur(90)))
    img = img.convert("RGB")
    ciel_etoile(img, 1100, 7)
    img = img.convert("RGBA")
    planete = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))                # dessin en 2x
    dp = ImageDraw.Draw(planete)
    cx, cy, r = 2 * 1010, 2 * 185, 2 * 115
    anneau = [cx - 2.1 * r, cy - 0.55 * r, cx + 2.1 * r, cy + 0.55 * r]
    dp.arc(anneau, 180, 360, fill=(220, 190, 150, 210), width=16)            # moitié arrière de l'anneau
    disque = Image.new("RGBA", planete.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(disque)
    for k in range(int(r), 0, -1):
        f = k / r
        c = (int(235 * (1 - f) + 150 * f), int(160 * (1 - f) + 80 * f), int(95 * (1 - f) + 50 * f), 255)
        o = -30 * (1 - f)
        dd.ellipse([cx - k + o, cy - k + o, cx + k + o, cy + k + o], fill=c)
    bandes = Image.new("RGBA", planete.size, (0, 0, 0, 0))
    db = ImageDraw.Draw(bandes)
    for k, dy in enumerate(range(-160, 170, 48)):
        db.rectangle([cx - r, cy + dy - 14, cx + r, cy + dy + 14], fill=(170, 95, 60, 85 if k % 2 else 55))
    masque_disque = Image.new("L", planete.size, 0)
    ImageDraw.Draw(masque_disque).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    disque.paste(Image.alpha_composite(disque, bandes), (0, 0), masque_disque)
    planete = Image.alpha_composite(planete, disque)
    dp = ImageDraw.Draw(planete)
    dp.arc(anneau, 0, 180, fill=(238, 208, 168, 235), width=16)              # moitié avant de l'anneau
    dp.ellipse([2 * 170 - 70, 2 * 575 - 70, 2 * 170 + 70, 2 * 575 + 70], fill=(170, 170, 185, 255))   # lune
    for x, y, rr in ((150, 560, 14), (195, 590, 10), (170, 600, 6)):
        dp.ellipse([2 * x - 2 * rr, 2 * y - 2 * rr, 2 * x + 2 * rr, 2 * y + 2 * rr], fill=(140, 140, 155, 255))
    img = Image.alpha_composite(img, planete.resize((w, h), Image.LANCZOS))
    img.convert("RGB").save(os.path.join(DOSSIER, "fond_espace.png"))
    print("image créée : fond_espace.png", img.size)


def fond_ile():
    w, h = 1280, 720
    horizon = 430
    img = degrade_vertical(w, h, (45, 60, 140), (250, 150, 95)).convert("RGBA")
    soleil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(soleil).ellipse([640 - 95, horizon - 95, 640 + 95, horizon + 95], fill=(255, 215, 110, 255))
    img = Image.alpha_composite(img, lueur_simple(soleil, 40))
    img.paste(degrade_vertical(w, h - horizon, (30, 90, 150), (10, 40, 90)), (0, horizon))   # la mer cache le bas du soleil
    d = ImageDraw.Draw(img)
    for k in range(18):                                                         # reflets du soleil
        y = horizon + 10 + k * 15
        largeur = 120 - k * 5
        d.line([(640 - largeur, y), (640 + largeur, y)], fill=(255, 210, 120, 255), width=3)
    dessin = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dessin)
    dd.ellipse([2 * -160, 2 * 570, 2 * 640, 2 * 860], fill=(232, 200, 140, 255))      # île
    tronc = [(2 * (250 + 40 * t ** 1.5), 2 * (620 - 300 * t)) for t in [k / 20 for k in range(21)]]
    dd.line(tronc, fill=(110, 75, 40, 255), width=2 * 18, joint="curve")
    sx, sy = tronc[-1]
    for a in (-160, -125, -90, -55, -20, 15, 200):                              # palmes
        a = math.radians(a)
        bout = (sx + 2 * 170 * math.cos(a), sy + 2 * 120 * math.sin(a) + 2 * 50)
        milieu = (sx + 2 * 90 * math.cos(a), sy + 2 * 60 * math.sin(a) - 2 * 25)
        dd.polygon([(sx, sy), milieu, bout, (milieu[0], milieu[1] + 2 * 30)], fill=(40, 130, 60, 255))
    for x, y in ((-12, 10), (12, 14), (0, 26)):
        dd.ellipse([sx + 2 * x - 2 * 11, sy + 2 * y - 2 * 11, sx + 2 * x + 2 * 11, sy + 2 * y + 2 * 11], fill=(95, 60, 30, 255))
    bx, by = 2 * 1050, 2 * (horizon - 4)                                        # bateau au loin
    dd.polygon([(bx - 70, by), (bx + 70, by), (bx + 50, by + 24), (bx - 50, by + 24)], fill=(40, 30, 40, 255))
    dd.line([(bx, by), (bx, by - 120)], fill=(40, 30, 40, 255), width=6)
    dd.polygon([(bx + 4, by - 110), (bx + 60, by - 40), (bx + 4, by - 30)], fill=(235, 225, 210, 255))
    dd.polygon([(bx - 4, by - 100), (bx - 50, by - 35), (bx - 4, by - 30)], fill=(235, 225, 210, 255))
    img = Image.alpha_composite(img, dessin.resize((w, h), Image.LANCZOS))
    img.convert("RGB").save(os.path.join(DOSSIER, "fond_ile.png"))
    print("image créée : fond_ile.png", img.size)


def lueur_simple(img, rayon):
    return Image.alpha_composite(img.filter(ImageFilter.GaussianBlur(rayon)), img)


def fond_nuit():
    w, h = 1280, 720
    img = degrade_vertical(w, h, (10, 14, 42), (52, 36, 90))
    ciel_etoile(img, 700, 3, hauteur_max=520)
    img = img.convert("RGBA")
    lune = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lune)
    dl.ellipse([980 - 105, 165 - 105, 980 + 105, 165 + 105], fill=(248, 242, 215, 255))
    img = Image.alpha_composite(img, lueur_simple(lune, 35))
    d = ImageDraw.Draw(img)
    for x, y, r in ((945, 135, 22), (1010, 200, 16), (1020, 125, 11), (960, 215, 9)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(228, 222, 196, 255))
    collines = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    dc = ImageDraw.Draw(collines)
    for couleur, base, amplitude, phase in (((30, 22, 56, 255), 560, 60, 0.0), ((16, 12, 32, 255), 620, 50, 1.7)):
        pts = [(2 * x, 2 * (base - amplitude * math.sin(x / 210 + phase))) for x in range(0, w + 20, 20)]
        dc.polygon(pts + [(2 * w, 2 * h), (0, 2 * h)], fill=couleur)
    cx, cy = 2 * 300, 2 * (560 - 60 * math.sin(300 / 210) - 10)               # petit château
    noir = (16, 12, 32, 255)
    dc.rectangle([cx - 90, cy - 120, cx + 90, cy + 90], fill=noir)
    for dx in (-90, 50):
        dc.rectangle([cx + dx, cy - 190, cx + dx + 40, cy + 90], fill=noir)
        dc.polygon([(cx + dx - 6, cy - 190), (cx + dx + 46, cy - 190), (cx + dx + 20, cy - 250)], fill=noir)
    dc.rectangle([cx - 12, cy - 70, cx + 12, cy - 40], fill=(255, 210, 90, 255))       # fenêtre allumée
    img = Image.alpha_composite(img, collines.resize((w, h), Image.LANCZOS))
    img.convert("RGB").save(os.path.join(DOSSIER, "fond_nuit.png"))
    print("image créée : fond_nuit.png", img.size)


if __name__ == "__main__":
    # accessoires de départ
    chapeau()
    couronne()
    chat()
    moustache()
    nez_rouge()
    lunettes_rondes()
    oiseau("oiseau_1.png", True)
    oiseau("oiseau_2.png", False)
    voiture()
    # univers
    casque_astronaute()
    antennes_alien()
    visiere_cyber()
    chapeau_pirate()
    cache_oeil()
    chapeau_sorcier()
    crocs_vampire()
    masque_heros()
    chapeau_fete()
    chauve_souris("chauve_souris_1.png", True)
    chauve_souris("chauve_souris_2.png", False)
    soucoupe()
    for nom, c in (("ballon_rouge.png", (235, 60, 70, 255)), ("ballon_bleu.png", (60, 130, 235, 255)),
                   ("ballon_jaune.png", (250, 205, 50, 255)), ("ballon_vert.png", (80, 200, 100, 255))):
        ballon(nom, c)
    piece_or()
    coeur()
    etoile()
    meteorite()
    for k, (nom, texte, fond, couleur) in enumerate((
            ("bulle_boum.png", "BOUM !", (255, 225, 60, 255), (230, 40, 40, 255)),
            ("bulle_paf.png", "PAF !", (255, 255, 255, 255), (40, 110, 230, 255)),
            ("bulle_wizz.png", "WIZZ !", (120, 230, 255, 255), (250, 90, 30, 255)),
            ("bulle_bing.png", "BING !", (255, 150, 200, 255), (255, 240, 60, 255)),
            ("bulle_vlan.png", "VLAN !", (180, 255, 120, 255), (200, 40, 160, 255)))):
        bulle_bd(nom, texte, fond, couleur, k)
    # fonds virtuels
    fond_espace()
    fond_ile()
    fond_nuit()
