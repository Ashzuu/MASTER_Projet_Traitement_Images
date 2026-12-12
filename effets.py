import cv2
import numpy as np

EFFETS_VISAGE = ["Pixelisation", "Gros yeux"]


def masque_personne(h, w, visages):
    """Masque simple (tete + epaules) pour passer les animations derriere ou flouter le fond."""
    masque = np.zeros((h, w), dtype=np.uint8)
    for v in visages:
        x, y, fw, fh = v["rect"]
        cx = int(x + fw / 2)
        cv2.ellipse(masque, (cx, int(y + 0.45 * fh)), (int(0.62 * fw), int(0.8 * fh)),
                    v["angle"], 0, 360, 255, -1)
        cv2.rectangle(masque, (int(cx - 0.3 * fw), int(y + 0.8 * fh)),
                      (int(cx + 0.3 * fw), int(y + 1.5 * fh)), 255, -1)
        cv2.ellipse(masque, (cx, int(y + 2.6 * fh)), (int(1.8 * fw), int(1.4 * fh)),
                    0, 0, 360, 255, -1)
    return masque


def flou_arriere_plan(image, visages):
    h, w = image.shape[:2]
    petit = cv2.resize(image, (max(1, w // 4), max(1, h // 4)))
    fond = cv2.resize(cv2.GaussianBlur(petit, (15, 15), 0), (w, h))
    if not visages:
        return fond
    masque = cv2.GaussianBlur(masque_personne(h, w, visages), (21, 21), 0)
    alpha = masque[:, :, None] / 255.0
    return (alpha * image + (1.0 - alpha) * fond).astype(np.uint8)


def pixeliser_visage(image, visages):
    h, w = image.shape[:2]
    for v in visages:
        x, y, fw, fh = v["rect"].astype(int)
        xa, ya = max(0, x), max(0, y)
        xb, yb = min(w, x + fw), min(h, y + fh)
        if xb - xa < 12 or yb - ya < 12:
            continue
        roi = image[ya:yb, xa:xb]
        petit = cv2.resize(roi, (12, 12), interpolation=cv2.INTER_LINEAR)
        image[ya:yb, xa:xb] = cv2.resize(petit, (xb - xa, yb - ya), interpolation=cv2.INTER_NEAREST)


def _loupe(image, cx, cy, rayon, force=0.65):
    r = int(rayon)
    if r < 6:
        return
    H, W = image.shape[:2]
    xa, ya = max(0, cx - r), max(0, cy - r)
    xb, yb = min(W, cx + r + 1), min(H, cy + r + 1)
    if xa >= xb or ya >= yb:
        return
    xs, ys = np.meshgrid(np.arange(xa, xb, dtype=np.float32), np.arange(ya, yb, dtype=np.float32))
    dx, dy = xs - cx, ys - cy
    d = np.sqrt(dx * dx + dy * dy) / r
    facteur = np.where(d < 1.0, 1.0 - force * (1.0 - d) ** 2, 1.0).astype(np.float32)
    map_x = (cx + dx * facteur).astype(np.float32)
    map_y = (cy + dy * facteur).astype(np.float32)
    image[ya:yb, xa:xb] = cv2.remap(image, map_x, map_y,
                                    cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def gros_yeux(image, visages):
    for v in visages:
        xg, yg, xd, yd = v["yeux"].astype(int)
        rayon = 0.65 * v["ecart"]
        _loupe(image, xg, yg, rayon)
        _loupe(image, xd, yd, rayon)


def appliquer_effet_visage(image, visages, index):
    if EFFETS_VISAGE[index] == "Pixelisation":
        pixeliser_visage(image, visages)
    else:
        gros_yeux(image, visages)
