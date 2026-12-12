#!/usr/bin/env python3
"""Generate every Totoro pixel-art frame used by the desktop pet.

All frames are drawn on a 60x60 pixel grid and upscaled x7 with NEAREST to the
420x420 canvas expected by renderer/pet.js.  The ground line is y=55 in grid
space (=385px of 420, matching BASELINE=388), and every clip shares it so
switching poses never makes the pet jump.

Usage: python3 tools/generate_assets.py
"""
from PIL import Image, ImageDraw
import math
import os

G = 60                 # low-resolution drawing grid
SCALE = 7              # 60 * 7 = 420
OUT = G * SCALE
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')

OUTLINE = (58, 74, 80, 255)       # dark slate outline
BODY = (120, 139, 145, 255)       # Totoro grey-blue
BODY_LIGHT = (132, 151, 156, 255)
BODY_SHADE = (108, 127, 135, 255)
BELLY = (243, 235, 214, 255)      # warm cream
BELLY_SHADE = (224, 214, 191, 255)
MARK = (110, 129, 136, 255)       # belly chevrons
INNER_EAR = (91, 108, 114, 255)
EYE_WHITE = (251, 247, 234, 255)
PUPIL = (43, 50, 56, 255)
NOSE = (57, 67, 74, 255)
MOUTH_IN = (90, 59, 59, 255)
TONGUE = (217, 138, 138, 255)
BLUSH = (217, 160, 160, 255)
TEAR = (127, 182, 217, 255)
SPARKLE = (255, 244, 189, 255)
ACORN = (169, 113, 62, 255)
ACORN_CAP = (110, 74, 43, 255)
LEAF = (110, 155, 91, 255)
TRANSPARENT = (0, 0, 0, 0)


def blank():
    return Image.new('RGBA', (G, G), TRANSPARENT)


def mirror_box(box):
    x0, y0, x1, y1 = box
    return (G - 1 - x1, y0, G - 1 - x0, y1)


def mirror_pt(p):
    return (G - 1 - p[0], p[1])


def mirror_poly(poly):
    return [mirror_pt(p) for p in poly]


def ell(d, box, fill, outline=None, width=1):
    d.ellipse(tuple(round(v) for v in box), fill=fill, outline=outline, width=width)


def shade_body(img):
    """Cheap two-tone shading: left rim lighter, right rim darker."""
    px = img.load()
    for y in range(G):
        for x in range(G):
            r, g, b, a = px[x, y]
            if a == 0 or (r, g, b) != BODY[:3]:
                continue
            if x >= 44:
                px[x, y] = BODY_SHADE
            elif x <= 14:
                px[x, y] = BODY_LIGHT


def draw_body_front(img, *, arm=0.0, lift=0, side=False):
    d = ImageDraw.Draw(img)
    bob = -lift
    # Pointy ears (outline + fill), left then mirrored.
    ear = [(14, 22 + bob), (19, 4 + bob), (27, 20 + bob)]
    inner = [(16, 21 + bob), (20, 9 + bob), (25, 20 + bob)]
    for poly in (ear, mirror_poly(ear)):
        d.polygon(poly, fill=OUTLINE)
    for poly in (inner, mirror_poly(inner)):
        d.polygon(poly, fill=BODY)
    for poly in ([(18, 19 + bob), (20, 12 + bob), (23, 19 + bob)],
                 mirror_poly([(18, 19 + bob), (20, 12 + bob), (23, 19 + bob)])):
        d.polygon(poly, fill=INNER_EAR)

    # One continuous pear-shaped silhouette.
    ell(d, (10, 17 + bob, 50, 57), OUTLINE)
    ell(d, (11, 18 + bob, 49, 56), BODY)
    shade_body(img)

    # Stubby arms: arm=0 resting at the hip, arm=1 stretched overhead.
    rest = (7, 36, 16, 46)
    raised = (4, 20, 13, 31)
    ab = tuple(round(a + (b - a) * arm) for a, b in zip(rest, raised))
    for box in (ab, mirror_box(ab)):
        ell(d, box, OUTLINE)
    inner_arm = (ab[0] + 1, ab[1] + 1, ab[2] - 1, ab[3] - 1)
    for box in (inner_arm, mirror_box(inner_arm)):
        ell(d, box, BODY)

    # Cream belly with the classic chevron markings.
    ell(d, (16, 31 + bob // 2, 44, 57), BELLY_SHADE)
    ell(d, (17, 32 + bob // 2, 43, 56), BELLY)
    for cy in (38, 44, 50):
        for cx in (23, 30, 37):
            d.line([(cx - 2, cy + 1), (cx, cy - 1), (cx + 2, cy + 1)],
                   fill=MARK, width=1)

    # Feet stay on the shared ground line.
    for box in ((15, 51, 26, 57), (34, 51, 45, 57)):
        ell(d, box, BELLY_SHADE)
    for box in ((16, 52, 25, 56), (35, 52, 44, 56)):
        ell(d, box, BELLY)
    for cx in (20, 40):
        d.line([(cx, 54), (cx, 56)], fill=BELLY_SHADE, width=1)
    return img


def draw_face_front(img, *, pupil=(0, 0), nose_gaze=False, mouth=0.0,
                    eyes_closed=False, blush=0, tears=0, sparkles=0):
    d = ImageDraw.Draw(img)
    centers = [(25, 29), (34, 29)]
    for i, (cx, cy) in enumerate(centers):
        ell(d, (cx - 4, cy - 4, cx + 3, cy + 3), OUTLINE)
        ell(d, (cx - 3, cy - 3, cx + 2, cy + 2), EYE_WHITE)
        if eyes_closed:
            d.line([(cx - 3, cy), (cx + 2, cy)], fill=PUPIL, width=1)
            continue
        dx, dy = pupil
        if nose_gaze:  # cross-eyed "look at the nose"
            dx = 2 if i == 0 else -2
            dy = 1
        px, py = cx + dx, cy + dy
        ell(d, (px - 2, py - 2, px + 1, py + 1), PUPIL)
        d.point((px - 1, py - 1), fill=EYE_WHITE)

    # Small dark nose between the eyes.
    ell(d, (28, 31, 31, 33), NOSE)

    # Mouth: closed smile by default, an open "hoo~" when calling.
    if mouth > 0.05:
        h = 2 + 4 * mouth
        ell(d, (27, 33, 33, 33 + h), OUTLINE)
        ell(d, (28, 34, 32, 32 + h), MOUTH_IN)
        ell(d, (29, 34 + h - 3, 31, 33 + h), TONGUE)
    else:
        d.arc((25, 32, 34, 39), 0, 180, fill=OUTLINE, width=1)
        d.rectangle((28, 34, 29, 35), fill=EYE_WHITE)
        d.rectangle((30, 34, 31, 35), fill=EYE_WHITE)

    # Three short, soft whiskers on each cheek.
    for a, b in [((20, 32), (15, 31)), ((20, 34), (14, 34)), ((20, 36), (15, 37))]:
        d.line([a, b], fill=BODY_SHADE, width=1)
        d.line([mirror_pt(a), mirror_pt(b)], fill=BODY_SHADE, width=1)

    if blush:
        for box in ((18, 32, 21, 34), (39, 32, 42, 34)):
            ell(d, box, BLUSH)
    for k in range(tears):
        for box in ((22, 32, 23, 35 + k), (37, 32, 38, 35 + k)):
            ell(d, box, TEAR)
    for k in range(sparkles):
        for (cx, cy) in ((15, 24 + k * 3), (45, 27 + k * 3)):
            d.line([(cx - 1, cy), (cx + 1, cy)], fill=SPARKLE, width=1)
            d.line([(cx, cy - 1), (cx, cy + 1)], fill=SPARKLE, width=1)
    return img


def front(**kw):
    body_kw = {k: kw[k] for k in ('arm', 'lift') if k in kw}
    face_kw = {k: kw[k] for k in ('pupil', 'nose_gaze', 'mouth', 'eyes_closed',
                                  'blush', 'tears', 'sparkles') if k in kw}
    img = draw_body_front(blank(), **body_kw)
    return draw_face_front(img, **face_kw)


def draw_acorn(d, cx, cy):
    ell(d, (cx - 3, cy - 1, cx + 3, cy + 4), OUTLINE)
    ell(d, (cx - 2, cy, cx + 2, cy + 3), ACORN)
    ell(d, (cx - 3, cy - 3, cx + 3, cy), ACORN_CAP)
    d.rectangle((cx - 1, cy - 5, cx, cy - 4), fill=ACORN_CAP)
    d.polygon([(cx + 2, cy - 3), (cx + 5, cy - 5), (cx + 4, cy - 2)], fill=LEAF)


def draw_side(img, phase):
    """Side profile facing LEFT (walk art), with an alternating gait."""
    d = ImageDraw.Draw(img)
    bob = round(1.2 * math.sin(2 * phase))
    step = round(3 * math.sin(phase))
    # Ears (two overlapping, seen from the side).
    for poly in ([(18, 20 + bob), (21, 4 + bob), (29, 19 + bob)],
                 [(26, 20 + bob), (31, 7 + bob), (36, 20 + bob)]):
        d.polygon(poly, fill=OUTLINE)
    for poly in ([(20, 19 + bob), (22, 9 + bob), (27, 19 + bob)],
                 [(28, 19 + bob), (31, 11 + bob), (34, 19 + bob)]):
        d.polygon(poly, fill=BODY)

    # Body + prominent round belly to the left.
    ell(d, (10, 16 + bob, 50, 55 + bob), OUTLINE)
    ell(d, (11, 17 + bob, 49, 54 + bob), BODY)
    shade_body(img)
    ell(d, (8, 30 + bob, 34, 56 + bob), BELLY_SHADE)
    ell(d, (9, 31 + bob, 33, 55 + bob), BELLY)
    for cy in (38, 44, 50):
        for cx in (15, 21, 27):
            d.line([(cx - 2, cy + 1), (cx, cy - 1), (cx + 2, cy + 1)],
                   fill=MARK, width=1)

    # Tail at the back.
    ell(d, (45, 37 + bob, 54, 47 + bob), OUTLINE)
    ell(d, (46, 38 + bob, 53, 46 + bob), BODY_SHADE)

    # Walking feet (one forward, one back).
    for cx, off in ((19, step), (37, -step)):
        ell(d, (cx - 5 + off, 50, cx + 5 + off, 57), BELLY_SHADE)
        ell(d, (cx - 4 + off, 51, cx + 4 + off, 56), BELLY)

    # Face on the left side, nose pointing LEFT.
    ell(d, (14, 24 + bob, 21, 31 + bob), OUTLINE)
    ell(d, (15, 25 + bob, 20, 30 + bob), EYE_WHITE)
    ell(d, (16, 26 + bob, 19, 29 + bob), PUPIL)
    d.point((17, 26 + bob), fill=EYE_WHITE)
    ell(d, (10, 31 + bob, 13, 33 + bob), NOSE)
    d.arc((11, 32 + bob, 18, 37 + bob), 0, 160, fill=OUTLINE, width=1)
    for a, b in [((13, 33), (8, 32)), ((13, 35), (7, 35)), ((13, 37), (9, 38))]:
        d.line([a, b], fill=BODY_SHADE, width=1)
    # Little forepaw.
    ell(d, (12, 38 + bob, 19, 46 + bob), OUTLINE)
    ell(d, (13, 39 + bob, 18, 45 + bob), BODY)
    return img


def upscale(img):
    return img.resize((OUT, OUT), Image.NEAREST)


def save(img, rel):
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    upscale(img).save(p)


def numbered(clip, make):
    for i in range(1, 10):
        save(make(i, 2 * math.pi * (i - 1) / 9), f'{clip}/{i:02d}.png')


def main():
    # ---- REST gaze frames: body identical, only pupils move -----------------
    dirs = {
        'right': (2, 0), 'upright': (2, -2), 'up': (0, -2),
        'upleft': (-2, -2), 'left': (-2, 0), 'downleft': (-2, 2),
        'down': (0, 2), 'forward': (0, 0),
    }
    for name, pupil in dirs.items():
        save(front(pupil=pupil), f'eyes/{name}.png')
    save(front(nose_gaze=True), 'eyes/nose.png')

    # ---- walk: side profile gait --------------------------------------------
    numbered('walk', lambda i, p: draw_side(blank(), p))

    # ---- stretch: raise both arms, yawn, settle ------------------------------
    def stretch(i, p):
        k = (1 - math.cos(p)) / 2
        return front(arm=k, lift=round(k), mouth=0.6 * k,
                     eyes_closed=k > 0.55)
    numbered('stretch', stretch)

    # ---- call: the low "hoo~" hoot, mouth opens and closes -------------------
    def call(i, p):
        k = (1 - math.cos(p)) / 2
        return front(mouth=0.15 + 0.85 * k, lift=1 if k > 0.6 else 0)
    numbered('call', call)

    # ---- roll: rotate the same sprite (pixel-art tumble) ---------------------
    def roll(i, p):
        base = front(eyes_closed=True, mouth=0.25)
        angle = -p * 180 / math.pi
        r = base.rotate(angle, resample=Image.NEAREST, expand=False)
        b = r.getbbox()
        if b:
            dx = (G - (b[2] - b[0])) // 2 - b[0]
            dy = 58 - b[3]  # keep the tumble on the shared ground line
            out = blank()
            out.paste(r, (dx, dy))
            return out
        return r
    numbered('roll', roll)

    # ---- acorn: the bond-unlocked "collect an acorn" clip --------------------
    def acorn(i, p):
        k = (i - 1) / 8
        img = front(arm=0.45, mouth=0.35 if k > 0.7 else 0.0,
                    sparkles=2 if k > 0.8 else 0)
        d = ImageDraw.Draw(img)
        cx = round(9 + 21 * k)
        cy = round(47 - 11 * k)
        draw_acorn(d, cx, cy)
        return img
    numbered('acorn', acorn)

    # ---- expressions: unlocked by interaction time ---------------------------
    save(front(tears=1, blush=1), 'expressions/tearful.png')
    save(front(tears=2, eyes_closed=True), 'expressions/tearful-2.png')
    save(front(blush=1, sparkles=2, pupil=(0, -1)), 'expressions/tearful-3.png')
    save(front(tears=2, blush=1, sparkles=1), 'expressions/tearful-4.png')

    # ---- showcase main image (transparent, like the original) -----------------
    hero = front(pupil=(0, 0), blush=1).resize((G * 21, G * 21), Image.NEAREST)
    hero = hero.crop((3, 3, 1257, 1257)).resize((1254, 1254), Image.NEAREST)
    hero.save(os.path.join(ROOT, '主图.png'))

    print('generated: 9 walk + 9 stretch + 9 call + 9 roll + 9 acorn + '
          '9 eyes + 4 expressions + 主图.png')


if __name__ == '__main__':
    main()
