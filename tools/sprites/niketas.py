"""NIKETAS: oficial romano-bizantino, 44 px. Idle de 8 frames, 8 FPS.

Camadas (de trás para frente): manto, pernas e saia, tronco e cabeça,
escudo, espada. O tronco "respira" (afunda 1 px) e o manto ondula com
um ciclo próprio.

Saída: assets/characters/niketas/niketas_idle.png (8 frames de 44x48).
Execute: python3 tools/sprites/niketas.py
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.sprite import R, Canvas, save_sheet  # noqa: E402

W, H = 44, 48
BX, BY = 14, 3          # origem do corpo no canvas (pés na linha 46)
FRAMES = 8
BREATH = [0, 0, 0, 1, 1, 1, 1, 0]

L = {
    "z": R("pedra", 0),
    "k": R("metal", 1), "n": R("metal", 2), "o": R("metal", 3),
    "p": R("metal", 4), "q": R("metal", 5),
    "g": R("ouro", 1), "G": R("ouro", 2), "H": R("ouro", 3),
    "s": R("imperial", 2), "t": R("imperial", 3), "u": R("imperial", 4), "v": R("imperial", 5),
    "w": R("purpura", 1), "x": R("purpura", 2),
    "b": R("terracota", 0), "c": R("terracota", 1), "d": R("terracota", 2),
    "i": R("mar", 3), "J": R("mar", 2), "j": R("mar", 1),
    "e": R("pele", 0), "f": R("pele", 1), "F": R("pele", 2),
}

# Tronco e cabeça (linhas 0–23). Encarado para a direita; sol à esquerda.
UPPER = """
..........n.............
.........pn.............
.........qon............
........pqonk...........
........qpoonk..........
.......gHGGGgk..........
.......nooefok..........
.......npoeFok..........
.......noofeek..........
.......nonoonk..........
......knponook..........
.....kqponoHnok.........
.....qpopopopok.........
....kononononnk.........
....qopopopopok.........
....onononononk.........
....popopopopok.........
....onononononk.........
....popopopopok.........
....onononononk.........
.....popopopok..........
.....gGGHGGggk..........
.....cdcdcdcc...........
.....cbcbcbcb...........
"""

# Saia da túnica e pernas (linhas 24–43).
LOWER = """
.....xwxwxwxw...........
.....xwxwxwxww..........
.....xxwxxwxww..........
.....xxwxxwxxw..........
....xxxwxxwxxww.........
....xxwwxxwwxww.........
....wwwwwwwwwww.........
.....iJj...iJj..........
.....iJj...iJj..........
.....iJj...iJJj.........
.....iJj...iJj..........
.....iJj...iJj..........
.....bcb...bcb..........
.....dcb...dcb..........
.....dcb...dcb..........
.....dcb...dcbb.........
.....dccb..dccbb........
....bdccb..bdcccb.......
....bccbb..bccccbb......
....bbbbb..bbbbbbb......
"""

# Espada (spathion) na mão direita, ponta apoiada à frente.
SWORD = """
..g...
.Gg...
cdcc..
.HGGg.
..qo..
..qo..
..qo..
...qo.
...qo.
...qo.
...qo.
...qo.
....qo
....qo
....qo
....qo
....qo
.....o
"""


def shield() -> list[str]:
    """Escudo redondo de 14 px pendurado no braço, cruz dourada."""
    d = 14
    r = d / 2
    rows = []
    for y in range(d):
        row = ""
        for x in range(d):
            dx, dy = x + 0.5 - r, y + 0.5 - r
            dist = math.hypot(dx, dy)
            if dist > r:
                row += "."
            elif dist > r - 1.2:  # aro de bronze: claro em cima à esquerda
                row += "G" if dx + dy < -2 else ("g" if dx + dy < 4 else "b")
            elif abs(dx) < 1 or abs(dy + 1) < 1:  # cruz (braço horizontal acima do centro)
                row += "H" if dx < 0 and dy < 0 else ("G" if dx + dy < 3 else "g")
            else:  # campo bordô com luz da esquerda
                shade = dx * 0.6 + dy * 0.4
                row += "v" if shade < -3.2 else "u" if shade < -0.5 else "t" if shade < 2.2 else "s"
        rows.append(row)
    # bossa central
    c = d // 2
    rows[c - 1] = rows[c - 1][: c - 1] + "Hg" + rows[c - 1][c + 1:]
    return rows


def cape(t: float) -> list[tuple[int, int, str]]:
    """Manto bordô: preso nos ombros, ondulando para trás (esquerda)."""
    pts = []
    top, bottom = 10, 37
    for y in range(top, bottom + 1):
        k = (y - top) / (bottom - top)           # 0 no ombro, 1 na barra
        wave = math.sin(t - k * 4.2) * (0.5 + 2.2 * k)
        right = 9 if y < 21 else 8                # some atrás do corpo
        left = round(6 - (2 + 9 * k ** 1.15) - wave)
        hem = bottom - round((math.sin(t * 1.0 + left * 0.6) + 1) * 1.2 * k)
        if y > hem:
            continue
        for x in range(left, right + 1):
            fold = math.sin((x - left) * 1.1 - t * 0.8 + k * 2.0)
            edge = x - left
            if edge == 0:
                c = "u"
            elif fold > 0.45:
                c = "t"
            elif fold < -0.55:
                c = "s"
            else:
                c = "t" if edge < 3 else "s" if x > right - 2 else "t"
            if y >= hem - 0 and k > 0.9:
                c = "s"
            pts.append((x, y, c))
    return pts


def frame(i: int) -> Canvas:
    t = 2 * math.pi * i / FRAMES
    b = BREATH[i]
    cv = Canvas(W, H)
    for x, y, c in cape(t):
        cv.set(BX + x, BY + y + b, L[c])
    cv.stamp(LOWER, L, BX, BY + 24)
    cv.stamp(UPPER, L, BX, BY + b)
    cv.stamp(shield(), L, BX + 1, BY + 15 + b)
    cv.stamp(SWORD, L, BX + 13, BY + 19 + b)
    cv.rim_light(strength=1, y_max=BY + 31)
    cv.outline()
    return cv


if __name__ == "__main__":
    out = save_sheet([frame(i) for i in range(FRAMES)], "assets/characters/niketas/niketas_idle")
    print("ok:", out)
