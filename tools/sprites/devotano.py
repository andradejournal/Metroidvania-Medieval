"""DEVOTANO PENITENTE: ascetismo corrompido. ~38 px curvado. Idle inquieto, 8 frames, 8 FPS.

Corpo magro, saco de pano grosseiro, capuz sobre o rosto, cordas na cintura,
correntes, pés descalços e um pequeno flagelo. O idle respira pesado e tem um
tique de cabeça: a inquietação está no ritmo irregular, não em exagero.
Desenhado virado para a direita e espelhado (olha para a esquerda).

Saída: assets/enemies/devotanos/devotano_idle.png (8 frames de 32x42).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.sprite import R, Canvas, save_sheet  # noqa: E402

W, H = 32, 42
BX, BY = 4, 2           # pés na linha 39
FRAMES = 8
BREATH = [0, 0, 1, 1, 1, 0, 0, 0]
TWITCH = [0, 0, 0, 0, 0, 1, 0, 0]   # tique do capuz, 1 frame só

L = {
    "z": R("pedra", 0), "x": R("pedra", 1), "y": R("pedra", 2), "Y": R("pedra", 3),
    "Z": R("pedra", 4), "W": R("pedra", 5),
    "e": R("pele", 1), "f": R("pele", 2), "F": R("pele", 3),
    "r": R("terracota", 0), "R": R("terracota", 1),
    "n": R("metal", 2), "o": R("metal", 3), "p": R("metal", 4),
    "b": R("pedra", 2),
}

HOOD = """
..........xx............
.........xYZyx..........
.........yZWZYyx........
..........yZWZYyyx......
..........yZZYyzzzx.....
..........yZYYyzzzzx....
...........yYYyzzefx....
...........yYyyxzzx.....
"""

TORSO = """
......xyZZYYyyyx........
.....yZWZYYYyyyx........
....yZWZYYYYyyyx........
....yZZYYYYyyyx.........
....yZYYYYyyyyx.........
.....yZYYYyyyyx.........
.....yZYYYyyyx..........
.....yZYYyyyyx..........
......yZYyyyyx..........
......rRrRrRrr..........
......yZYyyyyx..........
"""

LOWER = """
......yZYYyyyyx.........
......yZYYyyyyyx........
.....yZYYyyyyyyx........
.....yZYYyyyyyyx........
.....yZYYyyxyyyyx.......
.....yZYyyxxyyyyx.......
.....yZYyyx.xyyyyx......
.....yZyyx...xyyyx......
.....yxyx.....xyxyx.....
......Ff.......Ff.......
......Ff.......Ff.......
......Ff........Ff......
......Ff........Ff......
......Ff........Ff......
......Ff.........Ff.....
......Ff.........Ff.....
.....FFff........FFf....
.....ffff........fffff..
"""


def arm(cv: Canvas, x: int, y: int) -> None:
    """Braço magro pendendo para a frente: manga e antebraço ossudo."""
    for k, (dx, c) in enumerate([(0, "y"), (0, "y"), (1, "y"), (1, "f"), (2, "F"), (2, "f"), (3, "f")]):
        cv.set(x + dx, y + k, L[c])
    cv.set(x + 3, y + 7, L["e"]); cv.set(x + 4, y + 7, L["f"])   # mão


def chain(cv: Canvas, x: int, y: int, length: int, sway: int = 0) -> None:
    """Corrente pendente: elos alternados claro/escuro."""
    for k in range(length):
        dx = round(sway * k / max(1, length - 1))
        cv.set(x + dx, y + k, L["o" if k % 2 == 0 else "n"])
        if k % 2 == 0:
            cv.set(x + dx - 1, y + k, L["n"])


def flagellum(cv: Canvas, hx: int, hy: int, t: float) -> None:
    """Cabo de madeira de 4 px saindo da mão para a frente e três cordas
    escuras com nós, pendendo fora da silhueta do corpo e balançando."""
    for k in range(4):
        cv.set(hx + k, hy - k // 2, L["R" if k < 3 else "r"])
    tx, ty = hx + 4, hy - 1
    for c in range(3):
        for k in range(8 - c):
            sway = math.sin(t + c * 1.1 - k * 0.3) * (k / 7) * 1.5
            x = round(tx + c * 0.7 + sway)
            cv.set(x, ty + 1 + k, L["r" if k in (3, 6) else "x"])


def frame(i: int) -> Canvas:
    t = 2 * math.pi * i / FRAMES
    b, tw = BREATH[i], TWITCH[i]
    cv = Canvas(W, H)
    chain(cv, BX + 7, BY + 19, 10, sway=round(math.sin(t) * 1))   # corrente da cintura, atrás
    cv.stamp(LOWER, L, BX, BY + 19)
    cv.stamp(TORSO, L, BX, BY + 8 + b)
    cv.stamp(HOOD, L, BX + tw, BY + b)
    arm(cv, BX + 13, BY + 10 + b)
    chain(cv, BX + 11, BY + 18 + b, 7, sway=round(math.sin(t + 1.5)))  # corrente da frente
    flagellum(cv, BX + 17, BY + 17 + b, t)
    cv.rim_light(strength=1, y_max=BY + 28)
    cv.outline()
    for row in cv.px:
        row.reverse()
    return cv


if __name__ == "__main__":
    out = save_sheet([frame(i) for i in range(FRAMES)], "assets/enemies/devotanos/devotano_idle")
    print("ok:", out)
