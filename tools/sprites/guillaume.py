"""GUILLAUME: cavaleiro normando, 46 px. Idle de 6 frames, 6 FPS.

Silhueta da Tapeçaria de Bayeux: elmo cônico com nasal largo, hauberk até
os joelhos, escudo de pipa e pernas com faixas cruzadas. Postura relaxada
e agressiva: peso na perna de trás, espada apoiada no ombro.
Desenhado virado para a direita e espelhado (olha para a esquerda, para o cais).

Saída: assets/characters/guillaume/guillaume_idle.png (6 frames de 40x52).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.sprite import R, Canvas, save_sheet  # noqa: E402

W, H = 40, 52
BX, BY = 8, 5          # pés na linha 50
FRAMES = 6
BREATH = [0, 0, 1, 1, 1, 0]
SWAY = [0, 0, 0, 1, 1, 0]   # a espada no ombro balança 1 px com atraso

L = {
    "k": R("metal", 1), "n": R("metal", 2), "o": R("metal", 3),
    "p": R("metal", 4), "q": R("metal", 5),
    "e": R("pele", 0), "f": R("pele", 1), "F": R("pele", 2),
    "b": R("terracota", 0), "c": R("terracota", 1), "d": R("terracota", 2),
    "y": R("pedra", 2), "Y": R("pedra", 3), "Z": R("pedra", 4), "W": R("pedra", 5),
    "i": R("mar", 3), "I": R("mar", 4), "M": R("mar", 5), "j": R("mar", 2),
    "g": R("ouro", 1), "G": R("ouro", 2),
    "m": lambda i, j, row: mail(i, j, row),
    "l": lambda i, j, row: wraps(i, j, row),
}


def _extent(row: str, ch: str) -> tuple[int, int]:
    return row.index(ch), row.rindex(ch)


def mail(i: int, j: int, row: str) -> str:
    """Malha: base média, anéis escuros em fileiras alternadas,
    volume com luz à esquerda e sombra à direita."""
    lo, hi = _extent(row, "m")
    if i == lo:
        return "p"
    if i >= hi - 1:
        return "k" if i == hi else "n"
    if j % 2 == 0 and (i + j // 2) % 3 == 0:
        return "n"
    return "p" if i == lo + 1 and j % 2 else "o"


def wraps(i: int, j: int, row: str) -> str:
    """Faixas cruzadas nas pernas (Bayeux)."""
    lo, _ = _extent(row, "l")
    if (i + j) % 4 == 0:
        return "Z" if i == lo else "Y"
    return "Y" if i == lo else "y"

# Cabeça e tronco (linhas 0–25). Hauberk de malha: xadrez n/o, luz p à esquerda.
UPPER = """
...........kn...........
..........npok..........
.........noppok.........
.........npqpok.........
........nopqponk........
........nooppnnk........
........konnnnkk........
.......mmmnoeFok........
.......mmoeffFok........
.......mmmnfefk.........
.......mmmmnek..........
......mmmmmmmmm.........
.....mmmmmmmmmmm........
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
.....mmmmmmmmmmmm.......
.....mmmmmmmmmmmm.......
.....bcbcbcbcbbk........
.....mmmmmmmmmmm........
.....mmmmmmmmmmmm.......
....mmmmmmmmmmmmm.......
....mmmmmmmmmmmmmm......
"""

# Saia do hauberk aberta na frente, túnica natural, pernas com faixas cruzadas.
LOWER = """
....mmmmmmm.mmmmm.......
...mmmmmmmm.mmmmmm......
...mmmmmmm..mmmmmm......
...mmmmmmm...mmmmm......
...ZWZWZWZ...WZWZY......
....llll.......llll.....
....llll.......llll.....
....llll.......llll.....
....llll........llll....
....llll........llll....
....llll........llll....
....llll........llll....
....llll........llll....
....llll........llll....
....llll.........llll...
....cbcb.........cbcb...
...dccbb.........dccbbb.
...bbbbb.........bbbbbbb
"""


def kite_shield() -> list[str]:
    """Escudo de pipa 11x22: topo arredondado, ponta embaixo, azul-acinzentado."""
    w, h = 11, 22
    rows = []
    for y in range(h):
        if y < 4:  # topo arredondado
            half = 5.5 * math.sqrt(1 - ((3.6 - y) / 4) ** 2)
        else:      # afunila até a ponta
            half = 5.5 * (1 - ((y - 4) / (h - 4)) ** 1.6)
        row = ""
        for x in range(w):
            dx = x + 0.5 - 5.5
            if abs(dx) > half:
                row += "."
            elif abs(dx) > half - 1.1:
                row += "c" if dx < 0 else "b"
            elif abs(dx) < 0.6 and y > 2:
                row += "G" if y < 9 else "g"     # faixa vertical ocre
            elif (x + y) % 5 == 0 and abs(dx) > half - 2.2:
                row += "q"                       # rebites junto à borda
            else:
                shade = dx * 0.7 + y * 0.12
                row += "M" if shade < -2.4 else "I" if shade < 0.6 else "i" if shade < 2.4 else "j"
        rows.append(row)
    # bossa
    rows[8] = rows[8][:5] + "q" + rows[8][6:]
    rows[9] = rows[9][:4] + "pqo" + rows[9][7:]
    return rows


def line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, cols: tuple[str, str]) -> None:
    """Lâmina de 2 px: cor clara no lado esquerdo/de cima."""
    n = max(abs(x1 - x0), abs(y1 - y0))
    for s in range(n + 1):
        x = round(x0 + (x1 - x0) * s / n)
        y = round(y0 + (y1 - y0) * s / n)
        cv.set(x, y, L[cols[0]])
        cv.set(x + 1, y, L[cols[1]])


def frame(i: int) -> Canvas:
    b, sw = BREATH[i], SWAY[i]
    cv = Canvas(W, H)
    # espada no ombro (atrás da cabeça): mão em (15,13), ponta para trás e para cima
    hx, hy = BX + 15, BY + 13 + b
    line(cv, hx - 1, hy - 2, BX + 2, BY - 3 + b + sw, ("q", "o"))
    cv.set(hx - 3, hy - 1, L["G"]); cv.set(hx - 2, hy, L["G"]); cv.set(hx, hy - 3, L["g"])
    cv.set(hx + 1, hy + 1, L["g"])                      # pomo
    cv.stamp(LOWER, L, BX, BY + 28)
    cv.stamp(UPPER, L, BX, BY + b)
    # mão direita segurando o cabo sobre o ombro
    cv.set(hx, hy, L["d"]); cv.set(hx + 1, hy, L["c"]); cv.set(hx, hy + 1, L["c"])
    cv.stamp(kite_shield(), L, BX + 11, BY + 15 + b)
    cv.rim_light(strength=1, y_max=BY + 30)
    cv.outline()
    # espelha: olha para a esquerda
    for row in cv.px:
        row.reverse()
    return cv


if __name__ == "__main__":
    out = save_sheet([frame(i) for i in range(FRAMES)], "assets/characters/guillaume/guillaume_idle")
    print("ok:", out)
