#!/usr/bin/env python3
"""Gera a fonte bitmap do jogo (Imago Pixel) no formato BMFont (.fnt + .png).

    python3 tools/fonts/gen_pixel_font.py

Fonte desenhada pixel a pixel para a tela interna de 640x360. Uma fonte
vetorial a 8 px perde letras e acentos; esta não.

Grade da célula (linha 0 = topo):
  0-1   acentos de maiúsculas
  3-9   maiúsculas, dígitos e hastes (7 px); linha de base no fim da linha 9
  2-3   acentos de minúsculas
  5-9   altura-x das minúsculas (5 px)
  10-11 descendentes
Altura de linha: 13 px. O .fnt declara size=8: no Godot use font_size 8
(escala 1:1). Glifos brancos; a cor vem do Label.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_FNT = ROOT / "assets/fonts/imago_pixel.fnt"
OUT_PNG = ROOT / "assets/fonts/imago_pixel_0.png"
PREVIEW = ROOT / "docs/reference/fonte_imago_pixel.png"

LINE_HEIGHT = 13
BASE = 10
SIZE = 8
SPACE_ADVANCE = 3

# Cada glifo: (linha do topo, linhas). '#' = pixel aceso.
G: dict[str, tuple[int, list[str]]] = {}


def glyph(ch: str, top: int, art: str) -> None:
	rows = art.strip("\n").split("\n")
	G[ch] = (top, rows)


def many(top: int, block: str) -> None:
	"""Vários glifos de mesma linha de topo, separados por linha em branco.
	A primeira linha de cada bloco é o caractere."""
	for chunk in block.strip("\n").split("\n\n"):
		lines = chunk.split("\n")
		glyph(lines[0].strip(), top, "\n".join(lines[1:]))


# --- Maiúsculas (topo 3, 7 linhas) -------------------------------------------
many(3, """
A
.###.
#...#
#...#
#####
#...#
#...#
#...#

B
####.
#...#
#...#
####.
#...#
#...#
####.

C
.###.
#...#
#....
#....
#....
#...#
.###.

D
####.
#...#
#...#
#...#
#...#
#...#
####.

E
#####
#....
#....
####.
#....
#....
#####

F
#####
#....
#....
####.
#....
#....
#....

G
.###.
#...#
#....
#.###
#...#
#...#
.####

H
#...#
#...#
#...#
#####
#...#
#...#
#...#

I
###
.#.
.#.
.#.
.#.
.#.
###

J
..###
...#.
...#.
...#.
#..#.
#..#.
.##..

K
#...#
#..#.
#.#..
##...
#.#..
#..#.
#...#

L
#....
#....
#....
#....
#....
#....
#####

M
#...#
##.##
#.#.#
#.#.#
#...#
#...#
#...#

N
#...#
##..#
#.#.#
#..##
#...#
#...#
#...#

O
.###.
#...#
#...#
#...#
#...#
#...#
.###.

P
####.
#...#
#...#
####.
#....
#....
#....

Q
.###.
#...#
#...#
#...#
#.#.#
#..#.
.##.#

R
####.
#...#
#...#
####.
#.#..
#..#.
#...#

S
.####
#....
#....
.###.
....#
....#
####.

T
#####
..#..
..#..
..#..
..#..
..#..
..#..

U
#...#
#...#
#...#
#...#
#...#
#...#
.###.

V
#...#
#...#
#...#
#...#
.#.#.
.#.#.
..#..

W
#...#
#...#
#...#
#.#.#
#.#.#
##.##
#...#

X
#...#
#...#
.#.#.
..#..
.#.#.
#...#
#...#

Y
#...#
#...#
.#.#.
..#..
..#..
..#..
..#..

Z
#####
....#
...#.
..#..
.#...
#....
#####
""")

# --- Minúsculas de altura-x (topo 5) -----------------------------------------
many(5, """
a
.##.
...#
.###
#..#
.###

c
.###
#...
#...
#...
.###

e
.##.
#..#
####
#...
.###

m
####.
#.#.#
#.#.#
#.#.#
#.#.#

n
###.
#..#
#..#
#..#
#..#

o
.##.
#..#
#..#
#..#
.##.

r
#.##
##..
#...
#...
#...

s
.###
#...
.##.
...#
###.

u
#..#
#..#
#..#
#..#
.###

v
#...#
#...#
.#.#.
.#.#.
..#..

w
#...#
#...#
#.#.#
#.#.#
.#.#.

x
#..#
#..#
.##.
#..#
#..#

z
####
...#
.##.
#...
####

ı
#
#
#
#
#

g
.###
#..#
#..#
#..#
.###
...#
###.

p
###.
#..#
#..#
#..#
###.
#...
#...

q
.###
#..#
#..#
#..#
.###
...#
...#

y
#..#
#..#
#..#
#..#
.###
...#
###.
""")

# --- Minúsculas com haste (topo 3) -------------------------------------------
many(3, """
b
#...
#...
###.
#..#
#..#
#..#
###.

d
...#
...#
.###
#..#
#..#
#..#
.###

f
.##
#..
###
#..
#..
#..
#..

h
#...
#...
###.
#..#
#..#
#..#
#..#

i
#
.
#
#
#
#
#

j
.#
..
.#
.#
.#
.#
.#
.#
#.

k
#...
#...
#..#
#.#.
##..
#.#.
#..#

l
#.
#.
#.
#.
#.
#.
.#

t
.#.
.#.
###
.#.
.#.
.#.
..#
""")

# --- Dígitos (topo 3) ----------------------------------------------------------
many(3, """
0
.##.
#..#
#..#
#..#
#..#
#..#
.##.

1
.#.
##.
.#.
.#.
.#.
.#.
###

2
.##.
#..#
...#
..#.
.#..
#...
####

3
###.
...#
...#
.##.
...#
...#
###.

4
#..#
#..#
#..#
####
...#
...#
...#

5
####
#...
#...
###.
...#
...#
###.

6
.##.
#...
#...
###.
#..#
#..#
.##.

7
####
...#
...#
..#.
.#..
.#..
.#..

8
.##.
#..#
#..#
.##.
#..#
#..#
.##.

9
.##.
#..#
#..#
.###
...#
...#
.##.
""")

# --- Pontuação e símbolos -------------------------------------------------------
glyph(".", 9, "#")
glyph(",", 9, ".#\n#.")
glyph(":", 6, "#\n.\n.\n#")
glyph(";", 6, ".#\n..\n..\n.#\n#.")
glyph("!", 3, "#\n#\n#\n#\n#\n.\n#")
glyph("?", 3, ".##.\n#..#\n...#\n..#.\n.#..\n....\n.#..")
glyph("'", 3, "#\n#")
glyph('"', 3, "#.#\n#.#")
glyph("-", 7, "###")
glyph("–", 7, "####")
glyph("—", 7, "######")
glyph("−", 7, "###")
glyph("_", 10, "####")
glyph("+", 5, ".#.\n.#.\n###\n.#.\n.#.")
glyph("=", 6, "###\n...\n###")
glyph("*", 3, "#.#\n.#.\n#.#")
glyph("/", 3, "..#\n..#\n.#.\n.#.\n.#.\n#..\n#..")
glyph("\\", 3, "#..\n#..\n.#.\n.#.\n.#.\n..#\n..#")
glyph("(", 3, ".#\n#.\n#.\n#.\n#.\n#.\n#.\n.#")
glyph(")", 3, "#.\n.#\n.#\n.#\n.#\n.#\n.#\n#.")
glyph("[", 3, "##\n#.\n#.\n#.\n#.\n#.\n#.\n##")
glyph("]", 3, "##\n.#\n.#\n.#\n.#\n.#\n.#\n##")
glyph("<", 5, "..#\n.#.\n#..\n.#.\n..#")
glyph(">", 5, "#..\n.#.\n..#\n.#.\n#..")
glyph("%", 3, "##..#\n##.#.\n...#.\n..#..\n.#...\n.#.##\n#..##")
glyph("#", 4, ".#.#.\n#####\n.#.#.\n#####\n.#.#.")
glyph("&", 3, ".##..\n#..#.\n#.#..\n.#...\n#.#.#\n#..#.\n.##.#")
glyph("@", 3, ".###.\n#...#\n#.###\n#.#.#\n#.###\n#....\n.###.")
glyph("°", 3, ".#.\n#.#\n.#.")
glyph("º", 3, ".#.\n#.#\n.#.\n...\n###")
glyph("ª", 3, ".##\n#.#\n.##\n...\n###")
glyph("·", 7, "#")
glyph("…", 9, "#.#.#")
glyph("×", 5, "#...#\n.#.#.\n..#..\n.#.#.\n#...#")
glyph("←", 5, "..#..\n.#...\n#####\n.#...\n..#..")
glyph("→", 5, "..#..\n...#.\n#####\n...#.\n..#..")
glyph("↑", 3, "..#..\n.###.\n#.#.#\n..#..\n..#..\n..#..\n..#..")
glyph("↓", 3, "..#..\n..#..\n..#..\n..#..\n#.#.#\n.###.\n..#..")
glyph("«", 5, "..#.#\n.#.#.\n#.#..\n.#.#.\n..#.#")
glyph("»", 5, "#.#..\n.#.#.\n..#.#\n.#.#.\n#.#..")

# --- Acentos compostos --------------------------------------------------------
ACCENTS = {
	"acute": ["..#", ".#."],
	"grave": ["#..", ".#."],
	"circ": [".#.", "#.#"],
	"tilde": [".#.#", "#.#."],
	"diaer": ["...", "#.#"],
}
COMPOSED = {
	"á": ("a", "acute"), "à": ("a", "grave"), "â": ("a", "circ"), "ã": ("a", "tilde"),
	"é": ("e", "acute"), "ê": ("e", "circ"), "è": ("e", "grave"),
	"í": ("ı", "acute"), "ì": ("ı", "grave"), "î": ("ı", "circ"),
	"ó": ("o", "acute"), "ô": ("o", "circ"), "õ": ("o", "tilde"), "ò": ("o", "grave"),
	"ú": ("u", "acute"), "ü": ("u", "diaer"), "ù": ("u", "grave"),
	"Á": ("A", "acute"), "À": ("A", "grave"), "Â": ("A", "circ"), "Ã": ("A", "tilde"),
	"É": ("E", "acute"), "Ê": ("E", "circ"),
	"Í": ("I", "acute"),
	"Ó": ("O", "acute"), "Ô": ("O", "circ"), "Õ": ("O", "tilde"),
	"Ú": ("U", "acute"), "Ü": ("U", "diaer"),
}


def compose(base: str, accent: str) -> tuple[int, list[str]]:
	btop, brows = G[base]
	acc = ACCENTS[accent]
	acc_top = 0 if btop == 3 else 2  # maiúscula: linhas 0-1; minúscula: 2-3
	bw = max(len(r) for r in brows)
	aw = len(acc[0])
	w = max(bw, aw)
	bx = (w - bw) // 2
	ax = (w - aw + (1 if (w - aw) % 2 and bw % 2 == 0 else 0)) // 2
	height = btop + len(brows) - acc_top
	canvas = [["."] * w for _ in range(height)]
	for j, row in enumerate(acc):
		for i, c in enumerate(row):
			if c == "#":
				canvas[j][ax + i] = "#"
	for j, row in enumerate(brows):
		for i, c in enumerate(row):
			if c == "#":
				canvas[btop - acc_top + j][bx + i] = "#"
	return acc_top, ["".join(r) for r in canvas]


for ch, (base, accent) in COMPOSED.items():
	G[ch] = compose(base, accent)

# Cedilha: 2 linhas abaixo do C/c.
for ch, base in (("ç", "c"), ("Ç", "C")):
	top, rows = G[base]
	w = max(len(r) for r in rows)
	cx = w // 2
	extra = ["." * cx + "#" + "." * (w - cx - 1), "." * (cx - 1) + "#" + "." * (w - cx)]
	G[ch] = (top, rows + extra)


def build() -> None:
	chars = sorted(G, key=ord)
	pad = 1
	sheet_w = 256
	x = y = pad
	row_h = 0
	placed = []
	for ch in chars:
		top, rows = G[ch]
		w = max(len(r) for r in rows)
		h = len(rows)
		if x + w + pad > sheet_w:
			x = pad
			y += row_h + pad
			row_h = 0
		placed.append((ch, x, y, w, h, top, rows))
		x += w + pad
		row_h = max(row_h, h)
	sheet_h = 1
	while sheet_h < y + row_h + pad:
		sheet_h *= 2
	img = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
	px = img.load()
	for ch, gx, gy, w, h, top, rows in placed:
		for j, row in enumerate(rows):
			for i, c in enumerate(row):
				if c == "#":
					px[gx + i, gy + j] = (255, 255, 255, 255)
	OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
	img.save(OUT_PNG)

	lines = [
		f'info face="Imago Pixel" size={SIZE} bold=0 italic=0 charset="" unicode=1 '
		'stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1 outline=0',
		f"common lineHeight={LINE_HEIGHT} base={BASE} scaleW={sheet_w} scaleH={sheet_h} "
		"pages=1 packed=0 alphaChnl=0 redChnl=0 greenChnl=0 blueChnl=0",
		f'page id=0 file="{OUT_PNG.name}"',
		f"chars count={len(placed) + 1}",
		f"char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance={SPACE_ADVANCE} page=0 chnl=15",
	]
	for ch, gx, gy, w, h, top, rows in placed:
		lines.append(
			f"char id={ord(ch)} x={gx} y={gy} width={w} height={h} xoffset=0 "
			f"yoffset={top} xadvance={w + 1} page=0 chnl=15"
		)
	OUT_FNT.write_text("\n".join(lines) + "\n", encoding="utf-8")
	print(f"{len(placed)} glifos -> {OUT_FNT.relative_to(ROOT)} ({sheet_w}x{sheet_h})")
	_preview(placed)


def _preview(placed) -> None:
	"""Amostra de texto renderizada com a própria fonte, ampliada 3x."""
	info = {ch: (top, rows) for ch, _x, _y, _w, _h, top, rows in placed}
	samples = [
		"Theodoros",
		"Ajoelha-te diante do ícone e descansa um pouco.",
		"Os sinos de São Miguel calaram ontem à noite.",
		"Coração, ação, irmão, órfão, você, pôr, avô, Ângelo.",
		"ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789",
		"abcdefghijklmnopqrstuvwxyz .,:;!?'\"-+=/()[]%",
		"Vida 100/100 · Chave da poterna × 1 — ← ↑ → ↓ …",
	]
	width = 4 + max(sum((max(len(r) for r in info[c][1]) + 1) if c in info else SPACE_ADVANCE for c in s) for s in samples)
	height = 4 + LINE_HEIGHT * len(samples)
	img = Image.new("RGB", (width, height), (16, 21, 29))
	px = img.load()
	for n, s in enumerate(samples):
		x = 2
		oy = 2 + n * LINE_HEIGHT
		for c in s:
			if c not in info:
				x += SPACE_ADVANCE
				continue
			top, rows = info[c]
			for j, row in enumerate(rows):
				for i, cc in enumerate(row):
					if cc == "#":
						px[x + i, oy + top + j] = (226, 213, 184)
			x += max(len(r) for r in rows) + 1
	PREVIEW.parent.mkdir(parents=True, exist_ok=True)
	img.resize((width * 3, height * 3), Image.NEAREST).save(PREVIEW)


if __name__ == "__main__":
	build()
