"""Camadas de fundo L1–L3 do Castrum Sancti Michaelis.

Cada camada é uma imagem larga o bastante para cobrir toda a extensão da
câmera (x de 240 a 1200, zoom 1x) na sua velocidade de parallax. O Parallax2D
mostra a coordenada local 0 na borda esquerda da tela com a câmera inicial, então:
    largura = 960 * scroll + 480 (+ margens), origem x0 = -margem.
As origens ficam em LAYERS e são usadas na cena (scripts não leem isso).

  L1 céu + mar distante + sol    scroll 0.05
  L2 horizonte: ilhas, montes, barcos  scroll 0.15
  L3 paisagem distante: promontório, cidade, aqueduto, colinas  scroll 0.35
  L3 névoa marítima (faixa semitransparente)

Perspectiva atmosférica: quanto mais longe, menos contraste e saturação.
Sol baixo a oeste (esquerda), horizonte em y = 150.
Execute: python3 tools/environment/backgrounds.py
"""

import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.draw import bands, ellipse_mask, line, pick, poly, rect, rng  # noqa: E402
from lib.palette import rgba  # noqa: E402
from lib.sprite import ROOT, R, Canvas  # noqa: E402

H = 270
HORIZON = 150
MARGIN = 8


def layer_geom(scroll: float) -> tuple[int, int]:
    w = math.ceil(960 * scroll + 480) + 2 * MARGIN
    return w, -MARGIN


LAYERS = {name: layer_geom(s) for name, s in
          {"l1": 0.05, "l2": 0.15, "l3": 0.35, "l4": 0.70, "l6": 1.15}.items()}

MAR = [R("mar", i) for i in range(7)]
SUN_X = 130          # em coordenadas da imagem L1


def save(cv: Canvas, rel: str) -> None:
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    cv.to_image().save(out)
    print("ok:", rel, f"{cv.w}x{cv.h}")


# ------------------------------------------------------------------ L1
def cloud(cv: Canvas, blobs: list[tuple[float, float, float, float]], sun_x: int) -> None:
    """Nuvem volumétrica: corpo azul-acinzentado, topo frio e base iluminada
    pelo sol baixo (dourada perto do sol e mais neutra longe dele)."""
    mask = set()
    for b in blobs:
        mask |= ellipse_mask(*b)
    top = min(y for _, y in mask)
    bottom = max(y for _, y in mask)
    for (x, y) in mask:
        if not (0 <= x < cv.w and 0 <= y < HORIZON):
            continue
        below1 = (x, y + 1) not in mask
        below2 = (x, y + 2) not in mask
        above = (x, y - 1) not in mask
        near = max(0.0, 1 - abs(x - sun_x) / 260)          # proximidade do sol
        k = (y - top) / max(1, bottom - top)                # 0 topo, 1 base
        if below1:
            c = R("ouro", 3) if near > 0.55 else R("pedra", 6) if near > 0.2 else MAR[5]
        elif below2:
            c = R("pedra", 5) if near > 0.45 else MAR[5]
        elif above:
            c = MAR[5] if k < 0.5 else MAR[4]
        else:
            c = pick(MAR[3], MAR[4], 0.25 + 0.6 * k, x, y)
        cv.set(x, y, c)


def l1() -> None:
    w, _ = LAYERS["l1"]
    cv = Canvas(w, H)
    bands(cv, [(0, MAR[3]), (40, MAR[4]), (80, MAR[5]), (108, MAR[6]),
               (128, R("pedra", 6)), (140, R("ouro", 3))], HORIZON, blend=6)
    # brilho do sol: anéis em degraus, só acima do horizonte (sol meio afundado)
    for r, c in [(30, R("ouro", 3)), (19, R("fogo", 3)), (11, R("fogo", 4))]:
        for (x, y) in ellipse_mask(SUN_X, HORIZON - 3, r * 1.6, r * 0.8):
            if y < HORIZON:
                d = math.hypot((x - SUN_X) / 1.6, (y - HORIZON + 3) / 0.8)
                cv.set(x, y, pick(cv.get(x, y), c, min(1, (r - d) / 4 + 0.15), x, y))
    for (x, y) in ellipse_mask(SUN_X, HORIZON - 1, 7, 6):
        if y < HORIZON:
            cv.set(x, y, R("fogo", 4))
    # bancos de nuvens alongadas (estratocúmulos de fim de tarde)
    g = rng(11)
    for cx, cy, length in [(60, 112, 70), (210, 92, 110), (380, 70, 90), (470, 104, 60),
                           (150, 40, 80), (330, 30, 120), (520, 48, 50), (95, 128, 40)]:
        blobs = []
        for i in range(7):
            bx = cx + (i - 3) * length / 7 + g.uniform(-4, 4)
            blobs.append((bx, cy + g.uniform(-3, 2), length / 7 + g.uniform(2, 7), g.uniform(3, 6)))
        cloud(cv, blobs, SUN_X)
    # mar distante
    bands(cv, [(HORIZON, MAR[5]), (158, MAR[4]), (176, MAR[3]), (205, MAR[2]), (240, MAR[1])],
          H, blend=4)
    for x in range(w):
        cv.set(x, HORIZON, R("pedra", 6))
    # reflexo do sol: coluna de brilhos que se abre para baixo
    g = rng(7)
    for y in range(HORIZON + 1, H, 2):
        k = (y - HORIZON) / (H - HORIZON)
        spread = 8 + 60 * k
        for _ in range(int(3 + 10 * (1 - k))):
            x = round(SUN_X + g.gauss(0, spread / 2))
            ln = g.randint(2, 4 + int(6 * (1 - k)))
            c = R("fogo", 3) if abs(x - SUN_X) < spread * 0.4 and k < 0.5 else R("ouro", 3) if k < 0.6 else MAR[5]
            for i in range(ln):
                cv.set(x + i, y, c)
    # ondulação distante: tracinhos claros esparsos fora da coluna do sol
    for y in range(HORIZON + 3, H, 3):
        for _ in range(int(w / 40)):
            x = g.randrange(w)
            if abs(x - SUN_X) > 40:
                for i in range(g.randint(2, 5)):
                    cv.set(x + i, y, MAR[4] if y > 190 else MAR[6])
    save(cv, "assets/backgrounds/l1_ceu_mar.png")


# ------------------------------------------------------------------ L2
def l2() -> None:
    w, x0 = LAYERS["l2"]
    cv = Canvas(w, H)
    # cordilheira costeira distante, à direita (luz nas encostas voltadas para oeste)
    g = rng(21)
    ridge = []
    y = HORIZON - 4
    for x in range(180, w):
        y += g.choice([-1, 0, 0, 0, 1]) if x % 3 == 0 else 0
        y = max(HORIZON - 30, min(HORIZON - 3, y + (1 if x > w - 60 and x % 4 == 0 else 0)))
        ridge.append((x, y))
    for i, (x, top) in enumerate(ridge):
        rising = i > 0 and top < ridge[i - 1][1]
        for yy in range(top, HORIZON):
            c = MAR[5]
            if yy == top:
                c = MAR[6] if rising else MAR[5]
            elif yy > HORIZON - 4:
                c = pick(MAR[5], MAR[6], 0.4, x, yy)        # névoa no pé do monte
            cv.set(x, yy, c)
    # ilhas baixas
    for ix, iw, ih in [(70, 34, 6), (150, 20, 9), (420, 26, 5)]:
        pts = [(ix, HORIZON), (ix + iw * 0.3, HORIZON - ih), (ix + iw * 0.7, HORIZON - ih + 2), (ix + iw, HORIZON)]
        poly(cv, pts, lambda x, y: MAR[6] if x < ix + iw * 0.35 else MAR[5])
    # barcos pequenos de vela latina
    for bx, by in [(110, 154), (300, 157), (530, 153)]:
        rect(cv, bx, by, 6, 1, MAR[2])
        rect(cv, bx + 1, by + 1, 4, 1, MAR[2])
        line(cv, bx + 3, by - 1, bx + 3, by - 6, MAR[2])
        poly(cv, [(bx + 4, by - 1), (bx + 4, by - 7), (bx + 8, by - 1)], R("pedra", 5))
    save(cv, "assets/backgrounds/l2_horizonte.png")


# ------------------------------------------------------------------ L3
STONE_LIT, STONE_MID, STONE_SH = R("mar", 6), R("mar", 5), R("mar", 4)
WALL_LIT = R("mar", 6)


def l3() -> None:
    w, x0 = LAYERS["l3"]
    cv = Canvas(w, H)
    g = rng(31)
    base = 214
    # orla baixa contínua
    rect(cv, 0, base - 3, w, 15, lambda x, y: pick(STONE_SH, MAR[3], (y - base + 3) / 15, x, y))

    # promontório: face íngreme voltada para o sol (oeste) e encosta suave a leste
    prom = [(300, base), (306, 178), (311, 160), (309, 150), (316, 140), (320, 128),
            (327, 126), (331, 121), (345, 119), (356, 121), (370, 119), (384, 123),
            (396, 128), (404, 136), (416, 142), (428, 152), (436, 158), (450, 170),
            (462, 184), (476, 196), (490, base)]
    # massa em formas chapadas: face oeste clara, corpo médio, encosta leste em sombra
    painted = poly(cv, prom, STONE_MID)
    rows = {}
    for (x, y) in painted:
        rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        lo, hi = min(xs), max(xs)
        for x in xs:
            if x - lo < 3 + (y % 11 < 6) * 2:
                cv.set(x, y, STONE_LIT)
            elif hi - x < (hi - lo) * 0.38:
                cv.set(x, y, STONE_SH)
    for (x, y) in painted:                                  # aresta superior iluminada
        if (x, y - 1) not in painted:
            cv.set(x, y, STONE_LIT)
    gl = rng(9)
    for _ in range(14):                                     # saliências: luz em cima, sombra embaixo
        y = gl.randint(132, 205)
        xs = rows.get(y)
        if not xs:
            continue
        lo, hi = min(xs), max(xs)
        x = gl.randint(lo + 2, max(lo + 3, lo + (hi - lo) // 2))
        for i in range(gl.randint(4, 12)):
            if (x + i, y) in painted and (x + i, y + 1) in painted:
                cv.set(x + i, y, STONE_LIT)
                cv.set(x + i, y + 1, STONE_SH)
    # fortim com ameias e torre
    rect(cv, 330, 108, 28, 12, STONE_MID); rect(cv, 330, 108, 2, 12, STONE_LIT)
    rect(cv, 350, 108, 8, 12, STONE_SH)
    for mx in range(330, 358, 4):
        rect(cv, mx, 106, 2, 2, STONE_MID)
    rect(cv, 338, 98, 9, 10, STONE_MID); rect(cv, 338, 98, 2, 10, STONE_LIT)
    for mx in range(338, 347, 3):
        rect(cv, mx, 96, 2, 2, STONE_MID)
    cv.set(342, 112, MAR[3]); cv.set(336, 113, MAR[3])
    rect(cv, 368, 100, 6, 20, STONE_MID); rect(cv, 368, 100, 2, 20, STONE_LIT)   # farol
    rect(cv, 367, 97, 8, 3, STONE_SH)
    cv.set(370, 98, R("fogo", 2)); cv.set(371, 98, R("fogo", 2))

    # cidade numa colina: casas baixas acompanhando o terreno
    hill = lambda x: base - 36 * math.exp(-((x - 580) / 70) ** 2)
    poly(cv, [(470, base)] + [(x, hill(x)) for x in range(470, 711, 6)] + [(710, base)],
         lambda x, y: pick(STONE_SH, MAR[3], 0.35, x, y))
    hx = 478
    while hx < 700:
        bw = g.randint(6, 11)
        ground = round(hill(hx + bw / 2)) + 3
        bh = g.randint(6, 13)
        top = ground - bh
        rect(cv, hx, top, bw, bh, lambda x, y: WALL_LIT if x < hx + 2 else STONE_LIT if x < hx + bw - 2 else STONE_MID)
        if g.random() < 0.75:
            poly(cv, [(hx - 1, top), (hx + bw / 2, top - 3), (hx + bw + 1, top)],
                 lambda x, y: R("terracota", 1) if x < hx + bw / 2 else R("pedra", 2))
        if bw > 7:
            cv.set(hx + bw // 2, top + bh // 2, MAR[3])
        hx += bw - g.randint(1, 3)
    for cx, r in [(560, 7), (602, 9), (650, 5)]:          # igrejas com cúpula
        ground = round(hill(cx)) + 2
        cy = ground - 12
        rect(cv, cx - r - 1, cy, 2 * r + 2, ground - cy, lambda x, y: WALL_LIT if x < cx - r + 2 else STONE_LIT)
        for (x, y) in ellipse_mask(cx, cy, r * 0.8, r * 0.85):
            if y <= cy:
                cv.set(x, y, WALL_LIT if x < cx - 1 else STONE_LIT)
        tip = cy - round(r * 0.85) - 1
        cv.set(cx, tip, R("ouro", 2)); cv.set(cx, tip - 1, R("ouro", 2)); cv.set(cx - 1, tip - 1, R("ouro", 1))
    for sx in (530, 620, 668):                               # fumaça (animada na etapa 6)
        sy = round(hill(sx)) - 8
        for k in range(14):
            x = round(sx + math.sin(k * 0.5) * 1.2 + k * 0.5)
            cv.set(x, sy - k, MAR[6] if k < 7 else MAR[5])

    # aqueduto romano descendo das colinas
    ax0, ax1, ay = 690, 832, 182
    rect(cv, ax0, ay - 2, ax1 - ax0, 2, STONE_LIT)
    rect(cv, ax0, ay, ax1 - ax0, 4, STONE_MID)
    for px in range(ax0, ax1, 14):
        rect(cv, px, ay + 4, 4, base - ay - 4, STONE_MID)
        rect(cv, px, ay + 4, 1, base - ay - 4, STONE_LIT)
        for xx in range(px + 4, px + 14):
            for yy in range(ay + 4, ay + 9):
                if (xx - px - 9) ** 2 + (yy - ay - 9) ** 2 > 22:
                    cv.set(xx, yy, STONE_MID)
    # colinas e torre ao fundo, à direita
    poly(cv, [(720, base), (760, 176), (800, 168), (w, 176), (w, base)],
         lambda x, y: pick(STONE_SH, STONE_MID, 0.25, x, y))
    rect(cv, 790, 146, 9, 24, STONE_MID); rect(cv, 790, 146, 2, 24, STONE_LIT)
    for mx in range(790, 799, 4):
        rect(cv, mx, 143, 2, 3, STONE_MID)
    save(cv, "assets/backgrounds/l3_paisagem.png")


def mist() -> None:
    """Névoa marítima: faixa semitransparente em degraus de alfa (sem blur)."""
    w, _ = LAYERS["l3"]
    img = Image.new("RGBA", (w, 30), (0, 0, 0, 0))
    col = rgba(MAR[6])
    for y in range(30):
        core = 1 - abs(y - 15) / 15
        for x in range(w):
            wobble = math.sin(x * 0.03 + y * 0.2) * 0.25
            a = core + wobble
            alpha = 70 if a > 0.7 else 42 if a > 0.4 else 20 if a > 0.15 else 0
            if alpha:
                img.putpixel((x, y), (*col[:3], alpha))
    out = ROOT / "assets/backgrounds/l3_nevoa.png"
    img.save(out)
    print("ok: assets/backgrounds/l3_nevoa.png")


if __name__ == "__main__":
    l1(); l2(); l3(); mist()
    print("origens x0:", {k: v[1] for k, v in LAYERS.items()})
