"""Converte as pranchas de props do cais (assets/source/props_cais/*.webp) em
pixel art na escala e nas cores do cais V3.

As pranchas são imagens grandes que imitam pixel art, com fundo transparente. Para cada
prop o script:
  1. acha o prop na prancha (faixas vazias separam linhas e colunas da grade);
  2. usa o alfa da prancha como recorte (as pranchas já vêm sem fundo), cortando
     a borda semitransparente e a franja clara para não sobrar halo;
  3. reduz para a altura (ou largura) definida em PROPS, bloco a bloco: um pixel
     do jogo fica opaco se pelo menos metade do bloco for opaca, e a cor é a moda
     das cores do bloco já trazidas para a paleta (sem média borrada);
  4. ajusta o tom para a luz do cais (contraste, sombras puxadas para o roxo);
  5. contorna a silhueta com o tom mais escuro da própria rampa, como no elenco V3.

Paleta: as cores do cais V3 (lidas de tools/sprites/elenco_v3/cais*.js) mais as
cores das poses estáticas do elenco V3. Como o cais e o elenco, ela fica fora de
tools/lib/palette.py (exceção aceita pelo dono do projeto). Nenhum hex solto aqui.

Uso: python3 tools/environment/props_cais_v3.py [--folha]
  Saída: assets/environment/props/cais_v3/<nome>.png
  --folha também grava docs/screenshots/props_cais_v3_folha_x3.png (revisão).
"""
from __future__ import annotations

import glob
import math
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/source/props_cais"
OUT = ROOT / "assets/environment/props/cais_v3"

# Grade de cada prancha, linha a linha. Tamanho: ("h", px) ou ("w", px) no jogo.
# Personagens têm 62–77 px; Niketas ~70. Props um pouco estilizados para menos.
PROPS: dict[str, list[list[tuple[str, str, int]]]] = {
	"1.webp": [
		[("cabeco_ferro", "h", 20), ("cabeco_madeira", "h", 20), ("ancora", "h", 40), ("poste_corda", "h", 30)],
		[("escada_mao", "h", 56), ("barraca", "h", 70), ("carroca_mao", "w", 62), ("rampa_tabuas", "w", 70)],
		[("poste_roldana", "h", 54), ("lanterna_parede", "h", 30), ("rede_pendurada", "h", 30), ("pilha_tabuas", "w", 50)],
		[("guindaste", "h", 96), ("barco", "w", 104), ("barco_quebrado", "w", 100), ("escadaria_pedra", "h", 68)],
	],
	"2.webp": [
		[("caixa_pequena", "h", 16), ("caixa_alta", "h", 28), ("caixa_pano", "h", 20), ("caixa_quebrada", "h", 17), ("caixas_empilhadas", "h", 34)],
		[("barril", "h", 24), ("barril_deitado", "h", 20), ("barril_quebrado", "h", 22), ("anfora", "h", 30), ("anfora_oliveira", "h", 24)],
		[("anfora_tampada", "h", 30), ("anfora_quebrada", "h", 13), ("saco", "h", 20), ("saco_graos", "h", 18), ("sacos_empilhados", "h", 20)],
		[("corda_enrolada", "h", 16), ("corda_solta", "h", 12), ("rede_enrolada", "h", 16), ("cesto_peixes", "h", 18), ("cesto_vazio", "h", 16)],
	],
}

# Ajuste de luz: o cais é um entardecer quente com sombras roxas.
CONTRASTE = 1.18      # em torno do meio-tom, em L*
SOMBRA_ROXA = 6.0     # quanto puxar b* para o azul nas sombras (L* < 45)
LUZ_QUENTE = 4.0      # quanto puxar b* para o amarelo nas luzes (L* > 65)
SATURACAO = 1.25      # a madeira das pranchas é acinzentada; a do cais é quente
AQUECER = 3.0         # a* extra (puxa o marrom-oliva para o marrom-avermelhado)

# Ajuste por prop: (valor, saturação, tinta a*, tinta b*). A escadaria é jogável e fica no plano da
# cantaria do cais, que é roxa e escura; clara e esverdeada como na prancha, destoava.
AJUSTE: dict[str, tuple[float, float, float, float]] = {
	"escadaria_pedra": (0.74, 0.3, 5.0, -11.0),
}
SEM_AJUSTE = (1.0, 1.0, 0.0, 0.0)


# ------------------------------------------------------------------ cor
def _lin(c: float) -> float:
	c /= 255.0
	return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _f(t: float) -> float:
	return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116


_lab_cache: dict[tuple[int, int, int], tuple[float, float, float]] = {}


def lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
	v = _lab_cache.get(rgb)
	if v is None:
		r, g, b = (_lin(x) for x in rgb)
		x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
		y = 0.2126 * r + 0.7152 * g + 0.0722 * b
		z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
		fx, fy, fz = _f(x), _f(y), _f(z)
		v = (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))
		_lab_cache[rgb] = v
	return v


def load_palette() -> list[tuple[int, int, int]]:
	cores: set[tuple[int, int, int]] = set()
	for js in sorted((ROOT / "tools/sprites/elenco_v3").glob("cais*.js")):
		for h in re.findall(r"0x([0-9a-fA-F]{6})\b", js.read_text()):
			n = int(h, 16)
			cores.add((n >> 16, (n >> 8) & 255, n & 255))
	poses = glob.glob(str(ROOT / "assets/characters/*/*_d.png")) + [p for p in glob.glob(str(ROOT / "assets/enemies/**/*_d.png"), recursive=True) if "/anim/" not in p]
	for p in sorted(poses):
		im = Image.open(p).convert("RGBA")
		for r, g, b, a in im.getdata():
			if a:
				cores.add((r, g, b))
	return sorted(cores)


class Mapper:
	def __init__(self, pal: list[tuple[int, int, int]]):
		self.pal = pal
		self.labs = [lab(c) for c in pal]
		self.cache: dict[tuple[int, int, int], int] = {}
		self.ajuste = SEM_AJUSTE

	def set_ajuste(self, ajuste: tuple[float, float, float, float]) -> None:
		if ajuste != self.ajuste:
			self.ajuste, self.cache = ajuste, {}

	def graded(self, rgb: tuple[int, int, int]) -> tuple[float, float, float]:
		L, a, b = lab(rgb)
		valor, sat, ta, tb = self.ajuste
		L = max(0.0, min(100.0, (50 + (L - 50) * CONTRASTE) * valor))
		k = max(0.0, min(1.0, (75 - L) / 35))   # a tinta some nas luzes, que ficam quentes
		a, b = a * SATURACAO * sat + ta * k, b * SATURACAO * sat + tb * k
		if b > 4 and a > -4:   # só tons quentes (madeira, corda, barro)
			a += AQUECER
		if L < 45:
			b -= SOMBRA_ROXA * (45 - L) / 45
			a += SOMBRA_ROXA * 0.4 * (45 - L) / 45
		elif L > 65:
			b += LUZ_QUENTE * (L - 65) / 35
		return L, a, b

	def index(self, rgb: tuple[int, int, int]) -> int:
		i = self.cache.get(rgb)
		if i is None:
			L, a, b = self.graded(rgb)
			best, bd = 0, 1e9
			for k, (L2, a2, b2) in enumerate(self.labs):
				# Valor pesa mais que matiz: preserva a leitura de luz e sombra.
				d = 1.6 * (L - L2) ** 2 + (a - a2) ** 2 + (b - b2) ** 2
				if d < bd:
					best, bd = k, d
			self.cache[rgb] = i = best
		return i

	def darker(self, i: int) -> int:
		"""Cor de contorno: a mais próxima de 55% do valor, mesmo matiz."""
		L, a, b = self.labs[i]
		t = (L * 0.5, a * 0.7, b * 0.7)
		best, bd = i, 1e9
		for k, (L2, a2, b2) in enumerate(self.labs):
			if L2 >= L - 4:
				continue
			d = 2 * (t[0] - L2) ** 2 + (t[1] - a2) ** 2 + (t[2] - b2) ** 2
			if d < bd:
				best, bd = k, d
		return best


# ------------------------------------------------------------------ máscara
def build_mask(im: Image.Image) -> bytearray:
	"""1 = prop, 0 = fundo. As pranchas já trazem alfa; a borda suave (alfa < 50%)
	sai, e pixels quase brancos que sobraram do recorte também (evita o halo)."""
	out = bytearray(im.width * im.height)
	for i, (r, g, b, a) in enumerate(im.getdata()):
		if a >= 128 and not (a < 224 and min(r, g, b) > 215):
			out[i] = 1
	return out


def bands(profile: list[int], n: int, min_gap: int) -> list[tuple[int, int]]:
	"""Acha n faixas ocupadas separadas por vãos vazios (os maiores vãos vencem)."""
	runs, start = [], None
	for i, v in enumerate(profile + [0]):
		if v and start is None:
			start = i
		elif not v and start is not None:
			runs.append([start, i])
			start = None
	# Junta as faixas pelos vãos menores até sobrar n.
	while len(runs) > n:
		gaps = [(runs[k + 1][0] - runs[k][1], k) for k in range(len(runs) - 1)]
		_, k = min(gaps)
		runs[k][1] = runs[k + 1][1]
		del runs[k + 1]
	if len(runs) != n:
		raise SystemExit(f"esperava {n} faixas, achei {len(runs)}")
	return [tuple(r) for r in runs]


def erode(mask: bytearray, w: int, h: int, n: int) -> bytearray:
	m = mask
	for _ in range(n):
		o = bytearray(m)
		for y in range(h):
			for x in range(w):
				i = y * w + x
				if m[i] and (x == 0 or y == 0 or x == w - 1 or y == h - 1 or not (m[i - 1] and m[i + 1] and m[i - w] and m[i + w])):
					o[i] = 0
		m = o
	return m


# ------------------------------------------------------------------ redução
def convert(crop: Image.Image, mask: bytearray, mapper: Mapper, axis: str, size: int) -> Image.Image:
	w, h = crop.size
	scale = (h / size) if axis == "h" else (w / size)
	tw, th = max(1, round(w / scale)), max(1, round(h / scale))
	core = erode(mask, w, h, 2)   # cor só de dentro: sem a franja clara do fundo
	px = crop.load()
	out_idx: list[int | None] = [None] * (tw * th)
	for ty in range(th):
		y0, y1 = int(ty * h / th), max(int(ty * h / th) + 1, int((ty + 1) * h / th))
		for tx in range(tw):
			x0, x1 = int(tx * w / tw), max(int(tx * w / tw) + 1, int((tx + 1) * w / tw))
			total = opaque = 0
			votes: Counter[int] = Counter()
			edge_votes: Counter[int] = Counter()
			# Centro do bloco pesa mais: mantém linhas finas centradas.
			cx, cy = (x0 + x1 - 1) / 2, (y0 + y1 - 1) / 2
			rad = max(x1 - x0, y1 - y0) / 2 + 0.5
			for y in range(y0, y1):
				for x in range(x0, x1):
					total += 1
					i = y * w + x
					if not mask[i]:
						continue
					opaque += 1
					k = mapper.index(px[x, y][:3])
					wgt = 1.0 + 1.0 * (1 - max(abs(x - cx), abs(y - cy)) / rad)
					if mapper.labs[k][0] < 30:
						wgt *= 1.35   # o traço escuro da arte original não pode sumir
					(votes if core[i] else edge_votes)[k] += wgt
			if opaque * 2 >= total:
				v = votes or edge_votes
				out_idx[ty * tw + tx] = v.most_common(1)[0][0]
	# Contorno: borda da silhueta vira o tom escuro da própria cor.
	final = list(out_idx)
	for ty in range(th):
		for tx in range(tw):
			k = out_idx[ty * tw + tx]
			if k is None:
				continue
			border = any(
				not (0 <= nx < tw and 0 <= ny < th) or out_idx[ny * tw + nx] is None
				for nx, ny in ((tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1))
			)
			if border and mapper.labs[k][0] > 22:
				final[ty * tw + tx] = mapper.darker(k)
	img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
	o = img.load()
	for ty in range(th):
		for tx in range(tw):
			k = final[ty * tw + tx]
			if k is not None:
				o[tx, ty] = mapper.pal[k] + (255,)
	# Pixels soltos (1 px sem vizinho opaco) saem.
	for ty in range(th):
		for tx in range(tw):
			if o[tx, ty][3] and not any(
				0 <= tx + dx < tw and 0 <= ty + dy < th and o[tx + dx, ty + dy][3]
				for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
			):
				o[tx, ty] = (0, 0, 0, 0)
	return img


def process_sheet(name: str, grid: list[list[tuple[str, str, int]]], mapper: Mapper) -> dict[str, Image.Image]:
	im = Image.open(SRC / name).convert("RGBA")
	w, h = im.size
	mask = build_mask(im)
	rows = bands([sum(mask[y * w:(y + 1) * w]) > 2 for y in range(h)], len(grid), 8)
	res = {}
	for (ry0, ry1), row in zip(rows, grid):
		colp = [sum(mask[y * w + x] for y in range(ry0, ry1)) > 1 for x in range(w)]
		cols = bands(colp, len(row), 8)
		for (cx0, cx1), (pname, axis, size) in zip(cols, row):
			# Bbox apertado dentro da célula.
			ys = [y for y in range(ry0, ry1) if any(mask[y * w + x] for x in range(cx0, cx1))]
			y0, y1 = ys[0], ys[-1] + 1
			cw, ch = cx1 - cx0, y1 - y0
			sub = bytearray(cw * ch)
			for y in range(ch):
				sub[y * cw:(y + 1) * cw] = mask[(y0 + y) * w + cx0:(y0 + y) * w + cx1]
			crop = im.crop((cx0, y0, cx1, y1))
			mapper.set_ajuste(AJUSTE.get(pname, SEM_AJUSTE))
			res[pname] = convert(crop, sub, mapper, axis, size)
			print(f"  {pname:20s} {res[pname].width:3d}x{res[pname].height:<3d} (fonte {cw}x{ch})")
	return res


def contact_sheet(props: dict[str, Image.Image]) -> None:
	"""Folha de revisão: props sobre a cantaria do cais, ao lado de Niketas."""
	cant = Image.open(ROOT / "assets/environment/cais_jogavel/cantaria_topo.png").convert("RGBA")
	sky = Image.open(ROOT / "assets/environment/cais_jogavel/ceu_mar.png").convert("RGBA")
	nik = Image.open(ROOT / "assets/characters/niketas/niketas_equipado_d.png").convert("RGBA")
	W, H = 640, 720
	sheet = Image.new("RGBA", (W, H))
	sheet.alpha_composite(sky, (0, 0))
	sheet.alpha_composite(sky, (0, 360))
	x, base, line_h = 4, 110, 118
	items = [("niketas", nik)] + list(props.items())
	for _, img in items:
		if x + img.width > W - 4:
			x, base = 4, base + line_h
		for cx in range(0, W, cant.width):
			sheet.alpha_composite(cant, (cx, base))
		sheet.alpha_composite(img, (x, base - img.height))
		x += img.width + 5
	sheet = sheet.crop((0, 0, W, min(H, base + 14)))
	dst = ROOT / "docs/screenshots/props_cais_v3_folha_x3.png"
	sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(dst)
	print("folha:", dst.relative_to(ROOT))


def toldo_com_cruz(img: Image.Image, mapper: Mapper) -> None:
	"""Barraca: a prancha traz uma águia bicéfala no centro do toldo, proibida como
	símbolo dominante (ART_DIRECTION). O dono escolheu trocá-la por uma cruz."""
	px = img.load()
	box = (42, 8, 61, 19)   # área da águia no PNG de 85x70
	pano = {k for k in range(len(mapper.pal)) if mapper.labs[k][0] >= 75 and mapper.labs[k][1] < 16}
	# Apaga a águia: cada pixel fora do pano copia o pano mais próximo na mesma linha.
	for y in range(box[1], box[3]):
		linha = [px[x, y] for x in range(box[0] - 6, box[2] + 6)]
		claros = [p for p in linha if p[3] and mapper.pal.index(p[:3]) in pano]
		for x in range(box[0], box[2]):
			p = px[x, y]
			if p[3] and mapper.pal.index(p[:3]) not in pano:
				px[x, y] = claros[(x + y) % len(claros)]
	# Cruz grega com as pontas alargadas, no vermelho do elenco (o mais saturado).
	verm = max(range(len(mapper.pal)), key=lambda k: mapper.labs[k][1] if 30 <= mapper.labs[k][0] <= 50 else -99)
	cor = mapper.pal[verm] + (255,)
	cx, cy = 51, 13
	for d in range(-3, 4):
		px[cx + d, cy] = cor
		px[cx, cy + d] = cor
	for d in (-1, 1):
		px[cx + d, cy - 3] = px[cx + d, cy + 3] = cor
		px[cx - 3, cy + d] = px[cx + 3, cy + d] = cor


def main() -> None:
	pal = load_palette()
	print(f"paleta V3: {len(pal)} cores")
	mapper = Mapper(pal)
	OUT.mkdir(parents=True, exist_ok=True)
	allp: dict[str, Image.Image] = {}
	for name, grid in PROPS.items():
		print(name)
		allp.update(process_sheet(name, grid, mapper))
	toldo_com_cruz(allp["barraca"], mapper)
	for pname, img in allp.items():
		img.save(OUT / f"{pname}.png")
	print(f"{len(allp)} props em {OUT.relative_to(ROOT)}")
	if "--folha" in sys.argv:
		contact_sheet(allp)


if __name__ == "__main__":
	main()
