#!/usr/bin/env python3
"""Gera as folhas de animação do Niketas (rig em pixel, vista lateral).

Cada quadro é desenhado do zero a partir de uma pose (juntas + cinemática
inversa), com a paleta do elenco V3. Nada é deformado, esticado nem espelhado
de uma pose estática: a folha `_e` é desenhada espelhando a geometria do rig
(mesma coisa que desenhar à mão do outro lado), com a espada sempre na mão.

Saída: assets/characters/niketas/anim/niketas_<anim>_<d|e>.png
Uso:   python3 tools/sprites/niketas_anim/gerar_niketas_anim.py [anim ...]
       python3 tools/sprites/niketas_anim/gerar_niketas_anim.py --preview
"""
import math
import os
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "characters", "niketas", "anim")
W, H = 96, 80
PX = 48  # x do pivô (centro dos pés)


def hexc(s):
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


# --- paleta (subconjunto da do elenco V3) -----------------------------------
OUTLINE = hexc("100c1c")
CAPE = [hexc(c) for c in ("4a1729", "67192c", "8c2031", "ae2936")]      # sombra -> luz
CAPE_HI = hexc("d44232")
BRONZE = [hexc(c) for c in ("512c2b", "714136", "95563b", "b67547", "de9653")]
GOLD = [hexc(c) for c in ("95563b", "de9653", "f9bb64", "ffdb8e")]
STEEL = [hexc(c) for c in ("2b2943", "393753", "4a4966", "626480", "8389a4")]
BLADE = [hexc(c) for c in ("626480", "abb6cc", "e1e6e1")]
FACE = [hexc(c) for c in ("2b2943", "393753", "4a4966")]
LEATHER = [hexc(c) for c in ("2b1f1f", "512c2b", "714136", "95563b")]


class Canvas:
    def __init__(self):
        self.px = [[None] * W for _ in range(H)]

    def inside(self, x, y):
        return 0 <= x < W and 0 <= y < H

    def get(self, x, y):
        return self.px[y][x] if self.inside(x, y) else None

    def set(self, x, y, c):
        if self.inside(x, y):
            self.px[y][x] = c


def mask_capsule(a, b, ra, rb):
    """Máscara (conjunto de pixels) de uma cápsula entre a e b com raios ra/rb."""
    ax, ay = a
    bx, by = b
    out = set()
    pad = int(max(ra, rb)) + 2
    x0, x1 = int(min(ax, bx)) - pad, int(max(ax, bx)) + pad
    y0, y1 = int(min(ay, by)) - pad, int(max(ay, by)) + pad
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px, py = x + 0.5, y + 0.5
            t = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
            r = ra + (rb - ra) * t
            cx, cy = ax + dx * t, ay + dy * t
            if (px - cx) ** 2 + (py - cy) ** 2 <= r * r:
                out.add((x, y))
    return out


def mask_ellipse(c, rx, ry):
    out = set()
    for y in range(int(c[1] - ry) - 1, int(c[1] + ry) + 2):
        for x in range(int(c[0] - rx) - 1, int(c[0] + rx) + 2):
            if ((x + 0.5 - c[0]) / rx) ** 2 + ((y + 0.5 - c[1]) / ry) ** 2 <= 1:
                out.add((x, y))
    return out


def mask_poly(pts):
    out = set()
    n = len(pts)
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        yy = y + 0.5
        xs = []
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.floor(xs[i] + 0.5)), int(math.floor(xs[i + 1] + 0.5))):
                out.add((x, y))
    return out


def paint(cv, mask, ramp, edge=None, hatch=None):
    """Pinta com luz no canto superior esquerdo. ramp = [sombra..luz]."""
    base = ramp[len(ramp) // 2]
    light = ramp[-1] if len(ramp) < 4 else ramp[-2]
    dark = ramp[0] if len(ramp) < 3 else ramp[1]
    for (x, y) in mask:
        c = base
        up = (x, y - 1) not in mask
        lf = (x - 1, y) not in mask
        dn = (x, y + 1) not in mask
        rt = (x + 1, y) not in mask
        if dn or rt:
            c = dark
        elif up or lf:
            c = light
        if hatch and hatch(x, y):
            c = dark if c == base else c
        if edge and (up or lf or dn or rt) and cv.get(x, y) is not None:
            c = edge
        cv.set(x, y, c)


def ik2(a, b, l1, l2, bend):
    """Cotovelo/joelho de um osso de dois segmentos. bend=+1/-1 escolhe o lado."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    d = max(0.001, min(d, l1 + l2 - 0.01))
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - k * k))
    ux, uy = dx / d, dy / d
    mx, my = a[0] + ux * k, a[1] + uy * k
    ex, ey = mx - uy * h * bend, my + ux * h * bend
    return (ex, ey), (a[0] + ux * d, a[1] + uy * d)


# --- pose ---------------------------------------------------------------------
BASE = dict(
    hx=0.0, hy=0.0,             # deslocamento do quadril (base: x=48, y=53)
    lean=1.0, sdy=0.0,          # inclinação do tronco (x do ombro) e compressão (y do ombro)
    head=(1.0, 0.0),            # deslocamento da cabeça
    fn=(3.0, 0.0), ff=(-4.0, 0.0),   # pés perto/longe (x relativo a 48, y relativo a 79)
    knee_n=1.0, knee_f=1.0,     # lado do joelho
    sword=(11.0, 8.0),          # mão da espada relativa ao ombro
    sang=55.0,                  # ângulo da espada (graus, 0 = para frente, + = para baixo)
    slen=21.0,                  # comprimento da lâmina
    shield=(10.0, 6.0),         # centro do escudo relativo ao ombro
    sscale=1.0,
    lag=3.0, wave=0.0, lift=0.0,  # manto: atraso, ondulação, elevação
    fx=0.0,                     # brilho/efeito (0 = nenhum)
    hide_shield=False,
    hide_sword=False,
    flat=False,                 # corpo deitado (morte): usa rot
    rot=0.0,
    drop=0.0,                   # chão alternativo (queda no ar) não usado
    kneel=False,
)


def pose(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * t
    return a if t < 0.5 else b


def mix(p, q, t):
    return {k: lerp(p[k], q[k], t) for k in p}


def keyed(u, keys):
    """Interpola entre quadros-chave [(t, pose), ...] com t em 0..1."""
    if u <= keys[0][0]:
        return dict(keys[0][1])
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if u <= t1:
            return mix(p0, p1, (u - t0) / (t1 - t0) if t1 > t0 else 1.0)
    return dict(keys[-1][1])


def gait(u, stride, lift):
    """Pé em função da fase: apoio recua linearmente, balanço avança no ar."""
    u %= 1.0
    if u < 0.5:
        return (stride * (1 - 4 * u), 0.0)
    s = (u - 0.5) * 2
    e = s * s * (3 - 2 * s)
    return (-stride + 2 * stride * e, -lift * math.sin(math.pi * s))


# --- renderização ---------------------------------------------------------------
def render(p):
    cv = Canvas()
    hip = (PX + p["hx"], 50 + p["hy"])
    sh = (hip[0] + p["lean"], hip[1] - 24 + p["sdy"])
    if p["kneel"]:
        pass
    head = (sh[0] + p["head"][0] + 1, sh[1] - 9 + p["head"][1])

    # manto (atrás de tudo)
    lag, wave, lift = p["lag"], p["wave"], p["lift"]
    ln = 27
    left, right = [], []
    for i in range(0, 9):
        s = i / 8
        cx = sh[0] - 1 - lag * s ** 1.4 - 3 * s + wave * math.sin(s * 3.2) * s
        cy = sh[1] + 1 + s * ln - lift * s * s * 10
        half = 2.5 + 5.5 * s
        left.append((cx - half * 0.8, cy))
        right.append((cx + half * 0.5, cy))
    hem = []
    for i, (l, r) in enumerate(zip(left[-1:], right[-1:])):
        pass
    jag = [0, 3, 1, 4, 2]
    hx0, hx1 = left[-1][0], right[-1][0]
    for i, j in enumerate(jag):
        x = hx1 + (hx0 - hx1) * i / (len(jag) - 1)
        hem.append((x, left[-1][1] + j - 1 - lift * 2))
    pts = left[:-1] + hem[::-1] + right[:-1][::-1]
    # polígono: borda de trás (esquerda) desce, hem, sobe pela frente
    poly = left[:-1] + [hem[-1 - k] for k in range(len(hem))] + right[:-1][::-1]
    cape_mask = mask_poly(poly + [(sh[0] + 1, sh[1] - 1), (sh[0] - 4, sh[1] - 1)][::-1][:0])
    cape_mask |= mask_capsule((sh[0] - 3, sh[1] + 1), (sh[0] + 2, sh[1] + 1), 2.5, 2.5)
    paint(cv, cape_mask, CAPE,
          hatch=lambda x, y: (x * 3 + y) % 7 == 0)
    for (x, y) in list(cape_mask):
        if (x, y - 1) not in cape_mask or (x - 1, y) not in cape_mask:
            cv.set(x, y, CAPE[3])

    # pé de trás
    def leg(foot, bend, near):
        f = (PX + foot[0], 79 + foot[1])
        knee, f2 = ik2((hip[0], hip[1] + 1), (f[0], f[1] - 3), 14.5, 14.5, bend)
        thigh = mask_capsule((hip[0], hip[1] + 1), knee, 3.8, 3.1)
        shin = mask_capsule(knee, f2, 3.1, 2.6)
        boot = mask_poly([(f[0] - 2, f[1] - 5), (f[0] + 2, f[1] - 5), (f[0] + 6, f[1] - 2),
                          (f[0] + 6, f[1] + 1), (f[0] - 3, f[1] + 1)])
        ramp = BRONZE if near else [BRONZE[0], BRONZE[1], BRONZE[1], BRONZE[2]]
        paint(cv, thigh, STEEL if near else [STEEL[0], STEEL[1], STEEL[1], STEEL[2]], edge=OUTLINE)
        paint(cv, shin, LEATHER if near else [LEATHER[0], LEATHER[1], LEATHER[1], LEATHER[2]], edge=OUTLINE)
        paint(cv, boot, ramp, edge=OUTLINE)
        # greva de bronze
        gm = mask_capsule((knee[0] * 0.5 + f2[0] * 0.5, knee[1] * 0.5 + f2[1] * 0.5 - 1), (f2[0], f2[1] - 3), 3.2, 2.8)
        paint(cv, gm & shin, BRONZE if near else [BRONZE[0], BRONZE[1], BRONZE[1], BRONZE[2]])
        return f

    leg(p["ff"], p["knee_f"], False)

    # braço do escudo (atrás do tronco, escudo na frente)
    shd = (sh[0] + p["shield"][0], sh[1] + p["shield"][1])
    elbow_f, hand_f = ik2((sh[0] + 1, sh[1] + 2), (shd[0] - 2, shd[1] + 1), 8.5, 8.5, 1)
    if not p["hide_shield"]:
        paint(cv, mask_capsule((sh[0] + 1, sh[1] + 2), elbow_f, 3.0, 2.6), STEEL, edge=OUTLINE)
        paint(cv, mask_capsule(elbow_f, hand_f, 2.6, 2.4), BRONZE, edge=OUTLINE)

    # tronco
    tor = mask_poly([(sh[0] - 5.5, sh[1] - 2), (sh[0] + 5.5, sh[1] - 2),
                     (hip[0] + 6, hip[1] - 2), (hip[0] - 5.5, hip[1] - 2)])
    tor |= mask_capsule((sh[0], sh[1] - 1), (sh[0], sh[1] + 1), 6.0, 6.0)
    paint(cv, tor, BRONZE, edge=OUTLINE,
          hatch=lambda x, y: (y - int(sh[1])) % 3 == 2)
    # faixas e detalhes (lorica)
    for y in range(int(sh[1]) + 3, int(hip[1]) - 1, 4):
        for x in range(int(hip[0]) - 5, int(hip[0]) + 7):
            if (x, y) in tor and (x, y - 1) in tor:
                cv.set(x, y, GOLD[0] if (x + y) % 2 else BRONZE[1])
    # cinto
    for x in range(int(hip[0]) - 6, int(hip[0]) + 7):
        if (x, int(hip[1]) - 1) in tor or (x, int(hip[1]) - 2) in tor:
            cv.set(x, int(hip[1]) - 1, GOLD[2])
            cv.set(x, int(hip[1]) - 2, GOLD[1])
    # pteruges (saiote)
    sk = mask_poly([(hip[0] - 6.5, hip[1] - 2), (hip[0] + 7, hip[1] - 2),
                    (hip[0] + 8.5, hip[1] + 10), (hip[0] - 8, hip[1] + 10)])
    paint(cv, sk, STEEL, edge=OUTLINE, hatch=lambda x, y: x % 3 == 0)
    for x in range(int(hip[0]) - 8, int(hip[0]) + 9):
        if (x, int(hip[1]) + 9) in sk:
            cv.set(x, int(hip[1]) + 9, GOLD[1])

    # pé da frente por cima do saiote
    leg(p["fn"], p["knee_n"], True)

    # cabeça
    nk = mask_capsule((sh[0] + 0.5, sh[1] - 2), (head[0], head[1] + 4), 3.0, 3.0)
    paint(cv, nk, FACE, edge=OUTLINE)
    hd = mask_ellipse((head[0], head[1]), 5.8, 6.6)
    paint(cv, hd, STEEL, edge=OUTLINE)
    # rosto (lado da frente) e faixa de ouro
    for (x, y) in hd:
        if x >= int(head[0]) + 1 and y >= int(head[1]):
            cv.set(x, y, FACE[2] if y < int(head[1]) + 4 else FACE[1])
    for (x, y) in hd:
        if y == int(head[1]) - 1:
            cv.set(x, y, GOLD[2])
        if y == int(head[1]):
            cv.set(x, y, GOLD[0])
    ex, ey = int(head[0]) + 2, int(head[1]) + 1
    cv.set(ex, ey, OUTLINE)
    cv.set(ex + 1, ey, OUTLINE)
    cv.set(ex, ey - 1 + 1, OUTLINE)
    # nasal e crista
    for k in range(4):
        cv.set(int(head[0]) + 2, int(head[1]) + 2 + k, STEEL[3])
    cv.set(int(head[0]), int(head[1]) - 7, GOLD[3])
    cv.set(int(head[0]), int(head[1]) - 8, GOLD[2])
    cv.set(int(head[0]) - 1, int(head[1]) - 7, OUTLINE)
    cv.set(int(head[0]) + 1, int(head[1]) - 7, OUTLINE)
    cv.set(int(head[0]), int(head[1]) - 9, OUTLINE)

    # escudo
    if not p["hide_shield"]:
        s = p["sscale"]
        sm = mask_ellipse(shd, 6.0 * s, 8.2 * s)
        paint(cv, sm, [CAPE[0], CAPE[1], CAPE[2], CAPE[2]], edge=OUTLINE)
        for (x, y) in sm:
            if any((x + dx, y + dy) not in sm for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.set(x, y, GOLD[2])
        # chi-rho
        cx, cy = int(shd[0]), int(shd[1])
        for k in range(-int(5 * s), int(5 * s) + 1):
            cv.set(cx, cy + k, GOLD[2])
        for k in range(-int(3 * s), int(3 * s) + 1):
            cv.set(cx + k, cy + k, GOLD[1])
            cv.set(cx + k, cy - k, GOLD[1])
        for k in (-1, 0, 1):
            cv.set(cx + 1, cy - int(5 * s) + k + 1, GOLD[2])
        cv.set(cx, cy - int(5 * s) - 0, GOLD[3])

    # braço da espada e espada
    hand = (sh[0] + p["sword"][0], sh[1] + p["sword"][1])
    elbow, hand2 = ik2((sh[0] - 1, sh[1] + 2), hand, 9.0, 9.0, 1)
    paint(cv, mask_capsule((sh[0] - 1, sh[1] + 2), elbow, 3.2, 2.7), STEEL, edge=OUTLINE)
    paint(cv, mask_capsule(elbow, hand2, 2.7, 2.4), BRONZE, edge=OUTLINE)
    ang = math.radians(p["sang"])
    dx, dy = math.cos(ang), math.sin(ang)
    if not p["hide_sword"]:
        tip = (hand2[0] + dx * p["slen"], hand2[1] + dy * p["slen"])
        bl = mask_capsule((hand2[0] + dx * 3, hand2[1] + dy * 3), tip, 1.5, 0.9)
        paint(cv, bl, BLADE, edge=None)
        # guarda
        g1 = (hand2[0] + dx * 2 - dy * 3, hand2[1] + dy * 2 + dx * 3)
        g2 = (hand2[0] + dx * 2 + dy * 3, hand2[1] + dy * 2 - dx * 3)
        paint(cv, mask_capsule(g1, g2, 1.0, 1.0), GOLD, edge=None)
        paint(cv, mask_capsule(hand2, (hand2[0] - dx * 3, hand2[1] - dy * 3), 1.3, 1.3), LEATHER, edge=None)
        cv.set(int(hand2[0] - dx * 4), int(hand2[1] - dy * 4), GOLD[2])
    paint(cv, mask_ellipse(hand2, 2.2, 2.2), LEATHER)

    # brilho (preparação do golpe, parry)
    if p["fx"] > 0 and not p["hide_sword"]:
        tip = (hand2[0] + dx * p["slen"], hand2[1] + dy * p["slen"])
        for k in range(3):
            cv.set(int(tip[0] + k), int(tip[1] - k), BLADE[2])
        cv.set(int(tip[0]), int(tip[1]) - 3, BLADE[2])

    # contorno externo
    out = Canvas()
    for y in range(H):
        for x in range(W):
            c = cv.px[y][x]
            if c is not None:
                out.px[y][x] = c
    for y in range(H):
        for x in range(W):
            if cv.px[y][x] is None:
                for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if cv.get(x + dx_, y + dy_) is not None:
                        out.px[y][x] = OUTLINE
                        break
    return out


def transform(cv, p):
    """Rotação rígida de 90 graus do corpo todo (morte) é feita no quadro, não aqui."""
    return cv


def to_image(cv, flip=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            c = cv.px[y][x]
            if c is not None:
                xx = W - 1 - x if flip else x
                im.putpixel((xx, y), c + (255,))
    return im


# --- animações --------------------------------------------------------------------
def tau(u):
    return 2 * math.pi * u


def a_idle(i, n):
    u = i / n
    br = math.sin(tau(u))
    return pose(hy=0.0 + round(0.5 + 0.5 * br) * 1.0 * 0, sdy=-0.6 * br, lean=1.2 + 0.3 * br,
                head=(1.0, -0.4 * br), lag=3 + 1.2 * math.sin(tau(u) + 1), wave=1.2 * math.sin(tau(u)),
                sword=(11, 8 + 0.8 * br), shield=(10, 6 + 0.5 * br),
                fn=(3 + 0.0, 0), ff=(-4, 0))


def a_walk(i, n):
    u = i / n
    st, lf = 6.0, 5.0
    fn = gait(u, st, lf)
    ff = gait(u + 0.5, st, lf)
    bob = 1.0 * (0.5 + 0.5 * math.cos(tau(u * 2)))  # 0 baixo no contato
    return pose(hy=-bob + 0.5, fn=(fn[0] + 2, fn[1]), ff=(ff[0] - 1, ff[1]),
                lean=2.2, head=(1, 0.3 * bob), lag=5 + 1.5 * math.sin(tau(u * 2)),
                wave=1.5 * math.sin(tau(u * 2)),
                sword=(10, 9 + math.sin(tau(u)) * 1), sang=62, shield=(10, 6 - bob * 0.6))


def a_run(i, n):
    u = i / n
    st, lf = 9.5, 9.0
    fn = gait(u, st, lf)
    ff = gait(u + 0.5, st, lf)
    bob = 0.5 + 0.5 * math.cos(tau(u * 2))
    return pose(hy=2.0 - 2.0 * bob, fn=(fn[0] + 2, fn[1]), ff=(ff[0] - 2, ff[1]),
                lean=6.5, sdy=2, head=(2.0, 1.5), lag=14 + 2 * math.sin(tau(u * 2)), wave=2.5 * math.sin(tau(u * 2)),
                lift=0.6, sword=(8, 11), sang=95, shield=(9, 8), knee_n=1.0, knee_f=1.0)


def a_turn(i, n):
    keys = [(0.0, pose(lean=1.0)), (0.5, pose(lean=-0.5, head=(0, 0), hy=1.0, sdy=1.0, lag=1, shield=(5, 6), sscale=0.8)),
            (1.0, pose(lean=1.5, hy=0.4))]
    return keyed(i / max(1, n - 1), keys)


def a_jump_start(i, n):
    return pose(hy=[3.0, -2.5][i], sdy=[3, -1][i], lean=[2.5, 1.5][i], fn=(4, 0), ff=(-4, 0),
                knee_n=1, knee_f=1, lag=[2, 4][i], head=(1, [1, -1][i]),
                sword=(9, 10), sang=70)


def a_jump_rise(i, n):
    t = [0, 1][i]
    return pose(hy=-6, fn=(6, -9 - t), ff=(-5, -6 - t), lean=2.0, lag=8 + t, wave=1.5, lift=1.0,
                sword=(10, 7), sang=40, shield=(10, 5), head=(1, -0.5))


def a_jump_apex(i, n):
    t = [0, 1][i]
    return pose(hy=-4, fn=(4 + t, -7), ff=(-5, -9 + t), lean=1.2, lag=5, wave=1.0 + t, lift=0.5,
                sword=(11, 6), sang=50, shield=(10, 5))


def a_fall(i, n):
    t = [0, 1][i]
    return pose(hy=-4, fn=(5, -4 - t), ff=(-4, -7 - t), lean=0.8, lag=2, wave=1.5, lift=-0.5,
                sword=(7, -2), sang=-60, shield=(8, -2), head=(1, -1), sdy=-1)


def a_land(i, n):
    keys = [(0.0, pose(hy=7, sdy=3, lean=3, fn=(8, 0), ff=(-8, 0), knee_n=1, knee_f=1, head=(1, 2), lag=2)),
            (0.5, pose(hy=4, sdy=2, lean=2.5, fn=(6, 0), ff=(-6, 0), head=(1, 1))),
            (1.0, pose())]
    return keyed(i / max(1, n - 1), keys)


def a_crouch(i, n):
    br = math.sin(tau(i / n))
    return pose(hy=16, sdy=4 + br * 0.5, lean=4, fn=(8, 0), ff=(-8, 0), knee_n=1, knee_f=1,
                head=(2, 2 + br * 0.4), sword=(10, 6), sang=-20, shield=(11, 4), lag=3, sscale=1.0)


def a_crouch_walk(i, n):
    u = i / n
    fn = gait(u, 4, 3)
    ff = gait(u + 0.5, 4, 3)
    return pose(hy=15, sdy=4, lean=4, fn=(fn[0] + 4, fn[1]), ff=(ff[0] - 4, ff[1]),
                head=(2, 2), sword=(10, 6), sang=-20, shield=(11, 4), lag=4 + math.sin(tau(u)))


def a_attack_01(i, n):
    # golpe horizontal da direita para a frente
    keys = [(0.00, pose(lean=0.0, hx=-1, sword=(2, 2), sang=-130, shield=(9, 6), fn=(5, 0), ff=(-6, 0), fx=1)),
            (0.30, pose(lean=-1.5, hx=-2, sword=(-1, -6), sang=-150, shield=(10, 5), fn=(6, 0), ff=(-7, 0), fx=1, lag=6)),
            (0.45, pose(lean=4, hx=2, sword=(14, 2), sang=-5, shield=(9, 6), fn=(8, 0), ff=(-5, 0), lag=8)),
            (0.60, pose(lean=5, hx=3, sword=(16, 6), sang=35, shield=(9, 6), fn=(9, 0), ff=(-4, 0), lag=9)),
            (1.00, pose(lean=1.5, hx=0, sword=(11, 8), sang=55, fn=(4, 0), ff=(-5, 0)))]
    return keyed(i / max(1, n - 1), keys)


def a_attack_02(i, n):
    # golpe de volta, da frente para trás
    keys = [(0.00, pose(lean=2, hx=1, sword=(16, 6), sang=35, fn=(8, 0), ff=(-4, 0), lag=7)),
            (0.30, pose(lean=2, hx=0, sword=(12, 0), sang=-30, fn=(7, 0), ff=(-5, 0), fx=1)),
            (0.50, pose(lean=1, hx=-1, sword=(2, -4), sang=-100, fn=(6, 0), ff=(-6, 0), fx=1)),
            (0.65, pose(lean=4, hx=2, sword=(16, 0), sang=-10, fn=(9, 0), ff=(-5, 0), lag=9)),
            (0.80, pose(lean=5, hx=3, sword=(16, 8), sang=50, fn=(9, 0), ff=(-4, 0), lag=9)),
            (1.00, pose(lean=2, hx=1, sword=(12, 8), sang=60, fn=(6, 0), ff=(-5, 0)))]
    return keyed(i / max(1, n - 1), keys)


def a_attack_03(i, n):
    # estocada pesada: levanta, avança em afundo e crava
    keys = [(0.00, pose(lean=0, hx=-1, sword=(8, -2), sang=-60, fn=(5, 0), ff=(-6, 0))),
            (0.22, pose(lean=-3, hx=-3, hy=1, sword=(-2, -10), sang=-125, fn=(4, 0), ff=(-8, 0), shield=(10, 4), fx=1, lag=5)),
            (0.38, pose(lean=-3.5, hx=-3, hy=1.5, sword=(-3, -12), sang=-135, fn=(4, 0), ff=(-8, 0), fx=1)),
            (0.50, pose(lean=7, hx=6, hy=5, sdy=3, sword=(16, 2), sang=-8, fn=(13, 0), ff=(-8, 0), knee_f=1, lag=12, shield=(8, 6))),
            (0.65, pose(lean=8, hx=7, hy=5, sdy=3, sword=(18, 5), sang=15, fn=(14, 0), ff=(-8, 0), lag=12, shield=(8, 6))),
            (1.00, pose(lean=2, hx=0, sword=(11, 8), sang=55, fn=(5, 0), ff=(-5, 0)))]
    return keyed(i / max(1, n - 1), keys)


def a_air_attack(i, n):
    keys = [(0.00, pose(hy=-6, fn=(5, -7), ff=(-5, -9), sword=(2, -8), sang=-120, lean=0, fx=1)),
            (0.30, pose(hy=-6, fn=(5, -7), ff=(-5, -9), sword=(14, -3), sang=-30, lean=3, lag=7)),
            (0.60, pose(hy=-6, fn=(6, -6), ff=(-4, -8), sword=(16, 8), sang=50, lean=4, lag=8)),
            (1.00, pose(hy=-5, fn=(5, -5), ff=(-5, -7), sword=(11, 8), sang=60, lean=2))]
    return keyed(i / max(1, n - 1), keys)


def a_dash(i, n):
    keys = [(0.0, pose(hy=14, sdy=5, lean=9, hx=-2, fn=(10, 0), ff=(-12, 0), knee_n=1, knee_f=1,
                       head=(3, 3), sword=(6, 8), sang=95, shield=(8, 6), lag=16, lift=0.7)),
            (1.0, pose(hy=12, sdy=4, lean=9, hx=1, fn=(11, 0), ff=(-12, 0), head=(3, 3),
                       sword=(6, 8), sang=95, shield=(8, 6), lag=18, lift=0.8))]
    return keyed(i / max(1, n - 1), keys)


def a_block(i, n):
    t = [0, 1][i]
    return pose(hy=2, sdy=1, lean=2, fn=(5, 0), ff=(-7, 0), shield=(14, 3 + t * 0.4), sscale=1.25,
                sword=(6, 10), sang=100, head=(1.5, 0.5), lag=2)


def a_parry(i, n):
    keys = [(0.0, pose(lean=0, hx=-1, sword=(3, -1), sang=-140, shield=(10, 6), fx=0)),
            (0.35, pose(lean=4, hx=2, sword=(17, -2), sang=-12, shield=(13, 2), sscale=1.2, fx=1, lag=7, fn=(7, 0), ff=(-6, 0))),
            (0.70, pose(lean=4, hx=2, sword=(18, 0), sang=-8, shield=(14, 2), sscale=1.2, fx=1, lag=7, fn=(7, 0), ff=(-6, 0))),
            (1.00, pose(lean=2, hx=0, sword=(11, 8), sang=55, shield=(11, 4)))]
    return keyed(i / max(1, n - 1), keys)


def a_hurt(i, n):
    keys = [(0.0, pose(lean=-4, hx=-2, sdy=1, head=(-1, -1), sword=(7, 9), sang=80, shield=(7, 8), fn=(2, 0), ff=(-7, 0), lag=0, wave=-2)),
            (0.5, pose(lean=-5, hx=-3, sdy=2, head=(-2, 0), sword=(6, 10), sang=85, shield=(6, 9), fn=(1, 0), ff=(-8, 0), lag=1)),
            (1.0, pose(lean=-1, hx=-1, sdy=0.5, head=(0, 0), fn=(3, 0), ff=(-5, 0)))]
    return keyed(i / max(1, n - 1), keys)


def a_death(i, n):
    keys = [(0.00, pose(lean=-3, hx=-1, head=(-1, 0), fn=(3, 0), ff=(-6, 0), sword=(7, 9), sang=80)),
            (0.25, pose(lean=-6, hx=-3, hy=4, sdy=2, head=(-2, 1), fn=(3, 0), ff=(-7, 0), sword=(6, 10), sang=100, shield=(5, 8), lag=-1)),
            (0.50, pose(lean=-8, hx=-7, hy=12, sdy=3, head=(-3, 2), fn=(2, 0), ff=(-10, 0), knee_n=1, knee_f=1, sword=(2, 12), sang=110, hide_shield=False, shield=(2, 10))),
            (0.75, pose(lean=-10, hx=-12, hy=20, sdy=4, head=(-3, 3), fn=(-1, 0), ff=(-12, 0), sword=(0, 14), sang=120, shield=(-2, 12), lag=-2)),
            (1.00, pose(lean=-14, hx=-14, hy=23, sdy=5, head=(-3, 4), fn=(-2, 0), ff=(-13, 0), sword=(-2, 14), sang=150, shield=(-5, 14), lag=-3))]
    return keyed(i / max(1, n - 1), keys)


def a_interact(i, n):
    u = i / n
    return pose(lean=1.5, head=(1.5, 0.3 * math.sin(tau(u))), sword=(7, 10), sang=95, hide_shield=False,
                shield=(8, 7), lag=2, wave=0.5 * math.sin(tau(u)))


def a_kneel(i, n):
    t = i / max(1, n - 1)
    k = t * t * (3 - 2 * t)
    return pose(hy=12 * k, sdy=3 * k, lean=1 + 2 * k, fn=(3 + 5 * k, 0), ff=(-4 - 2 * k, -4 * k * 0),
                head=(1 + k, 1.5 * k), sword=(7, 10), sang=95, shield=(8, 7), lag=2)


def a_pray(i, n):
    # ajoelhado; mão da espada faz o sinal da cruz (testa, peito, ombro D, ombro E)
    u = i / (n - 1)
    seq = [(8, -22), (8, -10), (5, -14), (11, -14)]
    k = min(3, int(u * 4))
    nxt = min(3, k + 1)
    f = u * 4 - k
    hand = lerp(seq[k], seq[nxt], f if u < 1 else 0)
    return pose(hy=12, sdy=3, lean=2, fn=(8, 0), ff=(-6, 0), head=(2, 2), sword=hand, hide_sword=True,
                hide_shield=True, lag=2)


def a_climb(i, n):
    u = i / n
    up = math.sin(tau(u))
    return pose(hy=-1, lean=1, fn=(3, -2 + 3 * up), ff=(-3, -2 - 3 * up), knee_n=1, knee_f=1,
                sword=(7, -10 - 4 * up), sang=-90, hide_sword=True, hide_shield=True, shield=(6, -8 + 4 * up),
                lag=1, head=(1, 0))


def a_ledge_hang(i, n):
    br = math.sin(tau(i / n))
    return pose(hy=15, sdy=-3, lean=2, fn=(3, 4 + br), ff=(-3, 3 - br), knee_n=1, knee_f=1,
                sword=(6, -17), sang=-90, hide_sword=True, hide_shield=True, shield=(6, -17), lag=2, head=(1, 0))


def a_ledge_climb(i, n):
    keys = [(0.0, pose(hy=15, sdy=-3, lean=2, fn=(3, 6), ff=(-3, 4), sword=(6, -17), shield=(6, -17), sang=-90, hide_sword=True, hide_shield=True)),
            (0.4, pose(hy=6, sdy=0, lean=5, fn=(6, 0), ff=(-4, 0), sword=(8, -6), shield=(8, -4), sang=-90, hide_sword=True, hide_shield=True)),
            (1.0, pose(lean=2, hy=2, fn=(4, 0), ff=(-4, 0), hide_sword=False, hide_shield=False))]
    return keyed(i / max(1, n - 1), keys)


ANIMS = {
    "idle": (8, a_idle), "walk": (8, a_walk), "run": (10, a_run), "turn": (3, a_turn),
    "jump_start": (2, a_jump_start), "jump_rise": (2, a_jump_rise), "jump_apex": (2, a_jump_apex),
    "fall": (2, a_fall), "land": (3, a_land), "crouch": (2, a_crouch), "crouch_walk": (6, a_crouch_walk),
    "attack_01": (7, a_attack_01), "attack_02": (8, a_attack_02), "attack_03": (10, a_attack_03),
    "air_attack": (6, a_air_attack), "dash": (4, a_dash), "block": (2, a_block), "parry": (4, a_parry),
    "hurt": (3, a_hurt), "death": (10, a_death), "interact": (4, a_interact), "kneel": (6, a_kneel),
    "pray": (12, a_pray), "climb": (6, a_climb), "ledge_hang": (4, a_ledge_hang), "ledge_climb": (5, a_ledge_climb),
}


def build(name):
    n, fn = ANIMS[name]
    frames = [render(fn(i, n)) for i in range(n)]
    for flip, suffix in ((False, "d"), (True, "e")):
        sheet = Image.new("RGBA", (W * n, H), (0, 0, 0, 0))
        for i, cv in enumerate(frames):
            sheet.alpha_composite(to_image(cv, flip), (i * W, 0))
        os.makedirs(OUT, exist_ok=True)
        sheet.save(os.path.join(OUT, "niketas_%s_%s.png" % (name, suffix)))
    return n


def preview(names, path):
    rows = []
    for name in names:
        im = Image.open(os.path.join(OUT, "niketas_%s_d.png" % name))
        rows.append(im)
    wmax = max(r.width for r in rows)
    sheet = Image.new("RGBA", (wmax, H * len(rows)), (58, 58, 72, 255))
    for k, r in enumerate(rows):
        sheet.alpha_composite(r, (0, k * H))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(path)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = args or list(ANIMS)
    for nm in names:
        print(nm, build(nm))
    if "--preview" in sys.argv:
        preview(names, os.path.join(os.environ.get("PREVIEW_DIR", "/tmp"), "niketas_preview.png"))
