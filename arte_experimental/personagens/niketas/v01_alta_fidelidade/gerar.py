"""NIKETAS v01 (experimental, alta fidelidade): ~64 px de altura.

Não é arte oficial. Em vez de mapas ASCII, as formas são volumes (cápsulas,
elipses, seções por linha) sombreados por uma luz a oeste/alto-esquerda e
quantizados nas rampas do projeto. Texturas de armadura e dobras do manto são
funções. A paleta é a oficial (leitura de tools/lib/palette.py), com contorno
colorido (selout) e contraluz dourada à esquerda.

Execute: python3 gerar.py   (grava os PNGs nesta pasta)
"""

import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from lib.palette import RAMPS, rgba  # noqa: E402  (somente leitura)

W, H = 80, 76
GROUND = 73          # linha do último pixel dos pés
CX = 38              # eixo do corpo
FRAMES = 8
BREATH = [0, 0, 0, 1, 1, 1, 1, 0]


class Cv:
    def __init__(self):
        self.p: dict[tuple[int, int], tuple[str, int]] = {}

    def put(self, x, y, ramp, idx):
        if 0 <= x < W and 0 <= y < H:
            r = RAMPS[ramp]
            self.p[(x, y)] = (ramp, max(0, min(len(r) - 1, idx)))

    def has(self, x, y):
        return (x, y) in self.p

    def rim_light(self, ys, strength=1, protect=()):
        hits = [(x, y, v) for (x, y), v in self.p.items()
                if ys[0] <= y <= ys[1] and (x - 1, y) not in self.p and v[0] not in protect]
        for x, y, (r, i) in hits:
            self.put(x, y, r, i + strength)

    def outline(self):
        new = {}
        for y in range(H):
            for x in range(W):
                if (x, y) in self.p:
                    continue
                nb = [self.p.get(q) for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))]
                nb = [n for n in nb if n]
                if not nb:
                    continue
                if (x, y - 1) in self.p:
                    new[(x, y)] = ("pedra", 0)
                    continue
                r, _ = min(nb, key=lambda n: n[1])
                new[(x, y)] = (r, 1 if len(RAMPS[r]) > 4 else 0)
        self.p.update(new)

    def image(self):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for (x, y), (r, i) in self.p.items():
            img.putpixel((x, y), rgba(RAMPS[r][i]))
        return img


# ------------------------------------------------------------ volumes
# Um volume é {(x, y): (nx, ny)}: normal aproximada (-1..1) de cada pixel.

def capsule(p0, p1, r0, r1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy or 1
    rr = max(r0, r1) + 1
    out = {}
    for y in range(int(min(y0, y1) - rr), int(max(y0, y1) + rr) + 2):
        for x in range(int(min(x0, x1) - rr), int(max(x0, x1) + rr) + 2):
            px, py = x + .5, y + .5
            t = max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / l2))
            cx, cy = x0 + t * dx, y0 + t * dy
            r = r0 + (r1 - r0) * t
            if math.hypot(px - cx, py - cy) <= r:
                out[(x, y)] = ((px - cx) / r, (py - cy) / r)
    return out


def ellipse(cx, cy, rx, ry):
    out = {}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            if nx * nx + ny * ny <= 1:
                out[(x, y)] = (nx, ny)
    return out


def sections(keys):
    """Volume por linhas. keys = [(y, x0, x1), ...] interpolados em y."""
    out = {}
    for (ya, a0, a1), (yb, b0, b1) in zip(keys, keys[1:]):
        for y in range(ya, yb + (1 if (yb, b0, b1) == keys[-1] else 0)):
            t = (y - ya) / max(1, yb - ya)
            x0, x1 = round(a0 + (b0 - a0) * t), round(a1 + (b1 - a1) * t)
            c, hw = (x0 + x1 + 1) / 2, (x1 - x0 + 1) / 2
            for x in range(x0, x1 + 1):
                out[(x, y)] = ((x + .5 - c) / hw, 0.0)
    return out


def shift_vol(v, dx, dy):
    return {(x + dx, y + dy): n for (x, y), n in v.items()}


def fill(cv, vol, ramp, lo, hi, tex=None, bias=0.0, gain=0.5):
    """Sombreia o volume: luz vinda de cima à esquerda; luz refletida fraca à direita."""
    for (x, y), (nx, ny) in vol.items():
        v = 0.52 - gain * nx - 0.18 * ny + bias
        if nx > 0.72:
            v += 0.12  # luz de preenchimento fria na borda da sombra
        if tex:
            v += tex(x, y, nx)
        v = max(0.0, min(0.999, v))
        cv.put(x, y, ramp, lo + int(v * (hi - lo + 1)))


# ------------------------------------------------------------ texturas
def lamellar_tex(top):
    """Fileiras de placas de 4x3 com cordão escuro e junta escalonada."""
    def f(x, y, nx):
        j = y - top
        row, cyc = j // 3, j % 3
        off = 2 if row % 2 else 0
        if cyc == 0:
            return -0.34                      # cordão
        if (x + off) % 4 == 0:
            return -0.22                      # junta entre placas
        if cyc == 1:
            return 0.20                       # topo da placa (brilho)
        return 0.0
    return f


def mail_tex(x, y, nx):
    return -0.16 if (x + y) % 2 == 0 and y % 2 == 0 else 0.06


def strip_tex(x0):
    def f(x, y, nx):
        return -0.3 if (x - x0) % 4 == 0 else 0.0
    return f


# ------------------------------------------------------------ peças
def cape(cv, t, b):
    top, bot = 22 + b, 71
    prev = None
    lefts = {}
    for y in range(top, bot + 1):
        k = (y - top) / (bot - top)
        wave = math.sin(t - k * 3.2) * (0.4 + 3.2 * k)
        left = math.floor(CX - 7 - 25 * k ** 0.95 - wave + 0.5)
        if prev is not None:
            left = max(prev - 2, min(prev + 1, left))
        lefts[y] = prev = left
    lb = lefts[bot]
    for y in range(top, bot + 1):
        k = (y - top) / (bot - top)
        right = CX + 5 if y < 44 else CX + 3
        left = lefts[y]
        for x in range(left, right + 1):
            lift = round((1 - (x - lb) / max(1, right - lb)) * 2.2 + math.sin(t + x * .6) * .9)
            if y > bot - max(0, lift) * (k > 0.8):
                continue
            u = (x - left) / max(1, right - left)
            f = math.sin(u * 3.0 * math.pi - t * .6 + k * 1.6)
            v = 0.5 + 0.32 * f - 0.22 * u + 0.12 * (1 - u) * k
            i = 1 + int(max(0, min(.999, v)) * 5)
            if x == left:
                i = 5
            cv.put(x, y, "imperial", i)
    # barra dourada
    for x in range(lb, CX + 5):
        for y in range(bot - 6, bot + 1):
            if cv.has(x, y) and not cv.has(x, y + 1) or (cv.has(x, y) and y == bot):
                pass
    for (x, y), (r, i) in list(cv.p.items()):
        if r == "imperial" and not cv.has(x, y + 1) and not cv.has(x, y + 2):
            cv.put(x, y, "ouro", 2)
            if cv.has(x, y - 1):
                cv.put(x, y - 1, "ouro", 1)


def legs_and_skirt(cv, b):
    # perna distante (direita), mais escura
    fill(cv, capsule((CX + 5, 47), (CX + 8, 58), 4.4, 3.6), "purpura", 0, 2, gain=.35)
    fill(cv, capsule((CX + 8, 58), (CX + 9, 70), 3.6, 3.0), "metal", 1, 4)          # grevas
    fill(cv, sections([(69, CX + 6, CX + 12), (73, CX + 6, CX + 17)]), "terracota", 0, 3)
    # perna próxima (esquerda)
    fill(cv, capsule((CX - 3, 47), (CX - 3, 58), 5.0, 4.0), "purpura", 1, 3, gain=.4)
    fill(cv, capsule((CX - 3, 58), (CX - 3, 70), 4.0, 3.4), "metal", 2, 5)
    fill(cv, sections([(69, CX - 7, CX - 0), (73, CX - 7, CX + 7)]), "terracota", 1, 4)
    cv.put(CX - 3, 61, "ouro", 3)
    cv.put(CX - 3, 62, "ouro", 2)


def torso(cv, b):
    ty = 21 + b
    vol = sections([(ty, CX - 10, CX + 9), (ty + 5, CX - 10, CX + 9),
                    (ty + 12, CX - 8, CX + 7), (ty + 17, CX - 8, CX + 7)])
    fill(cv, vol, "metal", 2, 5, tex=lamellar_tex(ty), bias=.02, gain=.42)
    # peitoral dourado: cruz estilizada no centro-direita
    cx = CX + 1
    for y in range(ty + 3, ty + 13):
        cv.put(cx, y, "ouro", 3)
        cv.put(cx + 1, y, "ouro", 2)
    for x in range(cx - 3, cx + 5):
        cv.put(x, ty + 6, "ouro", 3 if x <= cx else 2)
        cv.put(x, ty + 7, "ouro", 2 if x <= cx else 1)
    # ombreiras de couro com borda dourada
    fill(cv, ellipse(CX - 9, ty + 2, 4.6, 4.0), "terracota", 1, 4)
    fill(cv, ellipse(CX + 8, ty + 2, 4.0, 3.8), "terracota", 0, 3, gain=.3)
    for x in range(CX - 13, CX - 4):
        if cv.has(x, ty + 5):
            cv.put(x, ty + 5, "ouro", 2)
    # cinto
    for y in (ty + 18, ty + 19):
        for x in range(CX - 8, CX + 8):
            cv.put(x, y, "ouro", (3 if x < CX - 3 else 2) if y == ty + 18 else 1)
    cv.put(CX + 1, ty + 18, "ouro", 4)
    cv.put(CX + 1, ty + 19, "ouro", 3)
    # pteruges: tiras de couro sob o cinto
    for k in range(8):
        x0 = CX - 8 + k * 2
        top = ty + 20
        ln = 9 if k % 2 == 0 else 8
        for y in range(top, top + ln):
            for dx in (0, 1):
                nx = (x0 + dx - CX) / 9
                i = 3 - int(max(0, nx + 0.3) * 2.2)
                if dx == 1:
                    i -= 1
                if y >= top + ln - 1:
                    i = 0
                cv.put(x0 + dx, y, "terracota", i)
        cv.put(x0, top + 1, "ouro", 3)
    for y in range(ty + 28, ty + 31):
        for x in range(CX - 7, CX + 8):
            if not cv.has(x, y):
                cv.put(x, y, "purpura", 2 if x < CX else 1)


def head(cv, b, t):
    hy = 1 + b
    sway = round(math.sin(t) * 1.4)
    # crista de crina bordô (balança) atrás do ápice
    for k in range(7):
        x = CX - 3 - k + (sway if k > 2 else 0)
        y = hy + 1 + k // 2
        cv.put(x, y, "imperial", 4 - k // 3)
        cv.put(x, y + 1, "imperial", 2)
    # aventail de malha (nuca e pescoço)
    fill(cv, sections([(hy + 9, CX - 8, CX + 1), (hy + 13, CX - 9, CX + 3),
                       (hy + 17, CX - 9, CX + 4)]), "metal", 1, 4, tex=mail_tex, bias=-.06)
    # pescoço e rosto (3/4 para a direita)
    fill(cv, sections([(hy + 10, CX - 1, CX + 8), (hy + 12, CX - 1, CX + 9), (hy + 17, CX + 1, CX + 8)]), "pele", 0, 3, gain=.45)
    # capacete cônico
    helm = {}
    for y in range(hy, hy + 11):
        k = (y - hy) / 10
        half = 1.2 + 5.6 * k ** 0.9
        c = CX - 2.5 + 0.6 * k
        for x in range(int(c - half), int(c + half) + 1):
            helm[(x, y)] = ((x + .5 - c) / half, k - .5)
    fill(cv, helm, "metal", 1, 5, bias=0.04, gain=.55)
    for y in range(hy + 1, hy + 10):
        c = CX - 1 + int(0.8 * (y - hy) / 10)
        cv.put(c + 1, y, "metal", 4)
        cv.put(c, y, "metal", 2)
    for x in range(CX - 8, CX + 5):
        if cv.has(x, hy + 10):
            cv.put(x, hy + 10, "ouro", 3 if x < CX else 2)
    # rosto: sobrancelha na sombra do elmo, olho, nariz, barba
    for x in range(CX + 1, CX + 8):
        cv.put(x, hy + 11, "pele", 0)
    cv.put(CX + 5, hy + 12, "pedra", 7)
    cv.put(CX + 6, hy + 12, "pedra", 0)
    cv.put(CX + 6, hy + 13, "pele", 1)
    cv.put(CX + 3, hy + 12, "pele", 1)
    cv.put(CX + 4, hy + 12, "pele", 1)
    cv.put(CX + 8, hy + 13, "pele", 3)
    for y in range(hy + 14, hy + 17):
        for x in range(CX + 3, CX + 8):
            if (x + y) % 2 == 0:
                cv.put(x, y, "pele", 0)
    cv.put(CX + 7, hy + 15, "terracota", 0)
    # nasal
    for y in range(hy + 10, hy + 15):
        cv.put(CX + 8, y, "metal", 5 if y < hy + 13 else 4)
        cv.put(CX + 7, y, "metal", 3)


def shield(cv, b):
    cx, cy, r = CX - 8, 37 + b, 9.5
    vol = ellipse(cx, cy, r, r)
    fill(cv, vol, "imperial", 1, 5, gain=.6)
    for (x, y), (nx, ny) in vol.items():
        d = math.hypot(nx, ny)
        px, py = x + .5 - cx, y + .5 - cy
        if d > .84:                                 # aro de bronze
            i = 3 if (nx + ny) < -.5 else 2 if (nx + ny) < .6 else 1
            cv.put(x, y, "ouro", i + (1 if d < .9 else 0))
        elif abs(px) < 1.6 or abs(py + 1.2) < 1.6:  # cruz
            i = 3 if (nx + ny) < -.3 else 2 if (nx + ny) < .5 else 1
            cv.put(x, y, "ouro", i)
        elif d < .2:
            cv.put(x, y, "ouro", 4 if (nx + ny) < 0 else 2)  # bossa
    # sombra projetada do braço sobre o escudo
    cv.put(int(cx + 5), int(cy + 3), "imperial", 0)


def arm_and_sword(cv, b):
    # antebraço e mão sobre o pomo, espada espetada à frente
    gx, gy = CX + 13, 43 + b
    # lâmina
    for y in range(gy + 3, GROUND + 1):
        k = (y - gy) / (GROUND - gy)
        cv.put(gx, y, "metal", 5 if y % 6 else 4)
        cv.put(gx + 1, y, "metal", 3)
        if y < GROUND - 5:
            cv.put(gx + 2, y, "metal", 1)
    cv.put(gx, GROUND + 1, "metal", 4)
    # guarda
    for x in range(gx - 4, gx + 6):
        cv.put(x, gy + 1, "ouro", 3 if x < gx else 2)
        cv.put(x, gy + 2, "ouro", 1 if x > gx else 2)
    # cabo e pomo
    for y in range(gy - 4, gy + 1):
        cv.put(gx, y, "terracota", 2)
        cv.put(gx + 1, y, "terracota", 1)
    fill(cv, ellipse(gx + .5, gy - 6, 2.5, 2.3), "ouro", 1, 4)
    # braço (manga púrpura + braçal de metal)
    fill(cv, capsule((CX + 9, 25 + b), (CX + 13, 36 + b), 4.2, 3.4), "purpura", 1, 3, gain=.4)
    fill(cv, capsule((CX + 13, 35 + b), (gx, gy - 1), 3.6, 3.2), "metal", 2, 5, bias=-.1)
    fill(cv, ellipse(gx + .5, gy - 1.5, 3.4, 3.0), "pele", 0, 3)       # mão
    cv.put(gx - 1, gy - 2, "pele", 3)


def frame(i):
    t = 2 * math.pi * i / FRAMES
    b = BREATH[i]
    cv = Cv()
    cape(cv, t, b)
    legs_and_skirt(cv, b)
    torso(cv, b)
    head(cv, b, t)
    shield(cv, b)
    arm_and_sword(cv, b)
    cv.rim_light((0, GROUND - 4), 1)
    cv.outline()
    return cv


def main():
    frames = [frame(i).image() for i in range(FRAMES)]
    sheet = Image.new("RGBA", (W * FRAMES, H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * W, 0))
    sheet.save(HERE / "niketas_v01_idle.png")
    frames[0].save(HERE / "niketas_v01_idle_f0.png")
    bg = Image.new("RGBA", frames[0].size, rgba(RAMPS["mar"][3]))
    bg.alpha_composite(frames[0])
    bg.resize((W * 8, H * 8), Image.NEAREST).save(HERE / "niketas_v01_preview_x8.png")
    print("ok")


if __name__ == "__main__":
    main()
