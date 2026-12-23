#!/usr/bin/env python3
"""Kit A06 (Subterrâneo): peças das catacumbas almanasianas, salas D01–D07 do Prólogo.

Ambientação "breu e vela" (escolha do dono): pedra verde-musgo fria e úmida, rampas próprias
`cripta` (plano jogável) e `cripta_fria` (fundo) em palette.py; musgo em `folhagem`, ferro em
`metal`, madeira em `terracota`, velas em `fogo` e `ouro`. Ossos na ponta clara de `cripta`.

Luz: não há sol. Na cena, um CanvasModulate quase preto apaga tudo, e as PointLight2D das
velas (textura luz_vela.png, anéis em degraus) acendem poças âmbar em volta delas. As peças
são pintadas em meio-tom para responder bem à luz; o calor só existe onde há vela.

Peças (assets/environment/catacumbas_a06/):
  parede.png         128x112  pedra úmida do fundo, fiadas de 14 px (repete em x e y)
  nichos.png         256x112  parede de lóculos: nichos com ossos, lajes seladas (repete)
  ossos.png           64x56   parede de ossuário: fileiras de crânios e de pontas de ossos (repete)
  teto.png           128x40   borda da abóbada de rocha, com pingentes (repete em x; topo em y = 0)
  abertura.png        64x40   boca de poço no teto, escura (subida para a sala de cima)
  abertura_luz.png    64x40   boca no teto com a luz da superfície (D01)
  buraco.png          64x64   boca de poço no piso (descida para a sala de baixo)
  feixe.png           48x32   feixe de luz pontilhado (repete em y; usar com modulate alfa)
  piso_topo.png       32x12   lajeado do piso (repete em x)
  piso.png            64x64   alvenaria sob o piso e dos blocos (repete)
  plataforma.png      32x16   laje de patamar com a face e o lado de baixo lascado (repete em x)
  plataforma_e.png     6x16   ponta esquerda da laje
  plataforma_d.png     6x16   ponta direita da laje
  degrau.png          32x72   degrau de alvenaria (repete em x); em escada, os blocos formam a banda da escada
  pilar_baixo.png     16x32   pilar de alvenaria sob os patamares (repete em y)
  pilastra.png        24x56   pilastra das paredes fechadas da sala (repete em y)
  arco.png            96x120  arco pleno de passagem, vão escuro (meio arco fica na borda da sala)
  arcada_fundo.png    96x144  arco cego no fundo, com galeria recuada (L4)
  nicho.png           40x48   nicho de arcossólio para velas
  portao_atalho.png   64x96   portão do atalho: arco com grade de ferro fechada (D01)
  cela.png            56x72   vão de cela com grade
  cela_porta.png      56x72   vão de cela com porta de madeira chapeada
  corrente.png         6x12   corrente pendurada (repete em y)
  argola.png          14x22   argola de parede com grilhão
  vela.png            64x14   três velas no chão, 4 quadros (hframes = 4)
  candela.png         48x24   candela de parede, 4 quadros (hframes = 4)
  luz_vela.png       128x128  textura de luz das PointLight2D: anéis de alfa em degraus (sem gradiente liso)
  ossario.png         72x28   monte de crânios e ossos
  cranios.png         32x10   fileira de crânios (em patamar ou nicho)
  fissura.png         20x72   racha na parede com luz fria (D05)
  deposito.png        48x26   esconderijo: urnas e uma arca (D05)
  trapo.png           14x30   pano gasto pendurado num cravo (D06)
  palha.png           40x6    palha no chão da cela (D06)
  mesa_ritual.png     96x36   mesa de pedra com pano ritual (D07; símbolo fictício, não cristão)
  manuscritos.png     24x10   rolos e códice (D07)
  pilar.png           24x16   fuste de coluna (repete em y; D07)
  capitel.png         36x14   capitel românico de almofada
  base_coluna.png     32x10   base da coluna
  estandarte.png      22x60   pano ritual pendurado (símbolo fictício dos almanasianos)
  corda.png            8x16   corda de cânhamo trançada (repete em y): atalho D08 → D01 (revisão v1.0)
  chave_ponte.png     16x9    chave de ferro do portão da ponte (V03), que o Vardan carrega

Uso: python3 tools/environment/catacumbas_a06.py [--folha] [--so corda.png,chave_ponte.png]
  --folha também grava docs/screenshots/a06_kit_x3.png (revisão).
  --so    gera só as peças listadas (as outras podem ter sido trocadas por peças promovidas do atlas).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image  # noqa: E402

from lib.draw import bayer, rng  # noqa: E402
from lib.palette import RAMPS  # noqa: E402
from lib.sprite import Canvas, shift  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/environment/catacumbas_a06"

P = RAMPS["cripta"]        # pedra do plano jogável, verde-musgo (0 breu .. 7 osso claro)
M = RAMPS["cripta_fria"]   # pedra do fundo, mais fria
FO = RAMPS["folhagem"]   # musgo
T = RAMPS["metal"]
TC = RAMPS["terracota"]  # madeira
G = RAMPS["fogo"]
O = RAMPS["ouro"]
IM = RAMPS["imperial"]
PU = RAMPS["purpura"]
SH = P[0]

SAIDA: dict[str, Canvas] = {}


def salvar(nome: str, cv: Canvas) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cv.to_image().save(OUT / nome)
    SAIDA[nome] = cv
    print("gerado", nome, f"{cv.w}x{cv.h}")


# ------------------------------------------------------------------ utilidades
def wset(cv: Canvas, x: int, y: int, c: str) -> None:
    """Pinta com volta nas bordas (peças que repetem sem emenda)."""
    cv.set(x % cv.w, y % cv.h, c)


def wrect(cv: Canvas, x: int, y: int, w: int, h: int, c: str) -> None:
    for j in range(y, y + h):
        for i in range(x, x + w):
            wset(cv, i, j, c)


def rect(cv: Canvas, x: int, y: int, w: int, h: int, c: str) -> None:
    for j in range(y, y + h):
        for i in range(x, x + w):
            cv.set(i, j, c)


def escurece(cv: Canvas, x: int, y: int, n: int = 1, wrap: bool = True) -> None:
    """Desce a cor do pixel n degraus na própria rampa (umidade, sombra)."""
    if wrap:
        x, y = x % cv.w, y % cv.h
    c = cv.get(x, y)
    if c is not None:
        cv.set(x, y, shift(c, -n))


def alvenaria(cv: Canvas, seed: int, fiada: int, larg: tuple[int, int], tons: list[tuple[str, str, str]],
              junta: str, y0: int = 0, linhas: int | None = None, lascas: bool = True,
              alturas: list[int] | None = None) -> list[tuple]:
    """Fiadas de blocos com volta em x e y. `tons`: (face, luz de cima, sombra).
    `alturas`: altura de cada fiada (soma = altura da peça); sem ela, todas têm `fiada`.
    Devolve os blocos (x, y, w, h, tons) para decorar depois."""
    r = rng(seed)
    if alturas is None:
        linhas = linhas if linhas is not None else cv.h // fiada
        alturas = [fiada] * linhas
    wrect(cv, 0, y0, cv.w, sum(alturas), junta)
    blocos = []
    y = y0
    for fh in alturas:
        x0 = x = r.randrange(larg[0])
        while x < x0 + cv.w:
            bw = r.randint(*larg)
            ww = min(bw, x0 + cv.w - x - 2)
            if ww > 3:
                face, luz, sombra = r.choice(tons)
                bh = fh - 2
                wrect(cv, x, y, ww, bh, face)
                lw = ww if r.random() < 0.5 else r.randint(ww // 3, ww)     # luz só num trecho
                wrect(cv, x, y, lw, 1, luz)
                wrect(cv, x + ww - 1, y + 1, 1, bh - 1, sombra)
                wrect(cv, x, y + bh - 1, ww, 1, sombra)
                if r.random() < 0.25:                                        # canto gasto
                    wset(cv, x, y, sombra)
                if lascas and r.random() < 0.3:       # poro
                    lx, ly = x + 1 + r.randrange(max(1, ww - 5)), y + 2 + r.randrange(max(1, bh - 4))
                    wrect(cv, lx, ly, 2, 1, sombra)
                blocos.append((x, y, ww, bh, face, luz, sombra))
            x += bw + 2
        y += fh
    return blocos


def umidade(cv: Canvas, seed: int, n: int, comp: tuple[int, int], musgo: int = 0) -> None:
    """Escorridos verticais escuros e tufos de musgo, com volta nas bordas."""
    r = rng(seed)
    for _ in range(n):
        x, y = r.randrange(cv.w), r.randrange(cv.h)
        for k in range(r.randint(*comp)):
            escurece(cv, x, y + k)
            if k < 6 and r.random() < 0.5:
                escurece(cv, x + 1, y + k)
            if r.random() < 0.08:
                x += r.choice((-1, 1))
        wset(cv, x, y + 1, M[4])                         # gota que brilha
    for _ in range(musgo):
        x, y = r.randrange(cv.w), r.randrange(cv.h)
        w = r.randint(3, 7)
        for i in range(w):
            wset(cv, x + i, y, FO[3] if i % 3 else FO[2])
            if 0 < i < w - 1 and r.random() < 0.6:
                wset(cv, x + i, y + 1, FO[2])
                if r.random() < 0.3:
                    wset(cv, x + i, y + 2, FO[1])


TONS_FUNDO = [(M[1], M[2], SH), (M[2], M[3], M[1]), (M[1], M[2], SH), (P[1], P[2], SH), (M[2], M[3], M[1]), (P[1], M[2], SH)]


def parede() -> Canvas:
    cv = Canvas(128, 112)
    alvenaria(cv, 6001, 14, (14, 40), TONS_FUNDO, SH, alturas=[14, 12, 16, 14, 12, 16, 13, 15])
    umidade(cv, 6002, 14, (8, 26), musgo=6)
    return cv


# ------------------------------------------------------------------ crânio e ossos
CRANIO = """
.aaaa.
abbbba
bcbbcb
bddbdb
.bbbb.
.e.e..
"""
CRANIO_LEG_FUNDO = {"a": P[5], "b": P[4], "c": P[1], "d": P[0], "e": P[3]}
CRANIO_LEG = {"a": P[6], "b": P[5], "c": P[1], "d": P[0], "e": P[4]}


def osso(cv: Canvas, x0: int, y0: int, x1: int, y1: int, claro: str, escuro: str) -> None:
    """Osso longo: haste de 1 px com as epífises de 2x2 nas pontas."""
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(n + 1):
        x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
        cv.set(x, y, claro)
        cv.set(x, y + 1, escuro)
    for x, y in ((x0, y0), (x1, y1)):
        rect(cv, x - 1, y - 1, 2, 2, claro)
        cv.set(x, y + 1, escuro)


# ------------------------------------------------------------------ nichos (lóculos)
def nichos() -> Canvas:
    cv = Canvas(256, 112)
    alvenaria(cv, 6011, 14, (14, 40), TONS_FUNDO, SH, alturas=[14, 12, 16, 14, 12, 16, 13, 15])
    r = rng(6012)
    for fila, (y, dx) in enumerate(((10, 0), (66, 23))):
        for k in range(6):
            x = 3 + dx + k * 43 + r.randint(-2, 2)
            w, h = 37 - r.randrange(5), 22
            # Moldura: lintel de laje e ombreiras (fundo: no máximo P[3]).
            wrect(cv, x - 2, y - 3, w + 4, 3, P[2])
            wrect(cv, x - 2, y - 3, w + 4, 1, P[3])
            wrect(cv, x - 2, y, 2, h, P[2])
            wrect(cv, x + w, y, 2, h, P[1])
            wrect(cv, x - 2, y + h, w + 4, 2, P[2])
            wrect(cv, x - 2, y + h + 1, w + 4, 1, P[1])
            # Vão: cantos de cima arredondados, fundo mais escuro embaixo.
            wrect(cv, x, y, w, h, P[1])
            wrect(cv, x, y + h - 6, w, 6, SH)
            wset(cv, x, y, P[2]); wset(cv, x + w - 1, y, P[2])
            wrect(cv, x, y, w, 1, M[1])
            kind = r.choice((0, 0, 1, 1, 2, 3))
            if kind == 0:                                   # ossos e crânio
                for b in range(3):
                    bx, by = x + 3 + r.randrange(10), y + h - 3 - b * 2
                    for i in range(r.randint(12, 20)):
                        wset(cv, bx + i, by, P[3] if i % 9 else P[4])
                    wset(cv, bx, by - 1, P[4]); wset(cv, bx + 1, by - 1, P[3])
                cx = x + 20 + r.randrange(8)
                for j, row in enumerate(CRANIO.strip("\n").split("\n")):
                    for i, ch in enumerate(row):
                        if ch != ".":
                            wset(cv, cx + i, y + h - 9 + j, CRANIO_LEG_FUNDO[ch])
            elif kind == 1:                                 # laje selada com inscrição
                wrect(cv, x + 1, y + 1, w - 2, h - 1, P[2])
                wrect(cv, x + 1, y + 1, w - 2, 1, P[3])
                wrect(cv, x + w - 2, y + 2, 1, h - 2, P[1])
                for li in range(r.randint(1, 3)):
                    lx = x + 6
                    while lx < x + w - 7:
                        sw = r.randint(1, 4)
                        wrect(cv, lx, y + 6 + li * 4, sw, 1, P[1])
                        lx += sw + r.randint(1, 2)
                # racha diagonal
                rx, ry = x + 8 + r.randrange(18), y + 2
                for _ in range(h - 4):
                    wset(cv, rx, ry, P[1]); ry += 1
                    if r.random() < 0.4:
                        rx += 1
            elif kind == 2:                                 # laje quebrada, metade caída
                wrect(cv, x + 1, y + 1, 14, h - 1, P[2])
                wrect(cv, x + 1, y + 1, 14, 1, P[3])
                for j in range(h - 1):
                    wset(cv, x + 15 + (j % 3 == 0), y + 1 + j, P[1])
                for i in range(6):
                    wset(cv, x + 20 + i * 2, y + h - 1, P[2])
                    wset(cv, x + 21 + i * 2, y + h - 2, P[1])
            # kind 3: vazio
    umidade(cv, 6013, 10, (6, 20), musgo=4)
    return cv


# ------------------------------------------------------------------ ossuário (parede de ossos)
def ossos() -> Canvas:
    cv = Canvas(64, 56)
    wrect(cv, 0, 0, 64, 56, P[1])
    r = rng(6021)
    for fila in range(2):
        y = fila * 28
        # Fileira de crânios (10 px) entre duas fiadas de ossos.
        for k in range(8):
            x = k * 8 + (4 if fila else 0)
            for j, row in enumerate(CRANIO.strip("\n").split("\n")):
                for i, ch in enumerate(row):
                    if ch != ".":
                        c = CRANIO_LEG_FUNDO[ch]
                        if r.random() < 0.15 and ch == "b":
                            c = P[3]
                        wset(cv, x + 1 + i, y + 2 + j, c)
        wrect(cv, 0, y + 9, 64, 1, SH)
        # Pontas de ossos longos empilhados (vistas de frente): pares de nós 2x2.
        for linha in range(3):
            yy = y + 10 + linha * 6
            off = (linha % 2) * 3
            for k in range(11):
                x = k * 6 + off + r.randrange(2)
                c, cl = (P[3], P[4]) if r.random() < 0.7 else (P[2], P[3])
                wrect(cv, x, yy + 1, 2, 2, c); wrect(cv, x + 3, yy + 1, 2, 2, c)
                wset(cv, x, yy + 1, cl); wset(cv, x + 3, yy + 1, cl)
                wrect(cv, x + 2, yy + 2, 1, 1, P[2])
                wrect(cv, x, yy + 3, 5, 1, P[1] if r.random() < 0.5 else P[2])
    return cv


# ------------------------------------------------------------------ teto e aberturas
def contorno_teto(w: int, seed: int, base: int, var: int) -> list[int]:
    """Altura da borda de baixo da rocha por coluna, com volta (último casa com o primeiro)."""
    r = rng(seed)
    pts = [base + r.randint(-var, var) for _ in range(w // 8)]
    out = []
    for x in range(w):
        a, b = pts[(x // 8) % len(pts)], pts[(x // 8 + 1) % len(pts)]
        t = (x % 8) / 8
        out.append(round(a + (b - a) * t))
    return out


def teto() -> Canvas:
    cv = Canvas(128, 40)
    borda = contorno_teto(128, 6031, 18, 7)
    r = rng(6032)
    for x in range(128):
        for y in range(borda[x]):
            c = M[1] if bayer(x, y) < 0.35 + 0.02 * (borda[x] - y) else P[1]
            cv.set(x, y, c if y < borda[x] - 3 else M[2])
        cv.set(x, borda[x] - 1, M[2] if r.random() < 0.7 else M[3])  # aresta úmida
        cv.set(x, borda[x], SH)
    for _ in range(11):                                           # pingentes
        x = r.randrange(1, 127)
        n = r.choice((2, 3, 4, 5, 7, 9, 12, 16))
        for k in range(n):
            cv.set(x, borda[x] + k, M[2] if k < n - 2 else M[3])
            if k < n // 3:
                cv.set(x + 1, borda[x] + k, M[1])
        if r.random() < 0.6:
            cv.set(x, borda[x] + n + 1, M[4])                     # gota
    return cv


def abertura(luz: bool) -> Canvas:
    cv = Canvas(64, 40)
    borda = contorno_teto(64, 6041, 26, 4)
    for x in range(64):
        for y in range(borda[x]):
            cv.set(x, y, P[1] if bayer(x, y) < 0.5 else M[1])
        cv.set(x, borda[x] - 1, M[3])
        cv.set(x, borda[x], SH)
    # Boca do poço: um vão oval que vai até o topo.
    for y in range(0, 34):
        meia = 15 + round(6 * math.sin(min(1.0, y / 30) * math.pi / 2))
        for x in range(32 - meia, 32 + meia):
            if luz:
                t = 1 - y / 34
                c = O[3] if t > 0.7 and bayer(x, y) < (t - 0.7) * 3 else (M[5] if t > 0.4 and bayer(x, y) < t else M[4])
                if abs(x - 32) > meia - 3:
                    c = M[3]
            else:
                c = SH if abs(x - 32) < meia - 3 else M[1]
            cv.set(x, y, c)
        cv.set(32 - meia - 1, y, P[2]); cv.set(32 + meia, y, P[1])
    return cv


def buraco() -> Canvas:
    """Boca de um poço no piso: a pedra lascada nas beiradas e o escuro que desce."""
    cv = Canvas(64, 64)
    r = rng(6045)
    for y in range(64):
        for x in range(64):
            borda = min(x, 63 - x)
            c = SH
            if borda < 4:
                c = P[2] if borda < 2 else P[1]
            elif borda < 9 and bayer(x, y) < (9 - borda) / 10:
                c = M[1]
            cv.set(x, y, c)
    for x in range(64):                       # beirada do lajeado quebrada em cima
        if min(x, 63 - x) < 7 + r.randrange(4):
            for y in range(0, 2 + r.randrange(3)):
                cv.set(x, y, P[4] if y == 0 else P[3])
    return cv


def feixe() -> Canvas:
    cv = Canvas(48, 32)
    for y in range(32):
        for x in range(48):
            d = abs(x - 23.5) / 24
            dens = 0.5 if d < 0.45 else 0.25 if d < 0.75 else 0.1
            if bayer(x, y) < dens:
                cv.set(x, y, O[3] if d < 0.45 else M[5])
    return cv


# ------------------------------------------------------------------ piso, plataformas, degraus
def piso_topo() -> Canvas:
    cv = Canvas(32, 12)
    rect(cv, 0, 0, 32, 1, P[5])
    rect(cv, 0, 1, 32, 2, P[4])
    rect(cv, 0, 3, 32, 1, P[3])
    for x in (13, 29):                       # juntas do lajeado
        rect(cv, x, 0, 1, 4, P[2])
        cv.set(x + 1, 0, P[4])
    rect(cv, 0, 4, 32, 7, P[3])
    for x0, w in ((0, 9), (11, 12), (25, 5)):
        rect(cv, x0, 4, w, 1, P[4]) if w > 6 else None
        rect(cv, x0 + w, 4, 2, 7, P[1])
        rect(cv, x0, 9, w, 2, P[2])
    for x in (4, 18, 27):
        cv.set(x, 2, P[3])
    rect(cv, 0, 11, 32, 1, P[1])
    return cv


def piso() -> Canvas:
    cv = Canvas(64, 64)
    alvenaria(cv, 6051, 16, (20, 34), [(P[2], P[3], P[1]), (P[2], P[3], P[1]), (M[2], M[3], M[1])], M[1])
    umidade(cv, 6052, 5, (4, 10))
    return cv


def fundo_lascado(cv: Canvas, y0: int, seed: int, wrap: bool = True) -> None:
    """Lado de baixo irregular de uma laje, de y0 até a borda da peça (pedras soltas)."""
    r = rng(seed)
    alt = [r.randint(0, cv.h - y0) for _ in range(cv.w // 4)]
    for x in range(cv.w):
        a = alt[(x // 4) % len(alt)]
        for y in range(y0, y0 + a):
            cv.set(x, y, P[2] if y < y0 + a - 1 else P[1])
        if a:
            cv.set(x, y0, P[1])


def plataforma() -> Canvas:
    cv = Canvas(32, 16)
    rect(cv, 0, 0, 32, 1, P[5])
    rect(cv, 0, 1, 32, 2, P[4])
    rect(cv, 0, 3, 32, 6, P[3])
    for x in (15,):
        rect(cv, x, 0, 1, 10, P[1])
        cv.set(x + 1, 0, P[4])
    rect(cv, 0, 7, 32, 2, P[2])
    rect(cv, 0, 9, 32, 1, P[1])
    for x in (5, 22, 27):
        cv.set(x, 5, P[2]); cv.set(x + 1, 5, P[2])
    fundo_lascado(cv, 10, 6061)
    return cv


def ponta(lado: str) -> Canvas:
    base = SAIDA["plataforma.png"]
    cv = Canvas(6, 16)
    for y in range(16):
        for x in range(6):
            src = base.get(x if lado == "e" else 26 + x, y)
            dist = x if lado == "e" else 5 - x                 # distância à ponta
            corte = {0: 3, 1: 1, 2: 0}.get(dist, 0)             # canto de cima arredondado
            fundo = 9 - (2 - dist) * 2 if dist < 3 else 16      # lado de baixo afinando
            if y < corte or y > fundo or src is None:
                continue
            c = src
            if dist == 0 or (y == corte and dist < 2):
                c = P[4] if y < 3 else P[1] if lado == "d" else P[3]
            cv.set(x, y, c)
    return cv


def degrau() -> Canvas:
    cv = Canvas(32, 72)
    rect(cv, 0, 0, 32, 1, P[5])
    rect(cv, 0, 1, 32, 2, P[4])
    rect(cv, 0, 3, 32, 1, P[2])
    alvenaria_local = Canvas(32, 56)
    alvenaria(alvenaria_local, 6071, 14, (12, 22), [(P[3], P[4], P[2]), (P[2], P[3], P[1]), (P[2], P[3], P[1])], P[1])
    for y in range(56):
        for x in range(32):
            c = alvenaria_local.get(x, y)
            cv.set(x, 4 + y, shift(c, -1) if y >= 28 and c != P[1] else c)   # mais escuro embaixo
    fundo_lascado(cv, 60, 6072)
    return cv


def pilar_baixo() -> Canvas:
    cv = Canvas(16, 32)
    for k in range(2):
        y = k * 16
        rect(cv, 0, y, 16, 14, P[3])
        rect(cv, 0, y, 2, 14, P[4])
        rect(cv, 12, y, 4, 14, P[2])
        rect(cv, 15, y, 1, 14, P[1])
        rect(cv, 0, y, 16, 1, P[4])
        rect(cv, 0, y + 14, 16, 2, M[1])
        cv.set(5 + k * 4, y + 6, P[2]); cv.set(6 + k * 4, y + 6, P[2])
    return cv


def pilastra() -> Canvas:
    cv = Canvas(24, 56)
    for k in range(2):
        y = k * 28
        w = 24 if k == 0 else 20                  # blocos alternados (amarração)
        rect(cv, 0, y, w, 26, P[3])
        rect(cv, 0, y, w, 1, P[4])
        rect(cv, 0, y, 3, 26, P[4])
        rect(cv, w - 5, y + 1, 5, 25, P[2])
        rect(cv, w - 1, y, 1, 26, P[1])
        rect(cv, 0, y + 26, 24, 2, M[1])
        if k:
            rect(cv, 20, y, 4, 26, M[2])
    for y, x in ((8, 9), (37, 7), (44, 14)):
        cv.set(x, y, P[2]); cv.set(x + 1, y, P[2]); cv.set(x, y - 1, P[4])
    for y in range(3, 50):                        # escorrido
        if y % 17 < 11:
            escurece(cv, 11, y)
    return cv


# ------------------------------------------------------------------ arcos
def anel(cv: Canvas, cx: float, cy: float, r_ext: float, r_int: float, n: int, seed: int) -> None:
    """Aduelas de um arco pleno (metade de cima de um anel)."""
    r = rng(seed)
    cores = [(P[3], P[4]), (P[4], P[5]), (P[3], P[4])]
    for y in range(int(cy - r_ext) - 1, int(cy) + 1):
        for x in range(int(cx - r_ext) - 1, int(cx + r_ext) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if dy > 0.5 or not (r_int <= d < r_ext):
                continue
            ang = math.atan2(-dy, dx)                      # 0 a pi
            k = int(ang / math.pi * n)
            frac = (ang / math.pi * n) % 1
            face, luz = cores[k % 3] if k != n // 2 else (P[5], P[6])     # fecho mais claro
            c = face
            if frac < 0.08 or frac > 0.94:
                c = P[1]                                     # junta
            elif d > r_ext - 1.5:
                c = luz if dx < 0 else P[2]
            elif d < r_int + 1.2:
                c = P[2]
            cv.set(x, y, c)
    del r


def ombreira(cv: Canvas, x: int, y0: int, y1: int, w: int, seed: int) -> None:
    r = rng(seed)
    y = y0
    while y < y1:
        h = r.randint(12, 16)
        h = min(h, y1 - y)
        rect(cv, x, y, w, h - 1, P[3])
        rect(cv, x, y, w, 1, P[4])
        rect(cv, x, y, 2, h - 1, P[4])
        rect(cv, x + w - 2, y + 1, 2, h - 2, P[2])
        rect(cv, x, y + h - 1, w, 1, P[1])
        y += h


def vao_escuro(cv: Canvas, cx: float, cy: float, r: float, y1: int, x0: int, x1: int) -> None:
    """Interior de um vão: escuro, mais fundo no meio; a espessura da parede à esquerda."""
    for y in range(int(cy - r), y1):
        for x in range(x0, x1):
            if y < cy and math.hypot(x + 0.5 - cx, y + 0.5 - cy) >= r:
                continue
            fundo = abs(x + 0.5 - cx) / r
            c = SH if fundo < 0.55 else M[1]
            if x < x0 + 5 and y > cy - r * 0.6:
                c = P[2] if x < x0 + 3 else P[1]             # espessura da parede (lado iluminado)
            cv.set(x, y, c)


def arco() -> Canvas:
    cv = Canvas(96, 120)
    cx, cy = 48, 50
    vao_escuro(cv, cx, cy, 34, 120, 14, 82)
    # chão do corredor que some no escuro
    for y in range(112, 120):
        for x in range(14, 82):
            cv.set(x, y, P[2] if bayer(x, y) < (y - 110) / 10 else M[1])
    anel(cv, cx, cy, 48, 34, 11, 6081)
    ombreira(cv, 0, cy, 120, 14, 6082)
    ombreira(cv, 82, cy, 120, 14, 6083)
    # impostas
    rect(cv, 0, cy - 1, 16, 3, P[4]); rect(cv, 0, cy + 1, 16, 1, P[2])
    rect(cv, 80, cy - 1, 16, 3, P[4]); rect(cv, 80, cy + 1, 16, 1, P[2])
    return cv


def arcada_fundo() -> Canvas:
    cv = Canvas(96, 144)
    cx, cy = 48, 46
    # Galeria recuada: piso, arcos ao longe, tudo frio e baixo.
    for y in range(12, 144):
        for x in range(12, 84):
            if y < cy and math.hypot(x + 0.5 - cx, y + 0.5 - cy) >= 36:
                continue
            c = M[1]
            if y > 120:
                c = M[2] if bayer(x, y) < (y - 120) / 24 else M[1]
            cv.set(x, y, c)
    # Dois arcos menores ao fundo (perspectiva), em M[2].
    for (ax, ar) in ((48, 22), (48, 14)):
        ay = cy + 30 - ar
        for y in range(int(ay - ar), 122):
            for x in range(ax - ar - 4, ax + ar + 4):
                d = math.hypot(x + 0.5 - ax, y + 0.5 - ay)
                fora = (y < ay and d >= ar) or (y >= ay and abs(x + 0.5 - ax) >= ar)
                borda = (y < ay and ar <= d < ar + 3) or (y >= ay and ar <= abs(x + 0.5 - ax) < ar + 3)
                if borda and cv.get(x, y) is not None:
                    cv.set(x, y, M[2] if ar > 15 else M[3])
                elif not fora and ar < 15:
                    cv.set(x, y, SH)
                del fora
    anel(cv, cx, cy, 48, 36, 11, 6091)
    for c in range(96):                         # aduelas do arco cego um degrau mais escuras (L4)
        for y in range(144):
            v = cv.get(c, y)
            if v in (P[3], P[4], P[5], P[6]):
                cv.set(c, y, shift(v, -1))
    ombreira(cv, 0, cy, 144, 12, 6092)
    ombreira(cv, 84, cy, 144, 12, 6093)
    for c in range(96):
        for y in range(cy, 144):
            v = cv.get(c, y)
            if (c < 12 or c >= 84) and v in (P[3], P[4], P[2]):
                cv.set(c, y, shift(v, -1))
    return cv


def nicho() -> Canvas:
    cv = Canvas(40, 48)
    cx, cy = 20, 18
    vao_escuro(cv, cx, cy, 13, 42, 7, 33)
    for x in range(7, 33):
        cv.set(x, 41, P[2])                       # fundo do nicho
    anel(cv, cx, cy, 20, 13, 7, 6101)
    ombreira(cv, 0, cy, 42, 7, 6102)
    ombreira(cv, 33, cy, 42, 7, 6103)
    rect(cv, 0, 42, 40, 3, P[4]); rect(cv, 0, 42, 40, 1, P[5]); rect(cv, 0, 45, 40, 3, P[2])
    rect(cv, 0, 47, 40, 1, P[1])
    # cera escorrida do peitoril
    for x, n in ((11, 3), (12, 2), (26, 4), (27, 2)):
        rect(cv, x, 45, 1, n, O[3])
    return cv


# ------------------------------------------------------------------ ferro e madeira
def grade(cv: Canvas, x0: int, y0: int, w: int, h: int, passo: int = 7) -> None:
    for x in range(x0 + 2, x0 + w - 1, passo):
        rect(cv, x, y0, 2, h, T[2])
        rect(cv, x, y0, 1, h, T[3])
        cv.set(x + 2, y0 + 1, T[1]) if x + 2 < x0 + w else None
        cv.set(x, y0 + h, T[3]); cv.set(x + 1, y0 + h, T[2])       # ponta
        for y in range(y0 + 2, y0 + h, 9):                         # ferrugem
            if (x + y) % 3 == 0:
                cv.set(x + 1, y, TC[1])
    for y in (y0 + 6, y0 + h // 2, y0 + h - 8):
        rect(cv, x0 + 1, y, w - 2, 2, T[2])
        rect(cv, x0 + 1, y, w - 2, 1, T[4])
        for x in range(x0 + 2, x0 + w - 1, passo):
            cv.set(x, y, T[5]); cv.set(x + 1, y + 1, T[1])       # rebites


def portao_atalho() -> Canvas:
    cv = Canvas(64, 96)
    cx, cy = 32, 34
    vao_escuro(cv, cx, cy, 22, 96, 10, 54)
    # pista visual do outro lado: degraus subindo no escuro
    for k in range(4):
        rect(cv, 30 + k * 6, 92 - k * 6, 24 - k * 6, 1, M[2])
    grade(cv, 10, 14, 44, 80)
    anel(cv, cx, cy, 32, 22, 9, 6111)
    ombreira(cv, 0, cy, 96, 10, 6112)
    ombreira(cv, 54, cy, 96, 10, 6113)
    # corrente do contrapeso
    for y in range(cy, 70):
        cv.set(57, y, T[3] if y % 3 else T[2])
    return cv


def moldura_cela(cv: Canvas, seed: int) -> None:
    ombreira(cv, 0, 10, 72, 8, seed)
    ombreira(cv, 48, 10, 72, 8, seed + 1)
    rect(cv, 0, 0, 56, 10, P[3]); rect(cv, 0, 0, 56, 1, P[4]); rect(cv, 0, 9, 56, 1, P[1])
    rect(cv, 0, 1, 3, 8, P[4]); rect(cv, 52, 1, 4, 8, P[2])
    for x in (18, 37):
        rect(cv, x, 1, 1, 8, P[1])


def cela() -> Canvas:
    cv = Canvas(56, 72)
    for y in range(10, 72):
        for x in range(8, 48):
            cv.set(x, y, SH if 14 < x < 44 else M[1])
    for x in range(8, 48):                                         # palha lá dentro
        if bayer(x, 70) < 0.5:
            cv.set(x, 70, O[1])
        cv.set(x, 71, TC[0])
    rect(cv, 8, 10, 4, 62, P[2])
    moldura_cela(cv, 6121)
    grade(cv, 8, 10, 40, 61, passo=6)
    return cv


def cela_porta() -> Canvas:
    cv = Canvas(56, 72)
    moldura_cela(cv, 6131)
    # porta de tábuas verticais
    for x in range(8, 48):
        k = (x - 8) // 8
        c = TC[1] if k % 2 else TC[0]
        for y in range(10, 72):
            cv.set(x, y, c)
        if (x - 8) % 8 == 0:
            rect(cv, x, 10, 1, 62, P[1])
        elif (x - 8) % 8 == 1:
            rect(cv, x, 10, 1, 62, TC[2])
    for y in range(14, 72, 11):                                    # veios
        cv.set(13 + y % 5, y, P[1]); cv.set(30 + y % 3, y + 3, P[1])
    for y in (18, 44, 64):                                         # chapas de ferro
        rect(cv, 8, y, 40, 3, T[2]); rect(cv, 8, y, 40, 1, T[3]); rect(cv, 8, y + 3, 40, 1, P[1])
        for x in range(11, 47, 8):
            cv.set(x, y + 1, T[5])
    # postigo gradeado
    rect(cv, 22, 24, 12, 10, SH)
    rect(cv, 21, 23, 14, 1, T[3]); rect(cv, 21, 34, 14, 1, T[1])
    for x in (24, 28, 32):
        rect(cv, x, 24, 1, 10, T[3])
    # aldraba
    rect(cv, 41, 50, 3, 3, T[3]); cv.set(42, 53, T[2]); cv.set(42, 54, T[2])
    return cv


def corrente() -> Canvas:
    cv = Canvas(6, 12)
    for (x, y, c, l) in ((1, 0, T[2], T[4]),):
        del x, y, c, l
    # elo de frente (oval 4x7) e elo de lado (2x5)
    for y in range(0, 7):
        cv.set(1, y, T[4] if 1 <= y <= 4 else T[3])
        cv.set(4, y, T[2])
    cv.set(2, 0, T[3]); cv.set(3, 0, T[3]); cv.set(2, 6, T[2]); cv.set(3, 6, T[1])
    for y in range(6, 12):
        cv.set(2, y, T[3]); cv.set(3, y, T[1])
    return cv


def corda() -> Canvas:
    """Corda de cânhamo, 4 px de grossura, fios em diagonal com período de 4 px (emenda em y)."""
    cv = Canvas(8, 16)
    # cânhamo (rampa ouro): cada fio é uma faixa diagonal que vai do brilho ao sulco
    tons = (O[3], O[2], O[1], O[0])
    for y in range(16):
        for x in range(2, 6):
            cv.set(x, y, tons[(y - x) % 4])
        if (y - 2) % 4 == 3:
            cv.set(2, y, O[1])                      # borda esquerda (luz do oeste) sem sulco preto
        cv.set(5, y, O[0] if (y - 5) % 4 >= 2 else O[1])   # sombra na borda direita
    return cv


def chave_ponte() -> Canvas:
    """Chave grande de ferro: anel à esquerda, haste e palhetão à direita, brilho no anel."""
    cv = Canvas(16, 9)
    for y in range(7):                              # anel 7x7, furo no meio
        for x in range(7):
            d = (x - 3) ** 2 + (y - 3) ** 2
            if 4 <= d <= 10:
                cv.set(x, y + 1, T[4] if x + y < 5 else (T[2] if x + y > 8 else T[3]))
    cv.set(1, 2, T[6] if len(T) > 6 else T[5])
    for x in range(7, 16):                          # haste
        cv.set(x, 3, T[4]); cv.set(x, 4, T[3]); cv.set(x, 5, T[1])
    for x, h in ((11, 3), (13, 2), (15, 3)):        # palhetão
        for y in range(6, 6 + h):
            cv.set(x, min(y, 8), T[2])
    cv.set(15, 3, T[5])
    return cv


def argola() -> Canvas:
    cv = Canvas(14, 22)
    rect(cv, 3, 0, 8, 6, T[2]); rect(cv, 3, 0, 8, 1, T[3]); rect(cv, 3, 5, 8, 1, T[1])
    cv.set(5, 2, T[5]); cv.set(8, 2, T[5])
    for y in range(6, 14):                              # argola
        a = (y - 6) / 7 * math.pi
        dx = round(4 * math.sin(a))
        cv.set(7 - dx, y, T[4]); cv.set(7 + dx, y, T[2])
    for y in range(14, 18):
        cv.set(7, y, T[3] if y % 2 else T[2])
    for x in range(3, 12):                              # grilhão aberto
        y = 18 + round(2.5 * math.sin((x - 3) / 8 * math.pi))
        cv.set(x, y, T[3]); cv.set(x, y + 1, T[1])
    return cv


# ------------------------------------------------------------------ velas e luz
def chama(cv: Canvas, x: int, y: int, q: int) -> None:
    """Chama de 1–2 px de largura acima de (x, y), quadro q (0–3)."""
    alt = (3, 4, 3, 2)[q]
    lean = (0, 0, 1, -1)[q] if alt > 2 else 0
    for k in range(alt):
        c = G[4] if k == 0 else G[3] if k < alt - 1 else G[2]
        cv.set(x + (lean if k >= alt - 1 else 0), y - 1 - k, c)
    cv.set(x, y, G[2])                                  # pavio aceso


def vela() -> Canvas:
    cv = Canvas(64, 14)
    velas = ((3, 6), (7, 9), (11, 5))
    for q in range(4):
        ox = q * 16
        rect(cv, ox + 1, 12, 14, 2, O[3])               # poça de cera
        rect(cv, ox + 1, 13, 14, 1, P[5])
        for x, h in velas:
            rect(cv, ox + x, 12 - h, 2, h, O[4])
            rect(cv, ox + x + 1, 12 - h + 1, 1, h - 1, O[3])
            cv.set(ox + x + 2, 12 - h // 2, O[3])       # cera escorrida
            fq = (q + x) % 4
            chama(cv, ox + x, 12 - h - 1, fq)
    return cv


def candela() -> Canvas:
    cv = Canvas(48, 24)
    for q in range(4):
        ox = q * 12
        rect(cv, ox + 5, 14, 2, 10, T[2])               # haste presa na parede
        rect(cv, ox + 5, 22, 6, 2, T[2]); cv.set(ox + 10, 21, T[3])
        rect(cv, ox + 2, 13, 8, 2, T[3]); rect(cv, ox + 2, 14, 8, 1, T[1])   # prato
        cv.set(ox + 1, 12, T[3]); cv.set(ox + 10, 12, T[3])
        rect(cv, ox + 5, 6, 2, 7, O[4]); cv.set(ox + 6, 7, O[3]); cv.set(ox + 6, 8, O[3])
        cv.set(ox + 7, 10, O[3])
        chama(cv, ox + 5, 5, q)
    return cv


def halo() -> Canvas:
    cv = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            d = math.hypot(x + 0.5 - 32, y + 0.5 - 32)
            dens = 0.75 if d < 9 else 0.5 if d < 16 else 0.25 if d < 24 else 0.1 if d < 31 else 0
            if bayer(x, y) < dens:
                cv.set(x, y, G[3] if d < 9 else G[2])
    return cv


def luz_vela() -> None:
    """Máscara de luz: marfim com alfa em 5 degraus (núcleo forte, borda fraca). Não é arte
    visível; o Godot multiplica pela cor e energia de cada PointLight2D."""
    from lib.palette import rgba
    N = 128
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    degraus = ((12, 255), (21, 215), (30, 170), (39, 125), (47, 85), (55, 50), (62, 22))
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + 0.5 - N / 2, y + 0.5 - N / 2)
            a = next((al for r, al in degraus if d < r), 0)
            if a:
                img.putpixel((x, y), rgba(RAMPS["pedra"][7], a))
    img.save(OUT / "luz_vela.png")
    print("gerado luz_vela.png 128x128")


# ------------------------------------------------------------------ ossos (props)
def ossario() -> Canvas:
    cv = Canvas(72, 28)
    r = rng(6141)
    # monte: base escura em forma de duna
    for x in range(72):
        top = 27 - round(19 * math.sin(math.pi * (x + 2) / 76) ** 0.8)
        for y in range(top, 28):
            cv.set(x, y, P[2] if bayer(x, y) < 0.6 else P[1])
    # ossos longos atravessados
    for _ in range(26):
        x0 = r.randrange(4, 66)
        top = 27 - round(19 * math.sin(math.pi * (x0 + 2) / 76) ** 0.8)
        y0 = r.randrange(top + 1, 26)
        ang = r.uniform(-0.6, 0.6)
        L = r.randint(7, 13)
        x1, y1 = x0 + round(L * math.cos(ang)), y0 + round(L * math.sin(ang))
        if not (0 < x1 < 71 and 0 < y1 < 27):
            continue
        clr = r.choice((P[4], P[5], P[5]))
        osso(cv, x0, y0, x1, y1, clr, P[3])
    for x, y in ((12, 17), (28, 9), (41, 13), (55, 18), (34, 19), (20, 21)):
        for j, row in enumerate(CRANIO.strip("\n").split("\n")):
            for i, ch in enumerate(row):
                if ch != ".":
                    cv.set(x + i, y + j, CRANIO_LEG[ch])
    for x in range(72):                                       # contraluz fria em cima
        for y in range(28):
            if cv.get(x, y) is not None and cv.get(x, y - 1) is None:
                if cv.get(x, y) in (P[5], P[4]):
                    cv.set(x, y, P[6])
                break
    cv.outline(bottom_dark=False)
    return cv


def cranios() -> Canvas:
    cv = Canvas(32, 10)
    for k, x in enumerate((1, 9, 17, 25)):
        y = 3 + (k % 2)
        for j, row in enumerate(CRANIO.strip("\n").split("\n")):
            for i, ch in enumerate(row):
                if ch != "." and y + j < 10:
                    cv.set(x + i, y + j, CRANIO_LEG[ch])
    osso(cv, 2, 9, 12, 9, P[4], P[3])
    return cv


# ------------------------------------------------------------------ D05, D06, D07
def fissura() -> Canvas:
    cv = Canvas(20, 72)
    r = rng(6151)
    x = 10
    for y in range(72):
        larg = 1 + round(3 * math.sin(math.pi * y / 72))
        for i in range(-larg, larg + 1):
            c = SH
            if abs(i) == larg:
                c = P[1]
            elif abs(i) < larg - 1 and 20 < y < 56 and bayer(x + i, y) < 0.3:
                c = M[3]                              # luz fria lá dentro
            cv.set(x + i, y, c)
        cv.set(x - larg - 1, y, M[3])                 # borda lascada que pega luz
        if r.random() < 0.3:
            x += r.choice((-1, 1))
            x = max(5, min(14, x))
    return cv


def deposito() -> Canvas:
    cv = Canvas(48, 26)
    # arca pequena
    rect(cv, 22, 12, 22, 13, TC[1]); rect(cv, 22, 12, 22, 1, TC[2]); rect(cv, 22, 12, 1, 13, TC[2])
    rect(cv, 22, 9, 22, 4, TC[0]); rect(cv, 23, 9, 20, 1, TC[1])
    for x in (26, 38):
        rect(cv, x, 9, 2, 16, T[2]); cv.set(x, 10, T[4])
    rect(cv, 32, 15, 3, 3, T[3]); cv.set(33, 16, SH)
    cv.set(44, 24, O[3]); cv.set(45, 25, O[2]); cv.set(43, 25, O[2])   # moedas caídas
    # duas urnas
    for (cx, h, c0, c1, c2) in ((7, 20, TC[1], TC[2], TC[3]), (16, 14, TC[0], TC[1], TC[2])):
        top = 25 - h
        for y in range(top, 25):
            t = (y - top) / h
            meia = round(2 + 4 * math.sin(math.pi * min(1, t * 1.1)))
            if y < top + 3:
                meia = 2
            for x in range(cx - meia, cx + meia + 1):
                cv.set(x, y, c2 if x < cx - meia + 2 else c0 if x > cx + meia - 2 else c1)
        rect(cv, cx - 3, top, 7, 1, c1)
    cv.outline(bottom_dark=False)
    return cv


def trapo() -> Canvas:
    cv = Canvas(14, 30)
    cv.set(6, 0, T[4]); cv.set(7, 0, T[2]); cv.set(6, 1, T[2])
    fim = (24, 28, 26, 29, 23, 27, 25, 28, 22, 26, 27, 24)
    for x in range(1, 13):
        for y in range(2, fim[x - 1]):
            dobra = (x + y // 7) % 4
            c = IM[3] if dobra == 0 else IM[2] if dobra < 3 else IM[1]
            if y < 4:
                c = IM[3]
            cv.set(x, y, c)
    for x, y in ((4, 12), (9, 17), (5, 21)):
        cv.set(x, y, P[1])                       # furos
    cv.outline(bottom_dark=False)
    return cv


def palha() -> Canvas:
    cv = Canvas(40, 6)
    r = rng(6161)
    for _ in range(46):
        x, y = r.randrange(1, 37), r.randrange(1, 5)
        L = r.randint(2, 5)
        for i in range(L):
            cv.set(x + i, min(5, y + (i // 3)), r.choice((O[1], O[1], O[2], TC[1])))
    return cv


SIMBOLO = """
..aaa..
.a...a.
a..b..a
a.bbb.a
a..b..a
.a...a.
..aaa..
"""
"""Símbolo fictício dos almanasianos: anel com um olho/semente no centro (não é cruz
nem letra; não lembra culto cristão real)."""


def simbolo(cv: Canvas, x: int, y: int, a: str, b: str) -> None:
    cv.stamp(SIMBOLO, {"a": a, "b": b}, x, y)


def mesa_ritual() -> Canvas:
    cv = Canvas(96, 36)
    # tampo
    rect(cv, 0, 6, 96, 6, P[3]); rect(cv, 0, 6, 96, 1, P[5]); rect(cv, 0, 7, 96, 1, P[4])
    rect(cv, 0, 11, 96, 1, P[1])
    # dois blocos de apoio
    for x in (8, 66):
        rect(cv, x, 12, 22, 24, P[2]); rect(cv, x, 12, 3, 24, P[3]); rect(cv, x + 19, 12, 3, 24, P[1])
        rect(cv, x, 23, 22, 1, M[1])
    # pano ritual caído na frente
    for x in range(30, 66):
        fim = 26 + (x * 7 % 5)
        for y in range(8, fim):
            c = PU[2] if (x // 4) % 3 else PU[1]
            if y < 10:
                c = PU[3]
            cv.set(x, y, c)
        cv.set(x, fim - 2, O[1]); cv.set(x, fim - 1, O[2] if x % 2 else O[1])     # barra
    simbolo(cv, 44, 14, O[2], O[3])
    rect(cv, 0, 6, 96, 1, P[5])
    cv.outline(bottom_dark=False)
    return cv


def manuscritos() -> Canvas:
    cv = Canvas(24, 10)
    # códice aberto
    rect(cv, 10, 4, 13, 5, O[4]); rect(cv, 16, 4, 1, 5, O[3]); rect(cv, 10, 9, 13, 1, TC[1])
    for y in (5, 7):
        rect(cv, 11, y, 4, 1, P[3]); rect(cv, 18, y, 4, 1, P[3])
    cv.set(12, 6, IM[4])
    # rolos
    for (x, y) in ((1, 6), (3, 3)):
        rect(cv, x, y, 7, 3, O[3]); rect(cv, x, y, 7, 1, O[4]); cv.set(x, y + 1, O[2]); cv.set(x + 7, y + 1, O[2])
    cv.outline(bottom_dark=False)
    return cv


def pilar() -> Canvas:
    cv = Canvas(24, 16)
    for x in range(24):
        c = P[4] if x < 3 else P[3] if x < 15 else P[2] if x < 21 else P[1]
        for y in range(16):
            cv.set(x, y, c)
    rect(cv, 0, 15, 24, 1, P[2])
    for x in (9, 17):
        cv.set(x, 6, P[2]); cv.set(x, 7, P[2])
    return cv


def capitel() -> Canvas:
    cv = Canvas(36, 14)
    rect(cv, 0, 0, 36, 4, P[3]); rect(cv, 0, 0, 36, 1, P[4]); rect(cv, 0, 3, 36, 1, P[1])   # ábaco
    for y in range(4, 14):                                  # almofada que afina até o fuste
        meia = 18 - round((y - 4) * 0.6)
        for x in range(18 - meia, 18 + meia):
            c = P[4] if x < 18 - meia + 3 else P[2] if x > 18 + meia - 6 else P[3]
            cv.set(x, y, c)
    for x in range(8, 28, 6):
        cv.set(x, 7, P[2]); cv.set(x, 8, P[2])
    rect(cv, 6, 12, 24, 2, P[2]); rect(cv, 6, 12, 24, 1, P[4])
    return cv


def base_coluna() -> Canvas:
    cv = Canvas(32, 10)
    rect(cv, 4, 0, 24, 3, P[3]); rect(cv, 4, 0, 24, 1, P[4]); rect(cv, 4, 2, 24, 1, P[2])
    rect(cv, 0, 3, 32, 7, P[3]); rect(cv, 0, 3, 32, 1, P[4]); rect(cv, 0, 3, 3, 7, P[4])
    rect(cv, 26, 4, 6, 6, P[2]); rect(cv, 0, 9, 32, 1, P[1])
    return cv


def estandarte() -> Canvas:
    cv = Canvas(22, 60)
    rect(cv, 0, 0, 22, 2, TC[1]); rect(cv, 0, 0, 22, 1, TC[2]); cv.set(0, 2, TC[0]); cv.set(21, 2, TC[0])
    fim = [54, 57, 59, 56, 58, 55, 58, 59, 57, 54, 56, 58, 59, 55, 57, 58, 56, 59]
    for x in range(2, 20):
        for y in range(2, fim[x - 2]):
            c = PU[2] if (x + 1) % 6 else PU[1]
            if x < 4:
                c = PU[3]
            cv.set(x, y, c)
        cv.set(x, 6, O[1]); cv.set(x, 46, O[1])
    simbolo(cv, 8, 20, O[2], O[3])
    for y in (12, 34, 40):
        cv.set(10, y, O[1]); cv.set(11, y, O[1])
    cv.outline(bottom_dark=False)
    return cv


# ------------------------------------------------------------------ main
def escurecer_tudo(cv: Canvas, n: int = 1) -> Canvas:
    """Peça de fundo (L4): tudo n degraus mais escuro na própria rampa."""
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.get(x, y)
            if c is not None:
                cv.set(x, y, shift(c, -n))
    return cv


def main() -> None:
    pecas = [
        ("parede.png", parede), ("nichos.png", nichos), ("ossos.png", ossos), ("teto.png", teto),
        ("abertura.png", lambda: abertura(False)), ("abertura_luz.png", lambda: abertura(True)),
        ("buraco.png", buraco), ("feixe.png", feixe), ("piso_topo.png", piso_topo), ("piso.png", piso),
        ("plataforma.png", plataforma), ("plataforma_e.png", lambda: ponta("e")),
        ("plataforma_d.png", lambda: ponta("d")), ("degrau.png", degrau), ("pilar_baixo.png", pilar_baixo),
        ("pilastra.png", pilastra), ("arco.png", arco), ("arcada_fundo.png", arcada_fundo), ("nicho.png", nicho),
        ("portao_atalho.png", portao_atalho), ("cela.png", cela), ("cela_porta.png", cela_porta),
        ("corrente.png", corrente), ("argola.png", argola), ("vela.png", vela), ("candela.png", candela),
("ossario.png", ossario), ("cranios.png", cranios), ("fissura.png", fissura),
        ("deposito.png", deposito), ("trapo.png", trapo), ("palha.png", palha),
        ("mesa_ritual.png", mesa_ritual), ("manuscritos.png", manuscritos), ("pilar.png", lambda: escurecer_tudo(pilar())),
        ("capitel.png", lambda: escurecer_tudo(capitel())), ("base_coluna.png", lambda: escurecer_tudo(base_coluna())), ("estandarte.png", estandarte),
        ("corda.png", corda), ("chave_ponte.png", chave_ponte),
    ]
    so = None
    if "--so" in sys.argv:
        so = set(sys.argv[sys.argv.index("--so") + 1].split(","))
    for nome, fn in pecas:
        if so is None or nome in so:
            salvar(nome, fn())
    if so is None:
        luz_vela()
    if "--folha" in sys.argv:
        folha()


def folha() -> None:
    """Prancha de revisão: todas as peças sobre um fundo de parede, 3x."""
    W = 640
    x = y = 8
    linha = 0
    pos = []
    for nome, cv in SAIDA.items():
        if x + cv.w + 8 > W:
            x, y = 8, y + linha + 10
            linha = 0
        pos.append((nome, x, y))
        x += cv.w + 8
        linha = max(linha, cv.h)
    H = y + linha + 8
    img = Image.new("RGBA", (W, H))
    par = SAIDA["parede.png"].to_image()
    for yy in range(0, H, par.height):
        for xx in range(0, W, par.width):
            img.paste(par, (xx, yy))
    for nome, px, py in pos:
        im = SAIDA[nome].to_image()
        img.alpha_composite(im, (px, py))
    img = img.resize((W * 3, H * 3), Image.NEAREST)
    out = ROOT / "docs/screenshots/a06_kit_x3.png"
    img.save(out)
    print("folha", out)


if __name__ == "__main__":
    main()
