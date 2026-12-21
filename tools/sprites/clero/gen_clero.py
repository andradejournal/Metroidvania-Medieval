#!/usr/bin/env python3
"""Papa e Patriarca: base de sprite e animação (rascunho, rodada 2).

Proporções tiradas do Niketas (elenco V3/V4): célula 96x80, pés na linha 79,
cabeça de ~9 px, rosto de 6–8 px, luz quente a oeste (esquerda) e fria por cima.

Montagem por PARTES a partir de um esqueleto de pontos:
- cabeça, mãos e livro são mapas de pixel em ASCII (um caractere = material + tom);
- vestes e braços são polígonos sombreados (borda oeste clara, leste e barra em
  sombra) com dobras desenhadas como linhas;
- cada quadro de animação redesenha as partes com o esqueleto movido: nada é
  esticado nem deformado.

As cores vêm das rampas da paleta do elenco V3 (lida de
tools/sprites/elenco_v3/raster.js). A versão _e é gerada espelhada aqui, nunca
com flip_h no jogo.

Uso: python3 tools/sprites/clero/gen_clero.py
"""
import json, math, re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
RASTER = ROOT / 'tools/sprites/elenco_v3/raster.js'
W, H = 96, 80

# ── paleta do elenco (mesma ordem de raster.js) ─────────────────────────────
_hex = re.search(r"const palette='([0-9a-f ]+)'", RASTER.read_text()).group(1).split()
PAL = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in _hex]

# rampas: do mais escuro (contorno) ao mais claro
RAMP = {
	'pele':     [4, 5, 6, 7, 8, 9, 10],
	'vermelho': [12, 13, 14, 15, 16, 17, 18],
	'branco':   [40, 35, 36, 37, 38, 39, 11],
	'marfim':   [40, 41, 42, 43, 44, 45, 46],
	'ouro':     [25, 26, 27, 28, 29, 30, 31],
	'azul':     [32, 33, 34, 53, 54, 55, 56],
	'escuro':   [0, 1, 2, 3, 40, 41, 42],         # cabelo e barba escuros
	'tinta':    [0, 1, 2, 3, 4],
}


def scan(pts):
	"""Pixels cujo centro cai dentro do polígono."""
	mask = set()
	ys = [p[1] for p in pts]
	for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
		cy = y + .5
		xs = []
		for i in range(len(pts)):
			(x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
			if (y0 <= cy < y1) or (y1 <= cy < y0):
				xs.append(x0 + (cy - y0) * (x1 - x0) / (y1 - y0))
		xs.sort()
		for a, b in zip(xs[::2], xs[1::2]):
			for x in range(int(math.ceil(a - .5)), int(math.floor(b - .5)) + 1):
				if 0 <= x < W:
					mask.add((x, y))
	return mask


# ── tela por partes ─────────────────────────────────────────────────────────
class Canvas:
	def __init__(self):
		self.c = [[None] * W for _ in range(H)]      # (material, nível, parte)
		self.part = 0

	def inside(self, x, y):
		return 0 <= x < W and 0 <= y < H

	def px(self, x, y, mat, lv, part=None):
		x, y = int(round(x)), int(round(y))
		if self.inside(x, y):
			r = RAMP[mat]
			self.c[y][x] = (mat, max(0, min(len(r) - 1, lv)), self.part if part is None else part)

	def line(self, a, b, mat, lv):
		(x0, y0), (x1, y1) = a, b
		n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
		for k in range(n + 1):
			self.px(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, mat, lv)

	def poly(self, pts, mat, base, shade=True, folds=(), top=True, vgrad=False):
		"""Preenche e sombreia: borda oeste clara, leste em sombra, topo um
		degrau mais claro (céu), barra escurecida, dobras como linhas."""
		self.part += 1
		mask = scan(pts)
		rows = {}
		for x, y in mask:
			lo, hi = rows.get(y, (x, x))
			rows[y] = (min(lo, x), max(hi, x))
		y0, y1 = min(rows), max(rows)
		for x, y in mask:
			lv = base
			if shade:
				lo, hi = rows[y]
				w = hi - lo
				t = (x - lo) / w if w >= 3 else .5
				if w >= 3:
					if t < .16: lv += 1
					elif t > .86: lv -= 2
					elif t > .62: lv -= 1
				if top and (x, y - 1) not in mask and (x, y - 2) not in mask:
					lv += 1
				if vgrad and y > y0 + .72 * (y1 - y0) and t > .3:
					lv -= 1
			self.px(x, y, mat, lv)
		for f in folds:          # dobra: sombra com fio de luz a oeste
			for (a, b) in zip(f, f[1:]):
				n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
				for k in range(n + 1):
					x = int(round(a[0] + (b[0] - a[0]) * k / n)); y = int(round(a[1] + (b[1] - a[1]) * k / n))
					if (x, y) in mask and self.c[y][x][2] == self.part:
						self.px(x, y, mat, self.c[y][x][1] - 1)
						if (x - 1, y) in mask and self.c[y][x - 1][2] == self.part and (x - 1, y) not in f:
							self.px(x - 1, y, mat, min(base + 1, self.c[y][x - 1][1] + 1))
		return mask

	def shade(self, pts, d, part):
		"""Escurece (d < 0) ou clareia uma região de uma parte já desenhada."""
		for x, y in scan(pts):
			v = self.c[y][x]
			if v and v[2] == part:
				self.px(x, y, v[0], v[1] + d, part)

	def bitmap(self, rows, ox, oy, legend):
		"""Mapa ASCII: cada caractere vira (material, tom); '.' é vazio."""
		self.part += 1
		for j, row in enumerate(rows):
			for i, ch in enumerate(row):
				if ch in legend:
					mat, lv = legend[ch]
					self.px(ox + i, oy + j, mat, lv)

	def finish(self, no_outline=()):
		"""Contorno colorido: borda da silhueta no tom mais escuro do próprio
		material; a parte da frente ganha um degrau de sombra onde encosta."""
		out = [row[:] for row in self.c]
		for y in range(H):
			for x in range(W):
				v = self.c[y][x]
				if not v or v[0] in no_outline:
					continue
				nb = [self.c[y + dy][x + dx] if self.inside(x + dx, y + dy) else None
				      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
				if any(n is None for n in nb):
					out[y][x] = (v[0], 0, v[2])
				elif any(n[2] < v[2] and n[0] not in no_outline for n in nb):
					out[y][x] = (v[0], max(1, v[1] - 1), v[2])
		img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
		for y in range(H):
			for x in range(W):
				v = out[y][x]
				if v:
					img.putpixel((x, y), PAL[RAMP[v[0]][v[1]]] + (255,))
		return img


# ── esqueleto e movimento ───────────────────────────────────────────────────
def pose(**k):
	p = dict(bob=0, breath=0, sway=0, foot_f=0, foot_b=0, lag=0,
	         arm='rest', staff=True, lean=0)
	p.update(k)
	return p


def dy_of(p, y):
	"""Respiração sobe ombros e cabeça; o passo baixa o corpo; pés fixos."""
	if y >= 70:
		return 0
	return p['bob'] + (p['breath'] if y < 40 else 0)


def dx_of(p, y, hem=False):
	dx = p['lean'] * (70 - y) / 50 if y < 70 else 0
	if hem and y >= 58:
		dx += (p['sway'] + p['lag']) * (y - 58) / 20
	return dx


def T(p, pts, hem=False):
	return [(x + dx_of(p, y, hem), y + dy_of(p, y)) for x, y in pts]


def at(p, x, y):
	return (int(round(x + dx_of(p, y))), int(round(y + dy_of(p, y))))


def feet(c, p, mat, back_x, front_x):
	"""Sapatos que aparecem sob a barra; o passo move a ponta, não o corpo."""
	bx, fx = back_x + p['foot_b'], front_x + p['foot_f']
	lb = 1 if p['foot_b'] > p['foot_f'] + 2 else 0
	lf = 1 if p['foot_f'] > p['foot_b'] + 2 else 0
	c.poly([(bx, 77 - lb), (bx + 5, 77 - lb), (bx + 6, 80 - lb), (bx, 80 - lb)], mat, 2, top=False)
	c.poly([(fx, 77 - lf), (fx + 5, 77 - lf), (fx + 7, 80 - lf), (fx, 80 - lf)], mat, 3, top=False)


def limb(c, a, b, w, mat, lv):
	"""Segmento de membro com espessura w (polígono, não linha)."""
	(x0, y0), (x1, y1) = a, b
	L = math.hypot(x1 - x0, y1 - y0) or 1
	nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
	c.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], mat, lv, top=False)


ARM = {   # cotovelo e mão, relativos ao ombro
	'staff':   ((1, 10), (6, 13)),
	'book':    ((1, 10), (4, 9)),
	'join':    ((1, 10), (4, 13)),
	'raise1':  ((4, 8), (7, 3)),
	'raise2':  ((5, 4), (7, -3)),
	'cross_v': ((5, 6), (7, 2)),
	'cross_h': ((5, 4), (9, -1)),
	'rest':    ((0, 12), (2, 18)),
}

HANDS = {
	# punho fechado (o báculo passa pelo meio)
	'fist': (['.ss', 'sSs', 'rsr', '.rq'], 1, 1),
	# bênção latina e grega: dois dedos erguidos, palma para fora
	'bless': (['.Ss', '.Ss', 'sSs.', 'sSsr', '.rq'], 1, 3),
	# mãos postas, vistas de lado
	'join': (['.S', 'sS', 'sSs', 'sSr', '.rq'], 1, 3),
}
HAND_LEG = {'S': ('pele', 5), 's': ('pele', 4), 'r': ('pele', 3), 'q': ('pele', 2)}


def hand_of(kind):
	if kind.startswith(('raise', 'cross')):
		return 'bless'
	return 'join' if kind == 'join' else 'fist'


def arm(c, p, upper, fore, shoulder, kind, cuff=None, lv=4):
	"""Braço da frente: manga de cima, antebraço (outra veste), punho e mão."""
	(ex, ey), (hx, hy) = ARM[kind]
	sx, sy = shoulder
	S = at(p, sx, sy)
	E = (S[0] + ex, S[1] + ey)
	Hd = (S[0] + hx, S[1] + hy)
	limb(c, S, E, 4, upper, lv)
	limb(c, E, Hd, 3, fore, lv)
	if cuff:
		k = .7
		limb(c, (E[0] + (Hd[0] - E[0]) * k, E[1] + (Hd[1] - E[1]) * k), Hd, 4, cuff, 4)
	rows, ox, oy = HANDS[hand_of(kind)]
	c.bitmap(rows, Hd[0] - ox, Hd[1] - oy, HAND_LEG)
	return Hd


# ── PAPA ────────────────────────────────────────────────────────────────────
# Latino, 1064. Camelauco (gorro cônico branco com aro de ouro; ainda sem
# coroas: a tiara tripla é do séc. XIV), casula vermelha em sino sobre alva
# branca, pálio de lã branca com cruzes escuras, sapatos vermelhos, barba
# branca curta, férula (báculo de cruz).
PAPA_HEAD = [
	'.......Gg',         # y 5
	'......wWWv',
	'.....wWWWvu',
	'.....wWWWvu',
	'....wWWWWvvu',
	'....wWWWWvvu',      # y 10
	'....wWWWWvvu',
	'...wWWWWWvvuu',
	'...wWWWWWWvvu',
	'...gGGGGGGGGgk',
	'...kggggggggk',     # y 15
	'...HhjrsSSSSs',
	'...HhjqrsSqqSs',
	'...HhjqrsSSEssr',
	'...HhjqrsSSssr',
	'....hjrrsSSss',     # y 20
	'....jqrsSbBBb',
	'....jqrsbBNBBb',
	'.....qrbBNBBBn',
	'.....qbbBNBBn',
	'......nbBBBn',      # y 25
	'.......nbBn',
]
PAPA_LEG = {
	'G': ('ouro', 5), 'g': ('ouro', 4), 'k': ('ouro', 2),
	'W': ('marfim', 6), 'w': ('marfim', 5), 'v': ('marfim', 4), 'u': ('marfim', 3),
	'S': ('pele', 4), 's': ('pele', 3), 'r': ('pele', 2), 'q': ('pele', 1),
	'E': ('tinta', 0),
	'H': ('branco', 4), 'h': ('branco', 3), 'j': ('branco', 2),
	'N': ('branco', 5), 'B': ('branco', 4), 'b': ('branco', 3), 'n': ('branco', 2),
}


def staff_x(p, shoulder):
	S = at(p, *shoulder)
	return S[0] + ARM['staff'][1][0]


def papa(p):
	c = Canvas()
	feet(c, p, 'vermelho', 40, 51)
	kind = p['arm']
	if p['staff'] and kind == 'staff':       # férula atrás da mão
		sx = staff_x(p, (53, 28))
		top = 13 + dy_of(p, 13)
		c.part += 1
		for y in range(top, 80):
			c.px(sx, y, 'ouro', 3); c.px(sx + 1, y, 'ouro', 2)
		cy = 10 + dy_of(p, 10)
		for y in range(cy - 4, cy + 3):
			c.px(sx, y, 'ouro', 5); c.px(sx + 1, y, 'ouro', 3)
		for x in range(sx - 2, sx + 4):
			c.px(x, cy - 2, 'ouro', 5); c.px(x, cy - 1, 'ouro', 3)
		c.px(sx, cy + 3, 'ouro', 4); c.px(sx + 1, cy + 3, 'ouro', 4)   # nó
	# alva
	c.poly(T(p, [(39, 56), (56, 56), (58, 68), (60, 77), (37, 77), (37, 68)], hem=True), 'branco', 4,
	       top=False, vgrad=True,
	       folds=[T(p, [(43, 62), (42, 76)], True), T(p, [(50, 63), (51, 76)], True), T(p, [(55, 66), (57, 76)], True)])
	# casula em sino, mais longa atrás; dobras caem do braço para trás
	cas = [(46, 25), (55, 26), (58, 30), (60, 38), (59, 47), (55, 57), (50, 62), (44, 65), (37, 66),
	       (35, 58), (35, 46), (37, 34), (41, 28)]
	m = c.poly(T(p, cas, hem=True), 'vermelho', 3, vgrad=True,
	           folds=[T(p, [(40, 32), (38, 44), (37, 56), (38, 64)], True),
	                  T(p, [(45, 34), (43, 46), (42, 57), (42, 64)], True),
	                  T(p, [(57, 45), (53, 52), (49, 58), (46, 63)], True),
	                  T(p, [(58, 40), (55, 48), (51, 55)], True)])
	cas_part = c.part
	c.shade(T(p, [(52, 40), (60, 41), (57, 51), (50, 58)], True), -1, cas_part)   # sombra sob o braço
	# aurifrígio na barra
	hem = T(p, [(37, 65), (44, 64), (50, 61), (55, 56)], True)
	c.part += 1
	for a, b in zip(hem, hem[1:]):
		c.line(a, b, 'ouro', 3)
	# pálio: aro nos ombros e tira pendente na frente, com cruzes
	c.poly(T(p, [(44, 26), (56, 27), (57, 29), (44, 29)]), 'branco', 4, top=False)
	c.poly(T(p, [(53, 28), (56, 28), (56, 50), (53, 50)]), 'branco', 4, shade=False)
	for cy in (33, 42):
		x, y = at(p, 54, cy)
		c.line((x, y - 1), (x, y + 1), 'tinta', 2); c.line((x - 1, y), (x + 1, y), 'tinta', 2)
	x, y = at(p, 54, 50)
	c.line((x, y), (x + 1, y), 'tinta', 3)
	# cabeça (mapa ASCII)
	hx, hy = at(p, 44, 16)
	c.bitmap(PAPA_HEAD, hx, hy - 11, PAPA_LEG)
	# braço: casula no braço, manga da alva no antebraço
	arm(c, p, 'vermelho', 'branco', (53, 28), kind, lv=4)
	return c.finish(no_outline=('ouro', 'tinta'))


# ── PATRIARCA ───────────────────────────────────────────────────────────────
# Constantinopla, 1064. Cabeça descoberta (mitra só depois de 1453), cabelo
# e barba longos, escuros e grisalhos; felônio índigo com cruzes de ouro
# (polystaurion); omofório branco largo com cruzes; sticharion marfim com
# galões de ouro e epimanikia (punhos de ouro); báculo em tau; Evangeliário.
PATRIARCA_HEAD = [
	'.....kKKKKk',        # y 12
	'...kKKYKKKKk',
	'..kKKYKKKKKKk',
	'..xKYKKKKkSSs',
	'..xKYKKkrsSSSs',     # y 16
	'..xKYKkqrsSqqs',
	'..xKYKkqrsSSEss',
	'..xKYKkqrsSSssr',
	'..xKYKkrrsSSss',
	'..xKYKkqrsSDBNb',    # y 21
	'..xKYkkqrDBNBNb',
	'..xKYkkqDBNBBNb',
	'..xkYkkDBNBDBNb',
	'...xkkkBNBDBNBb',
	'...xkkbBNBDBNb',     # y 26
	'....xx.bBNBDBn',
	'.......bNBDBBn',
	'.......nBBNBDn',
	'........bBNBn',
	'........nDBBn',      # y 31
	'.........nBn',
	'..........n',
]
PATRIARCA_LEG = {
	'K': ('escuro', 4), 'k': ('escuro', 3), 'x': ('escuro', 2), 'Y': ('escuro', 6),
	'S': ('pele', 4), 's': ('pele', 3), 'r': ('pele', 2), 'q': ('pele', 1),
	'E': ('tinta', 0),
	'N': ('branco', 4), 'B': ('branco', 3), 'b': ('branco', 2), 'n': ('escuro', 4), 'D': ('escuro', 5),
}
LIVRO = [
	'kgggggk',
	'gGGGGGg',
	'gGGrGGg',
	'gGrRrGg',
	'gGGrGGg',
	'gGGGGGg',
	'gGbGbGg',
	'gGGGGGg',
	'kgggggk',
]
LIVRO_LEG = {'k': ('ouro', 1), 'g': ('ouro', 3), 'G': ('ouro', 5),
             'r': ('vermelho', 4), 'R': ('vermelho', 6), 'b': ('azul', 5)}


def patriarca(p):
	c = Canvas()
	feet(c, p, 'escuro', 41, 51)
	kind = p['arm']
	if p['staff'] and kind == 'staff':       # báculo em tau atrás da mão
		sx = staff_x(p, (52, 29))
		ty = 11 + dy_of(p, 11)
		c.part += 1
		for y in range(ty, 80):
			c.px(sx, y, 'ouro', 2); c.px(sx + 1, y, 'ouro', 1)
		for x in range(sx - 3, sx + 5):
			c.px(x, ty, 'ouro', 5); c.px(x, ty + 1, 'ouro', 3)
		for x in (sx - 3, sx + 4):
			c.px(x, ty - 1, 'ouro', 4)
		c.px(sx, ty - 1, 'ouro', 5); c.px(sx + 1, ty - 1, 'ouro', 4)
		c.px(sx, ty + 5, 'ouro', 4); c.px(sx + 1, ty + 5, 'ouro', 3)   # nó
	# sticharion com potamoi (faixas de ouro)
	c.poly(T(p, [(39, 60), (56, 60), (58, 70), (60, 77), (37, 77), (37, 68)], hem=True), 'marfim', 4,
	       top=False, vgrad=True,
	       folds=[T(p, [(44, 66), (43, 76)], True), T(p, [(51, 67), (53, 76)], True)])
	st = c.part
	c.part += 1
	a, b = T(p, [(37, 74), (59, 74)], hem=True)
	c.line(a, b, 'ouro', 4)
	a, b = T(p, [(37, 75), (59, 75)], hem=True)
	c.line(a, b, 'ouro', 2)
	# felônio: sino até a canela
	fel = [(45, 25), (55, 26), (58, 31), (60, 40), (58, 50), (55, 61), (49, 67), (42, 70), (36, 69),
	       (34, 58), (35, 44), (37, 33), (41, 27)]
	m = c.poly(T(p, fel, hem=True), 'azul', 3, vgrad=True,
	           folds=[T(p, [(40, 33), (38, 48), (38, 68)], True), T(p, [(45, 37), (44, 54), (44, 69)], True),
	                  T(p, [(57, 46), (52, 56), (48, 66)], True)])
	fel_part = c.part
	c.shade(T(p, [(51, 40), (60, 41), (57, 52), (50, 60)], True), -1, fel_part)
	# polystaurion: grade de cruzinhas de ouro, só onde cabem inteiras
	c.part += 1
	for gy in range(32, 70, 7):
		for gx in range(36 + (gy // 7) % 2 * 3, 60, 6):
			x, y = at(p, gx, gy)
			ok = all(c.c[y + dy][x + dx] and c.c[y + dy][x + dx][2] == fel_part
			         for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, 2)))
			if ok:
				lv = c.c[y][x][1]
				g = 3 if lv >= 3 else 2
				c.px(x, y - 1, 'ouro', g - 1); c.px(x, y + 1, 'ouro', g - 1)
				c.px(x - 1, y, 'ouro', g - 1); c.px(x + 1, y, 'ouro', g - 1); c.px(x, y, 'ouro', g)
	# omofório: largo, cruza o peito e cai até o joelho
	c.poly(T(p, [(43, 27), (56, 28), (58, 32), (44, 31)]), 'branco', 4, top=False)
	c.poly(T(p, [(52, 30), (57, 30), (57, 62), (52, 62)]), 'branco', 4, shade=False)
	for cy in (37, 47, 57):
		x, y = at(p, 54, cy)
		c.line((x, y - 1), (x, y + 2), 'tinta', 3); c.line((x - 1, y), (x + 1, y), 'tinta', 3)
	x, y = at(p, 52, 62)
	c.line((x, y), (x + 5, y), 'tinta', 4)
	# cabeça (mapa ASCII)
	hx, hy = at(p, 43, 16)
	c.bitmap(PATRIARCA_HEAD, hx, hy - 4, PATRIARCA_LEG)
	# Evangeliário no peito (livre)
	if kind == 'book':
		S = at(p, 52, 29)
		bx, by = S[0] + ARM['book'][1][0], S[1] + ARM['book'][1][1]
		c.bitmap(LIVRO, bx - 4, by - 5, LIVRO_LEG)
	arm(c, p, 'azul', 'azul', (52, 29), kind, cuff='ouro', lv=5)
	return c.finish(no_outline=('ouro', 'tinta'))


# ── animações ───────────────────────────────────────────────────────────────
def idle():
	# respiração de 1 px; a barra do tecido acompanha com 1 quadro de atraso
	br = [0, 0, -1, -1, 0, 0]
	lag = [0, 0, 0, 1, 1, 0]
	return [pose(arm='staff', breath=br[i], lag=lag[i] * .6) for i in range(6)]


def walk():
	fr = []
	for i in range(8):
		ph = i / 8 * 2 * math.pi
		s = math.sin(ph)
		fr.append(pose(arm='staff', foot_f=round(3 * s), foot_b=round(-3 * s),
		               bob=1 if abs(s) > .7 else 0, sway=round(1.5 * math.sin(ph + .6)), lean=.6))
	return fr


def bless():
	seq = ['join', 'raise1', 'raise2', 'cross_v', 'cross_h', 'raise2', 'raise1', 'join']
	return [pose(arm=k, staff=False) for k in seq]


ANIMS = {  # nome: (quadros, fps, loop, notas)
	'idle':  (idle, 6, True, 'Respiração de 1 px; a barra acompanha com 1 quadro de atraso.'),
	'walk':  (walk, 8, True, 'Passo curto e solene: só as pontas dos pés saem da barra; corpo baixa 1 px no passo.'),
	'bless': (bless, 8, False, 'Bênção: mãos juntas, ergue a mão, traça a cruz (vertical, horizontal) e volta.'),
}
CHARS = {
	'papa': (papa, 'Papa (Roma, 1064)', 'join'),
	'patriarca': (patriarca, 'Patriarca (Constantinopla, 1064)', 'book'),
}


def mirror(img):
	return img.transpose(Image.FLIP_LEFT_RIGHT)


def check(img, name):
	box = img.getchannel('A').getbbox()
	assert box and box[3] == 80, f'{name}: pés fora da linha 79 ({box})'
	assert box[0] > 0 and box[2] < 96, f'{name}: encosta na borda ({box})'
	return 80 - box[1]


def main():
	for rows in (PAPA_HEAD, PATRIARCA_HEAD):
		assert all(len(r) <= 15 for r in rows)
	for key, (fn, title, livre) in CHARS.items():
		out = ROOT / 'assets/characters' / key
		(out / 'anim').mkdir(parents=True, exist_ok=True)
		statics = {'equipado': fn(pose(arm='staff')), 'livre': fn(pose(arm=livre, staff=False))}
		for k, img in statics.items():
			h = check(img, f'{key}_{k}')
			img.save(out / f'{key}_{k}_d.png'); mirror(img).save(out / f'{key}_{k}_e.png')
			print(f'{key}_{k}: {h} px')
		manifest = {
			'character': title, 'cell': [W, H], 'pivot': [48, 79],
			'sheet_pattern': f'res://assets/characters/{key}/anim/{key}_{{anim}}_{{dir}}.png',
			'layout': 'Faixa horizontal, células 96x80, pivô (48,79). Folhas _d e _e. Gerado por tools/sprites/clero/gen_clero.py.',
			'placeholders': {k: [f'res://assets/characters/{key}/{key}_{k}_{d}.png' for d in 'de'] for k in statics},
			'animations': {},
		}
		for name, (seq, fps, loop, notes) in ANIMS.items():
			frames = [fn(p) for p in seq()]
			sheet = Image.new('RGBA', (W * len(frames), H))
			msheet = Image.new('RGBA', sheet.size)
			for i, f in enumerate(frames):
				check(f, f'{key}_{name}[{i}]')
				sheet.paste(f, (W * i, 0)); msheet.paste(mirror(f), (W * i, 0))
			sheet.save(out / 'anim' / f'{key}_{name}_d.png')
			msheet.save(out / 'anim' / f'{key}_{name}_e.png')
			manifest['animations'][name] = {'frames': len(frames), 'fps': fps, 'loop': loop,
			                                'placeholder': 'equipado', 'notes': notes}
		(ROOT / 'data/animations' / f'{key}.json').write_text(json.dumps(manifest, ensure_ascii=False, indent='\t') + '\n')
	preview()


def preview():
	"""Prévias: estáticos ao lado do Niketas e todas as folhas."""
	A = ROOT / 'assets/characters'
	row = [A / 'niketas/niketas_livre_d.png',
	       A / 'papa/papa_equipado_d.png', A / 'papa/papa_livre_d.png',
	       A / 'patriarca/patriarca_equipado_d.png', A / 'patriarca/patriarca_livre_d.png']
	img = Image.new('RGBA', (96 * len(row), 80), PAL[34] + (255,))
	for i, p in enumerate(row):
		img.alpha_composite(Image.open(p).convert('RGBA'), (96 * i, 0))
	sheets = [Image.open(A / key / 'anim' / f'{key}_{name}_d.png') for key in CHARS for name in ANIMS]
	big = Image.new('RGBA', (max(max(s.width for s in sheets), img.width), 80 * (1 + len(sheets))), PAL[34] + (255,))
	big.alpha_composite(img, (0, 0))
	for i, s in enumerate(sheets):
		big.alpha_composite(s, (0, 80 * (i + 1)))
	big.resize((big.width * 3, big.height * 3), Image.NEAREST).save(ROOT / 'docs/screenshots/clero_base_x3.png')
	img.resize((img.width * 6, 480), Image.NEAREST).save(ROOT / 'docs/screenshots/clero_estatico_x6.png')
	print('prévias: docs/screenshots/clero_{estatico_x6,base_x3}.png')


if __name__ == '__main__':
	main()
