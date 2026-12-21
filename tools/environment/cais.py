"""SETOR A: CAIS IMPERIAL. Arquitetura (L4), plano jogável (L5) e primeiro plano (L6).

Cada elemento é um PNG próprio em assets/environment/... ou assets/effects/...
Coordenadas de cena (onde cada peça vai) ficam na cena Godot, não aqui.

Linha do cais: y = 224 (topo das pedras). Nível do mar: y = 240.
Sol a oeste (esquerda): faces e bordas esquerdas recebem a luz quente.
Execute: python3 tools/environment/cais.py
"""

import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.draw import ellipse_mask, line, pick, poly, rect, rng, sag  # noqa: E402
from lib.palette import rgba  # noqa: E402
from lib.sprite import ROOT, R, Canvas  # noqa: E402

P = [R("pedra", i) for i in range(8)]      # 0 sombra ... 6 calcário, 7 marfim
MAR = [R("mar", i) for i in range(7)]
TER = [R("terracota", i) for i in range(5)]
OURO = [R("ouro", i) for i in range(5)]
FOGO = [R("fogo", i) for i in range(5)]
IMP = [R("imperial", i) for i in range(6)]
MET = [R("metal", i) for i in range(6)]
FOL = [R("folhagem", i) for i in range(7)]
WOOD = [P[0], P[1], TER[0], TER[1], P[3], P[4]]   # madeira: escura -> clara


def save(cv: Canvas | Image.Image, rel: str) -> None:
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    (cv.to_image() if isinstance(cv, Canvas) else cv).save(out)
    print("ok:", rel)


def sheet(frames: list[Canvas], rel: str) -> None:
    w, h = frames[0].w, frames[0].h
    img = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        img.paste(f.to_image(), (i * w, 0))
    save(img, rel)


# ======================================================== TILESET (16x16)
def ashlar(cv: Canvas, ox: int, oy: int, h: int, seed: int, wet: float = 0.0, top_course: int = 0) -> None:
    """Cantaria de calcário em fiadas de 8 px, blocos de 8 px desencontrados.
    Junta escura, aresta superior/esquerda clara (sol), canto inferior direito
    em sombra. `wet` escurece e adiciona algas na base."""
    g = rng(seed)
    for course in range((h + 7) // 8):
        cy = oy + course * 8
        off = 4 if (course + top_course) % 2 else 0
        for b in range(-1, 3):
            bx = ox + b * 8 + off
            # a face do cais não recebe sol direto (o sol está baixo, atrás):
            # fica um degrau abaixo do topo, para os personagens terem o contraste
            tone = g.choice([3, 3, 3, 2, 4]) - (1 if wet > 0.5 else 0)
            for y in range(cy, min(cy + 8, oy + h)):
                for x in range(max(bx, ox), min(bx + 8, ox + 16)):
                    lx, ly = x - bx, y - cy
                    if ly == 7 or lx == 7:
                        c = P[2]                          # junta
                    elif ly == 0 or lx == 0:
                        c = P[min(5, tone + 1)]          # aresta iluminada
                    elif ly == 6 or lx == 6:
                        c = P[max(1, tone - 1)]          # sombra
                    else:
                        c = P[tone]
                    if wet and (oy + h - y) < 6 * wet and (x * 3 + y) % 5 < 2:
                        c = FOL[2] if c != P[2] else FOL[1]
                    cv.set(x, y, c)
            # lascas: 1 ou 2 pixels de sombra dentro do bloco
            if g.random() < 0.5:
                cx = bx + g.randint(2, 5)
                cyy = cy + g.randint(2, 5)
                if ox <= cx < ox + 16 and oy <= cyy < oy + h:
                    cv.set(cx, cyy, P[max(1, tone - 1)])


def tileset() -> None:
    """0 topo do cais | 1 topo var. | 2 face A | 3 face B | 4 face úmida
    5 escada (2 degraus) | 6 escada submersa | 7 borda esquerda da escada."""
    cv = Canvas(16 * 8, 16)
    for t in (0, 1):                               # topo: lajes + lábio
        ox = t * 16
        for x in range(ox, ox + 16):
            cv.set(x, 0, P[6] if (x + t) % 7 else P[5])
            cv.set(x, 1, P[5])
            cv.set(x, 2, P[3])
            cv.set(x, 3, P[1])                     # sombra sob o lábio da laje
        ashlar(cv, ox, 4, 12, seed=10 + t, top_course=t)
    ashlar(cv, 32, 0, 16, seed=20)
    ashlar(cv, 48, 0, 16, seed=21, top_course=1)
    ashlar(cv, 64, 0, 16, seed=22, wet=1.0)
    for t, wet in ((5, 0.0), (6, 1.0)):            # escada descendo para a esquerda
        ox = t * 16
        for step, (sx, sy) in enumerate(((8, 0), (0, 8))):
            for x in range(ox + sx, ox + sx + 8):
                cv.set(x, sy, P[6] if not wet else P[4])
                cv.set(x, sy + 1, P[4] if not wet else P[3])
            ashlar(cv, ox + sx, sy + 2, 16 - sy - 2, seed=30 + t + step, wet=wet)
            for y in range(sy, 16):                # espelho do degrau: borda esquerda em sombra
                if step == 0:
                    cv.set(ox + 8, y, P[2] if y > sy + 1 else P[5])
        for x in range(ox, ox + 16):
            for y in range(0, 16):
                if x < ox + 8 and y < 8:
                    cv.set(x, y, None)
    ashlar(cv, 112, 0, 16, seed=40)
    for y in range(16):
        cv.set(112, y, P[5])
    save(cv, "assets/environment/tilesets/cais_tiles.png")


# ======================================================== ÁGUA (L5)
def water() -> None:
    """Faixa de mar à frente do navio e da escada: 4 frames a 6 FPS.
    Superfície com cristas, reflexo escuro do casco, brilhos do pôr do sol."""
    W, H, F = 200, 32, 4
    g = rng(77)
    glints = [(g.randint(0, W - 1), g.randint(2, H - 2), g.randint(2, 5), g.random() * 6.28)
              for _ in range(70)]
    frames = []
    for f in range(F):
        ph = 2 * math.pi * f / F
        cv = Canvas(W, H)
        for y in range(H):
            for x in range(W):
                depth = y / H
                c = pick(MAR[3], MAR[2], min(1, depth * 1.6), x, y)
                if depth > 0.55:
                    c = pick(MAR[2], MAR[1], (depth - 0.55) * 2.2, x, y)
                if x < 168 and 1 < y < 18:          # reflexo do casco em faixas quebradas
                    gap = math.sin(x * 0.21 + y * 1.7 + ph) > 0.75 - y * 0.04
                    if not gap:
                        c = MAR[1] if y < 10 else MAR[2] if y % 2 else MAR[1]
                cv.set(x, y, c)
        for x in range(W):                          # superfície ondulada
            top = round(math.sin(x * 0.35 + ph) * 0.8 + math.sin(x * 0.11 - ph) * 0.6)
            for y in range(0, max(0, top + 1)):
                cv.set(x, y, None)
            cv.set(x, max(0, top + 1), MAR[5] if math.sin(x * 0.35 + ph) > 0.3 else MAR[4])
        for gx, gy, ln, gp in glints:               # brilhos que pulsam e derivam
            if math.sin(ph + gp) < -0.2:
                continue
            x0 = (gx + round(math.sin(ph + gp) * 2)) % W
            warm = gx > 150 or gy < 8
            c = (FOGO[3] if gy < 6 else OURO[3]) if warm else MAR[4]
            for i in range(ln):
                if cv.get(x0 + i, gy) is not None:
                    cv.set(x0 + i, gy, c)
        frames.append(cv)
    sheet(frames, "assets/effects/agua_cais.png")


# ======================================================== NAVIO (L5)
def ship() -> None:
    """Navio mercante romano-bizantino com vela latina recolhida.
    Canvas 210x200; linha d'água em y = 200 (casco continua 6 px abaixo)."""
    W, H = 210, 206
    cv = Canvas(W, H)
    WL = 200

    def sheer(x: float) -> float:            # borda superior do casco
        return 176 - 18 * ((x - 105) / 105) ** 2

    # casco: tabuado em fiadas, luz da esquerda (popa)
    for x in range(10, 200):
        top = round(sheer(x))
        bot = WL + 6 - round(10 * ((x - 105) / 100) ** 4)
        for y in range(top, bot):
            k = y - top
            if k == 0:
                c = P[5] if x < 120 else P[4]                  # borda iluminada
            elif k in (1, 2):
                c = TER[1]                                     # verdugo (cinta grossa)
            elif k == 3:
                c = P[1]
            else:
                strake = (k - 4) // 3
                c = [TER[0], P[1], TER[0], P[2], P[1]][strake % 5]
                if (k - 4) % 3 == 2:
                    c = P[0] if strake % 2 else P[1]           # junta entre tábuas
                if x < 16 and k > 3:
                    c = P[3] if (k - 4) % 3 != 2 else P[1]     # popa ao sol
            cv.set(x, y, c)
        if x % 23 == 0:                                        # cavilhas
            cv.set(x, top + 6, P[3])
    # roda de popa e roda de proa
    for k in range(40):
        x = round(10 - 6 * math.sin(k / 40 * 1.4))
        cv.set(x, 160 - k, P[4]); cv.set(x + 1, 160 - k, TER[1]); cv.set(x + 2, 160 - k, P[1])
    for k in range(30):
        x = round(199 + 5 * math.sin(k / 30 * 1.2))
        cv.set(x, 162 - k, P[4]); cv.set(x - 1, 162 - k, TER[1]); cv.set(x + 1, 162 - k, P[1])
    # leme lateral (remo de governo)
    for k in range(52):
        x, y = round(30 - k * 0.42), 150 + k
        cv.set(x, y, P[4]); cv.set(x + 1, y, P[1])
    poly(cv, [(10, 188), (16, 186), (12, 206), (5, 206)], lambda x, y: P[3] if x < 9 else P[1])
    # castelo de popa (pequena cabine)
    rect(cv, 22, 146, 34, 16, lambda x, y: P[3] if x < 24 else TER[0] if (x - 22) % 6 else P[1])
    rect(cv, 20, 143, 38, 3, lambda x, y: P[5] if y == 143 else TER[1])
    rect(cv, 38, 151, 5, 7, P[0])                               # porta
    # carga no convés: bocas de ânforas e um fardo
    for ax in range(118, 168, 7):
        top = round(sheer(ax)) - 4
        rect(cv, ax, top, 4, 4, lambda x, y: TER[3] if x == ax else TER[2] if x < ax + 3 else TER[1])
        rect(cv, ax + 1, top - 2, 2, 2, TER[1])
    rect(cv, 70, round(sheer(75)) - 7, 16, 7, lambda x, y: P[5] if x < 72 or y == round(sheer(75)) - 7 else P[4])
    line(cv, 70, round(sheer(75)) - 4, 86, round(sheer(75)) - 4, P[2])
    # mastro
    for y in range(22, 176):
        cv.set(104, y, P[4]); cv.set(105, y, TER[1]); cv.set(106, y, P[1])
    rect(cv, 102, 20, 7, 3, P[2])                               # calcês
    # verga latina: baixa na proa, alta na popa; vela recolhida por baixo
    ya = lambda x: 10 + (x - 14) * (66 / 180)
    for x in range(14, 196):
        y = round(ya(x))
        cv.set(x, y, P[4]); cv.set(x, y + 1, P[1])
        thick = 4 if 30 < x < 180 else 2
        for k in range(thick):
            fold = (x // 5 + k) % 3
            c = [P[6], P[5], P[4]][fold] if k < thick - 1 else P[3]
            if x % 14 == 0:
                c = P[1]                                        # amarrações
            cv.set(x, y + 2 + k, c)
    # cordame (enxárcias, adriça, estai)
    for tx, ty in ((70, round(sheer(70))), (140, round(sheer(140))), (196, 140)):
        line(cv, 105, 24, tx, ty, P[1])
    line(cv, 104, 24, 60, ya(60) + 1, P[1])
    sag(cv, 14, 12, 4, 132, 6, P[1])                             # escota até a popa
    # lanterna de popa (fonte de luz na cena)
    rect(cv, 7, 120, 3, 1, MET[2])
    rect(cv, 6, 121, 5, 5, MET[1]); rect(cv, 7, 122, 3, 3, FOGO[3]); cv.set(8, 123, FOGO[4])
    save(cv, "assets/environment/props/navio_mercante.png")


# ======================================================== GUINDASTE (L5)
def crane() -> None:
    """Guindaste manual de cais: poste, lança com polia, molinete com
    manivelas e uma rede de carga com ânforas pendurada. 92x104, base em y=103."""
    W, H = 92, 104
    cv = Canvas(W, H)
    px = 72
    for y in range(8, H):                                        # poste
        cv.set(px, y, P[4]); cv.set(px + 1, y, TER[1]); cv.set(px + 2, y, TER[1]); cv.set(px + 3, y, P[1])
    for x in range(px - 4, px + 8):                              # sapata
        cv.set(x, H - 1, P[1]); cv.set(x, H - 2, P[3] if x < px else TER[0])
    for k in range(20):                                          # escoras da base
        cv.set(px - 1 - k // 3, H - 3 - k, P[3]); cv.set(px + 4 + k // 3, H - 3 - k, TER[0])
    # lança inclinada para a esquerda (sobre o navio)
    for x in range(2, px + 5):
        y = round(12 - (px - x) * 0.07)
        cv.set(x, y, P[5] if x < px else P[4]); cv.set(x, y + 1, TER[1]); cv.set(x, y + 2, P[1])
    line(cv, px, 40, 30, 11, P[3])                                # mão-francesa
    line(cv, px, 41, 30, 12, P[1])
    for (x, y) in ellipse_mask(5, 15, 3, 3):                     # polia
        cv.set(x, y, MET[3] if x < 5 else MET[1])
    cv.set(5, 15, MET[4])
    # cabo: da polia até a carga e de volta ao molinete
    line(cv, 4, 18, 4, 60, P[2])
    line(cv, 7, 14, px - 2, 12, P[2])
    line(cv, px - 1, 13, px - 1, 82, P[2])
    # molinete com manivelas
    for (x, y) in ellipse_mask(px - 2, 86, 5, 5):
        cv.set(x, y, P[4] if x < px - 3 else TER[0])
    line(cv, px - 2, 86, px - 10, 80, P[3]); line(cv, px - 2, 86, px + 6, 92, P[3])
    # rede de carga com ânforas
    for (x, y) in ellipse_mask(5, 69, 7, 9):
        cv.set(x, y, TER[2] if (x + y) % 4 else TER[1])
    for (x, y) in ellipse_mask(5, 69, 7, 9):                     # malha da rede
        if (x + y) % 4 == 0 or (x - y) % 4 == 0:
            cv.set(x, y, P[3])
    rect(cv, 2, 60, 2, 3, TER[1]); rect(cv, 6, 60, 2, 3, TER[1])  # bocas
    save(cv, "assets/environment/props/guindaste.png")


# ======================================================== OBJETOS DO CAIS
def amphora(cv: Canvas, x: int, y: int, h: int = 14, lying: bool = False) -> None:
    """Ânfora bizantina globular com caneluras, alças e base pontuda.
    (x, y) = canto superior esquerdo da caixa."""
    body = ellipse_mask(x + 4.5, y + h * 0.58, 3.8, h * 0.36)
    for (px, py) in body:
        k = (px - x - 0.7) / 7.6
        c = TER[2] if k < 0.25 else TER[1] if k < 0.7 else TER[0]
        if (py - y) % 3 == 0 and 0.15 < k < 0.85:
            c = TER[0] if k > 0.4 else TER[1]                    # caneluras
        cv.set(px, py, c)
    rect(cv, x + 3, y + 1, 3, round(h * 0.26), lambda a, b: TER[2] if a == x + 3 else TER[1] if a == x + 4 else TER[0])
    rect(cv, x + 2, y, 5, 1, TER[2])                             # lábio
    cv.set(x + 1, y + 3, TER[1]); cv.set(x + 7, y + 3, TER[0])   # alças
    cv.set(x + 1, y + 2, TER[2]); cv.set(x + 7, y + 2, TER[1])
    cv.set(x + 4, y + h - 1, TER[0]); cv.set(x + 5, y + h - 1, TER[0])


def amphorae() -> None:
    cv = Canvas(40, 24)
    amphora(cv, 1, 4, 19)
    amphora(cv, 10, 2, 21)
    amphora(cv, 20, 6, 17)
    # uma deitada na frente
    for i in range(12):                                          # deitada: corpo em elipse horizontal
        for j in range(6):
            if ((i - 5.5) / 6) ** 2 + ((j - 2.5) / 3) ** 2 <= 1:
                cv.set(26 + i, 17 + j, TER[2] if j < 2 else TER[1] if j < 4 else TER[0])
    rect(cv, 37, 18, 3, 2, TER[1])
    rect(cv, 0, 23, 40, 1, P[1])                                 # sombra de contato
    outline(cv)
    save(cv, "assets/environment/props/anforas.png")


def outline(cv: Canvas) -> None:
    cv.outline(bottom_dark=True)


def barrels_crates() -> None:
    cv = Canvas(54, 32)

    def crate(x: int, y: int, w: int, h: int) -> None:
        for j in range(h):
            for i in range(w):
                edge = i in (0, w - 1) or j in (0, h - 1)
                diag = abs(i * h / w - j) < 1.2
                plank = j % 4 == 3
                c = P[4] if edge and (i == 0 or j == 0) else TER[0] if edge else \
                    P[3] if diag else (P[2] if plank else (TER[1] if i < w * 0.3 else P[3] if i < w * 0.7 else TER[0]))
                cv.set(x + i, y + j, c)

    def barrel(x: int, y: int) -> None:
        for j in range(18):
            bulge = 1 if 3 < j < 14 else 0
            for i in range(-bulge, 12 + bulge):
                k = (i + 1) / 13
                c = TER[2] if k < 0.25 else TER[1] if k < 0.6 else TER[0]
                if i % 3 == 2:
                    c = P[1]                                     # aduelas
                if j in (2, 3, 14, 15):
                    c = MET[3] if k < 0.3 else MET[2] if k < 0.7 else MET[1]   # aros
                cv.set(x + i, y + j, c)
        rect(cv, x, y, 12, 1, TER[2])

    crate(2, 14, 18, 16)
    crate(20, 16, 16, 14)
    crate(9, 2, 14, 12)
    barrel(39, 12)
    outline(cv)
    save(cv, "assets/environment/props/caixas_barris.png")


def net_rack() -> None:
    """Varal de redes de pesca: dois postes, travessa, rede com boias e pesos."""
    cv = Canvas(44, 42)
    for x0 in (2, 38):
        for y in range(2, 42):
            cv.set(x0, y, P[4]); cv.set(x0 + 1, y, TER[0])
    for x in range(1, 42):
        cv.set(x, 3, P[4]); cv.set(x, 4, P[1])
    for x in range(4, 38):
        hang = round(28 + 4 * math.sin((x - 4) / 34 * math.pi))
        for y in range(5, hang):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                cv.set(x, y, P[4] if x < 20 else P[3])
        if x % 6 == 0:
            cv.set(x, 5, TER[3]); cv.set(x, 6, TER[2])           # boias de cortiça
        if x % 5 == 2:
            cv.set(x, hang, MET[2])                              # pesos de chumbo
    outline(cv)
    save(cv, "assets/environment/props/varal_redes.png")


def bollard() -> None:
    cv = Canvas(18, 12)
    rect(cv, 4, 1, 6, 11, lambda x, y: P[5] if x == 4 else P[4] if x < 8 else P[3])
    rect(cv, 3, 0, 8, 2, lambda x, y: P[5] if y == 0 else P[4])
    for k in range(3):                                           # rolo de corda
        for (x, y) in ellipse_mask(13, 9 - k, 4.5 - k * 0.8, 1.6):
            cv.set(x, y, P[5] if (x + k) % 3 == 0 else P[4] if y < 9 - k else P[3])
    outline(cv)
    save(cv, "assets/environment/props/cabeco_corda.png")


def lantern_post() -> None:
    cv = Canvas(12, 46)
    for y in range(6, 46):
        cv.set(5, y, P[4]); cv.set(6, y, TER[0])
    line(cv, 6, 6, 10, 6, MET[2])
    rect(cv, 8, 7, 4, 1, MET[1])
    rect(cv, 8, 8, 4, 5, MET[1]); rect(cv, 9, 9, 2, 3, FOGO[3]); cv.set(9, 10, FOGO[4])
    rect(cv, 8, 13, 4, 1, MET[2])
    outline(cv)
    save(cv, "assets/environment/props/poste_lanterna.png")


def plank() -> None:
    cv = Canvas(30, 10)
    line(cv, 0, 0, 29, 8, P[4]); line(cv, 0, 1, 29, 9, TER[0])
    outline(cv)
    save(cv, "assets/environment/props/prancha.png")


# ======================================================== ESTANDARTE
def banner() -> None:
    """Estandarte imperial pendurado de travessa (à maneira de um lábaro):
    bordô com cruz dourada e franja. Haste estática + 8 frames de tecido."""
    pole = Canvas(24, 124)
    for y in range(4, 124):
        pole.set(11, y, P[4]); pole.set(12, y, TER[0])
    for x in range(2, 22):
        pole.set(x, 6, OURO[2] if x < 12 else OURO[1]); pole.set(x, 7, P[1])
    pole.set(11, 2, OURO[3]); pole.set(12, 2, OURO[2]); pole.set(11, 3, OURO[2])   # remate
    pole.set(10, 3, OURO[2]); pole.set(13, 3, OURO[1])
    pole.outline()
    save(pole, "assets/environment/props/estandarte_haste.png")

    frames = []
    BW, BH = 26, 34
    for f in range(8):
        ph = 2 * math.pi * f / 8
        cv = Canvas(BW, BH)
        for y in range(BH - 3):
            k = y / BH
            shift = round(math.sin(ph - k * 3.5) * 3.2 * k)
            width = 18
            for i in range(width):
                x = 3 + i + shift
                fold = math.sin(i * 0.55 - ph + k * 2)
                c = IMP[4] if fold > 0.5 else IMP[3] if fold > -0.3 else IMP[2]
                cx, cy = i - 9, y - 12
                if (abs(cx) <= 1 and 2 <= y <= 25) or (abs(cy) <= 1 and 3 <= i <= 15):
                    c = OURO[3] if fold > 0.3 else OURO[2] if fold > -0.4 else OURO[1]
                if i in (0, width - 1):
                    c = OURO[1]                                  # bainha bordada
                cv.set(x, y, c)
        for i in range(18):                                     # franja
            shift = round(math.sin(ph - 3.5) * 3.2)
            if i % 2 == 0:
                cv.set(3 + i + shift, BH - 3, OURO[2]); cv.set(3 + i + shift, BH - 2, OURO[1])
        cv.rim_light(strength=1)
        cv.outline()
        frames.append(cv)
    sheet(frames, "assets/environment/props/estandarte_tecido.png")


# ======================================================== L4: ARQUITETURA PRÓXIMA
def wall_tone(x: int, y: int, x0: int, lit_w: int = 3) -> str:
    """Parede de calcário distante um degrau: fiadas leves a cada 6 px."""
    if x - x0 < lit_w:
        return P[6]
    if y % 6 == 0:
        return P[4]
    return P[5] if (x // 9 + y // 6) % 4 else P[4]


def warehouse() -> None:
    """Armazém portuário (horreum): térreo com três arcos plenos, andar
    superior com janelas pequenas, telhado de terracota. 180x98."""
    W, H = 180, 98
    cv = Canvas(W, H)
    top = 26
    rect(cv, 0, top, W, H - top, lambda x, y: wall_tone(x, y, 0))
    rect(cv, W - 26, top, 26, H - top, lambda x, y: P[4] if y % 6 else P[3])   # lateral em sombra
    rect(cv, 0, 56, W - 26, 3, lambda x, y: P[6] if y == 56 else P[3])         # cornija
    for i, ax in enumerate((12, 60, 108)):                                       # arcos do térreo
        aw = 34
        for y in range(64, H):
            for x in range(ax, ax + aw):
                arch_top = 64 + aw / 2 - math.sqrt(max(0, (aw / 2) ** 2 - (x - ax - aw / 2) ** 2))
                if y >= arch_top + 4:
                    cv.set(x, y, P[1] if x > ax + 3 else P[2])
        for k in range(aw + 6):                                  # aduelas do arco
            t = k / (aw + 6) * math.pi
            x = round(ax + aw / 2 - math.cos(t) * (aw / 2 + 2))
            y = round(68 + aw / 2 - math.sin(t) * (aw / 2 + 2))
            cv.set(x, y, P[6] if x < ax + aw / 2 else P[3])
        # carga dentro do arco (silhuetas)
        rect(cv, ax + 6, H - 10, 10, 10, P[2]); rect(cv, ax + 18, H - 14, 8, 14, P[2])
        rect(cv, ax + 6, H - 10, 10, 1, P[3])
    for wx in (20, 52, 84, 116):                                 # janelas do andar
        rect(cv, wx, 34, 5, 12, P[1])
        cv.set(wx + 1, 33, P[1]); cv.set(wx + 2, 33, P[1]); cv.set(wx + 3, 33, P[1])
        rect(cv, wx, 46, 6, 1, P[6])
    # telhado: duas águas vistas de lado (beiral com telhas)
    for y in range(8, top):
        inset = (top - y) * 1
        for x in range(inset - 4, W - 26 + inset // 2):
            row = (y - 8) % 3
            c = TER[2] if row == 0 else TER[1] if row == 1 else TER[0]
            if x < inset:
                c = TER[3] if row == 0 else TER[2]
            if (x + (y // 3) * 2) % 6 == 0:
                c = TER[0]
            cv.set(x, y, c)
    rect(cv, -4, top, W - 20, 2, lambda x, y: P[1] if y == top + 1 else TER[0])
    save(cv, "assets/environment/architecture/armazem_porto.png")


def harbor_tower() -> None:
    """Torre quadrangular do porto, com ameias e seteiras. 42x134."""
    W, H = 42, 134
    cv = Canvas(W, H)
    rect(cv, 3, 10, 36, H - 10, lambda x, y: wall_tone(x, y, 3) if x < 28 else (P[4] if y % 6 else P[3]))
    for mx in range(1, 41, 7):                                   # ameias
        rect(cv, mx, 3, 5, 8, lambda x, y: P[6] if x == mx else P[5] if x < mx + 3 else P[4])
    rect(cv, 1, 10, 40, 2, lambda x, y: P[6] if y == 10 else P[3])
    for (wx, wy) in ((14, 30), (14, 66), (24, 100)):              # seteiras com arco
        rect(cv, wx, wy, 3, 10, P[1]); cv.set(wx + 1, wy - 1, P[1])
    save(cv, "assets/environment/architecture/torre_porto.png")


def mole() -> None:
    """Molhe de pedra baixo com uma pequena torre de sinal, sobre a água."""
    W, H = 120, 70
    cv = Canvas(W, H)
    rect(cv, 0, 58, W, 12, lambda x, y: P[5] if y == 58 else P[4] if y < 62 else MAR[3] if (x + y) % 3 else P[3])
    rect(cv, 80, 22, 18, 36, lambda x, y: wall_tone(x, y, 80, 2) if x < 92 else P[4])
    for mx in range(79, 99, 5):
        rect(cv, mx, 18, 3, 4, P[5])
    rect(cv, 86, 30, 2, 6, P[1])
    cv.set(87, 26, FOGO[2])
    save(cv, "assets/environment/architecture/molhe.png")


# ======================================================== L6: PRIMEIRO PLANO
def foreground() -> None:
    """Silhuetas escuras com contraluz de 1 px (âmbar) no lado do sol:
    uma corda de amarração caindo do alto e uma estaca de madeira com corda."""
    cv = Canvas(220, 50)
    for t in range(2):
        sag(cv, 0, 4 + t, 220, 0 + t, 34, P[0])
    for x in range(220):
        for y in range(50):
            if cv.get(x, y) and cv.get(x, y - 1) is None:
                cv.set(x, y, TER[1])                          # contraluz por cima
    for kx in (60, 132):                                      # nós
        ky = next(y for y in range(50) if cv.get(kx, y))
        rect(cv, kx - 1, ky - 1, 3, 4, P[0]); cv.set(kx - 1, ky - 1, TER[1])
    save(cv, "assets/environment/props/pp_cabos.png")
    post = Canvas(30, 72)
    for y in range(8, 72):
        for x in range(6, 22):
            k = (x - 6) / 16
            post.set(x, y, TER[1] if x == 6 else P[1] if k < 0.3 else P[0])
    for (x, y) in ellipse_mask(14, 8, 8, 3):                  # topo gasto, arredondado
        post.set(x, y, TER[1] if y < 7 else P[1])
    for k in range(5):                                        # voltas de corda
        yy = 24 + k * 3
        for x in range(4, 24):
            post.set(x, yy, TER[1] if x < 8 else P[1])
            post.set(x, yy + 1, P[0])
    save(post, "assets/environment/props/pp_poste.png")


# ======================================================== LUZ
def light_texture() -> None:
    """Textura de PointLight2D em anéis de alfa em degraus (sem gradiente liso)."""
    S = 96
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for y in range(S):
        for x in range(S):
            d = math.hypot(x + 0.5 - S / 2, y + 0.5 - S / 2) / (S / 2)
            a = 255 if d < 0.22 else 170 if d < 0.45 else 95 if d < 0.7 else 40 if d < 1 else 0
            if a:
                img.putpixel((x, y), (255, 255, 255, a))
    save(img, "assets/effects/luz_fogo.png")


if __name__ == "__main__":
    tileset(); water(); ship(); crane(); amphorae(); barrels_crates(); net_rack()
    bollard(); lantern_post(); plank(); banner()
    warehouse(); harbor_tower(); mole(); foreground(); light_texture()
