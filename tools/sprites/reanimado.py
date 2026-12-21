"""SOLDADO IMPERIAL REANIMADO: ~42 px, inclinado. Idle de 8 frames, 6 FPS.

Cadáver de um soldado bizantino movido por uma entidade demoníaca. O idle
não respira: o corpo oscila e tem espasmos de cabeça e braço. Não há olhos
brilhantes nem fogo; o horror está na postura e na pele cinzenta.
Armadura lamelar com placas faltando, elmo sem a ponta, túnica bordô
desbotada e rasgada, espada arrastada no chão.
Desenhado virado para a direita e espelhado (olha para a esquerda).

Saída: assets/enemies/reanimated/reanimated_idle.png (8 frames de 40x46)
       assets/environment/props/shield_fallen.png (escudo abandonado)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.sprite import R, Canvas, lamellar, save_sheet  # noqa: E402

W, H = 40, 46
BX, BY = 14, 3          # pés na linha 43
FRAMES = 8
LURCH = [0, 0, 0, 1, 1, 1, 0, 0]       # oscilação do tronco
HEAD_JERK = [0, 0, 0, 0, 0, 0, 1, 0]   # espasmo de cabeça
ARM_TWITCH = [0, 1, 0, 0, 0, 0, 0, 0]  # espasmo do braço

L = {
    "z": R("pedra", 0),
    "k": R("metal", 1), "n": R("metal", 2), "o": R("metal", 3),
    "p": R("metal", 4), "q": R("metal", 5),
    "g": R("ouro", 0), "G": R("ouro", 1),
    "a": R("pele_morta", 1), "A": R("pele_morta", 2), "B": R("pele_morta", 3),
    "s": R("imperial", 1), "t": R("imperial", 2),
    "b": R("terracota", 0), "c": R("terracota", 1),
    "j": R("mar", 1), "J": R("mar", 2),
    "L": lamellar,
}

# elmo sem ponta, faixa corroída, rosto cinzento (o olho é só uma cavidade)
HEAD = """
...n.o...
..nopnk..
.nopoonk.
.gGgggnk.
.nAaAzak.
.kABaaak.
..aAzaa..
..kaaak..
..nono...
.knonk...
"""

TORSO = """
......kpononk...........
.....LLLLLLLk...........
....LLLLzLLLLk..........
....LLLLaaLLLk..........
....LLLLzzLLLk..........
....LLLLLLLzLk..........
....LLLLLLzzLk..........
....LLLLLLLLLk..........
....LLzzLLLLLk..........
.....LLzaLLLk...........
.....bcbbzcbb...........
.....sttsttst...........
.....stts.tst...........
"""

LOWER = """
.....sttst.stt..........
.....sttst..tts.........
.....stt.t..tts.........
.....st.....t.s.........
.....aAa....aAa.........
.....jJj....jJj.........
.....jJj....jJjj........
.....jJj.....jJj........
.....jJa.....jJj........
.....jJj.....jJj........
.....bcb.....bcb........
.....bcb.....bcb........
.....bcb.....bcbb.......
.....bcb......bcb.......
.....bcbb.....bccb......
....bccb......bcccb.....
....bbbbb.....bbbbbb....
"""

SHIELD_FALLEN = """
.....kkknnnnkk.....
...knsstttttssnk...
.knssttGGGGttssssnk
knssstttGGtttsssssk
.kkssssssssssssskk.
...kkkkkkkkkkkkk...
"""


def blade(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    n = max(abs(x1 - x0), abs(y1 - y0))
    for s in range(n + 1):
        x = round(x0 + (x1 - x0) * s / n)
        y = round(y0 + (y1 - y0) * s / n)
        cv.set(x, y, L["p"])
        cv.set(x, y + 1, L["n"])


def frame(i: int) -> Canvas:
    lx, hj, at = LURCH[i], HEAD_JERK[i], ARM_TWITCH[i]
    cv = Canvas(W, H)
    # espada arrastada: da mão (frente-baixo) até a ponta no chão atrás
    hx, hy = BX + 4 + lx, BY + 25 + at
    blade(cv, hx - 1, hy + 1, BX - 11, BY + 39)
    cv.set(hx - 1, hy - 1, L["G"]); cv.set(hx, hy + 2, L["G"])   # guarda
    cv.stamp(LOWER, L, BX, BY + 24)
    cv.stamp(TORSO, L, BX + lx, BY + 11)
    # cabeça caída para a frente e para o lado (assimetria)
    cv.stamp(HEAD, L, BX + 8 + lx + hj, BY + 2 + hj)
    # braço próximo pendendo: manga rasgada, antebraço cinzento
    for k, (dx, c) in enumerate([(0, "n"), (0, "o"), (0, "t"), (-1, "s"), (-1, "a"),
                                 (-1, "A"), (-1, "a"), (-1, "A"), (0, "a"), (0, "a")]):
        cv.set(BX + 4 + lx + dx, BY + 13 + k + (at if k > 6 else 0), L[c])
    cv.set(hx, hy, L["B"]); cv.set(hx + 1, hy, L["a"])            # mão
    cv.rim_light(strength=1, y_max=BY + 30)
    cv.outline()
    for row in cv.px:
        row.reverse()
    return cv


def shield_prop() -> Canvas:
    cv = Canvas(21, 8)
    cv.stamp(SHIELD_FALLEN, L, 1, 1)
    cv.rim_light(strength=1)
    cv.outline()
    return cv


if __name__ == "__main__":
    out = save_sheet([frame(i) for i in range(FRAMES)], "assets/enemies/reanimated/reanimated_idle")
    save_sheet([shield_prop()], "assets/environment/props/shield_fallen")
    print("ok:", out)
