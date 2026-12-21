"""Ferramentas de composição de pixel art para IMAGO DEI.

Fluxo de um sprite:
  1. Partes desenhadas em ASCII (uma letra = uma cor da paleta, '.' = vazio).
  2. `Canvas.stamp` compõe as partes com deslocamentos por frame (respiração,
     manto, etc.).
  3. `Canvas.rim_light` aplica a contraluz dourada do sol poente (oeste).
  4. `Canvas.outline` cria o contorno colorido (selout) a partir da rampa da
     cor vizinha: nunca preto puro.
  5. `save_sheet` grava a folha horizontal + o frame 0 isolado.

Só cores existentes em palette.RAMPS são aceitas.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from .palette import BASE, RAMPS, rgba

ROOT = Path(__file__).resolve().parents[2]

# cor -> (rampa, índice). Cores compartilhadas ficam com a primeira rampa.
_LOOKUP: dict[str, tuple[str, int]] = {}
for _name, _ramp in RAMPS.items():
    for _i, _c in enumerate(_ramp):
        _LOOKUP.setdefault(_c, (_name, _i))

SHADOW = BASE["sombra_profunda"]


def R(ramp: str, i: int) -> str:
    """Atalho: cor `i` da rampa (aceita índice negativo)."""
    return RAMPS[ramp][i]


def shift(color: str, steps: int) -> str:
    """Move a cor `steps` degraus na própria rampa (limitado às pontas)."""
    ramp, i = _LOOKUP[color]
    r = RAMPS[ramp]
    return r[max(0, min(len(r) - 1, i + steps))]


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.px: list[list[str | None]] = [[None] * w for _ in range(h)]

    # ------------------------------------------------------------ desenho
    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def set(self, x: int, y: int, c: str | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is not None and c not in _LOOKUP:
                raise ValueError(f"cor fora da paleta: {c}")
            self.px[y][x] = c

    def stamp(self, art: str | list[str], legend: dict, x: int = 0, y: int = 0,
              flip: bool = False) -> None:
        """Carimba arte ASCII. Linhas vazias no começo/fim são ignoradas.

        Um valor da legenda pode ser uma função `(i, j, row) -> caractere`
        para texturas de material (malha, faixas): o caractere devolvido é
        resolvido na mesma legenda. `i`, `j` são coluna e linha na arte."""
        rows = art.strip("\n").split("\n") if isinstance(art, str) else art
        width = max(len(r) for r in rows)
        for j, row in enumerate(rows):
            row = row.ljust(width, ".")
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in ". ":
                    continue
                if ch not in legend:
                    raise KeyError(f"caractere '{ch}' sem cor na legenda")
                val = legend[ch]
                if callable(val):
                    val = legend[val(i, j, row)]
                self.set(x + i, y + j, val)

    # ------------------------------------------------------------ passes
    def rim_light(self, strength: int = 2, from_left: bool = True, y_max: int | None = None,
                  protect: set[str] | None = None) -> None:
        """Clareia a primeira coluna opaca do lado do sol (contraluz)."""
        protect = protect or set()
        y_max = self.h if y_max is None else y_max
        dx = -1 if from_left else 1
        hits = []
        for y in range(min(y_max, self.h)):
            for x in range(self.w):
                c = self.px[y][x]
                if c is None or c in protect:
                    continue
                if self.get(x + dx, y) is None:
                    hits.append((x, y, c))
        for x, y, c in hits:
            self.px[y][x] = shift(c, strength)

    def outline(self, bottom_dark: bool = True) -> None:
        """Contorno colorido: cada pixel vazio vizinho ganha o tom escuro
        da rampa do vizinho. Bordas de baixo (sombra) usam sombra_profunda."""
        new: list[tuple[int, int, str]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    continue
                above = self.get(x, y - 1)
                neigh = [self.get(x - 1, y), self.get(x + 1, y), self.get(x, y + 1), above]
                neigh = [n for n in neigh if n is not None]
                if not neigh:
                    continue
                if bottom_dark and above is not None:
                    new.append((x, y, SHADOW))
                    continue
                # o vizinho mais escuro decide a rampa do contorno
                src = min(neigh, key=lambda c: _LOOKUP[c][1])
                ramp, _ = _LOOKUP[src]
                r = RAMPS[ramp]
                new.append((x, y, r[1] if len(r) > 4 else r[0]))
        for x, y, c in new:
            self.px[y][x] = c

    def copy(self) -> "Canvas":
        c = Canvas(self.w, self.h)
        c.px = [row[:] for row in self.px]
        return c

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    img.putpixel((x, y), rgba(c))
        return img


def save_sheet(frames: list[Canvas], out: str | Path, preview_scale: int = 6) -> Path:
    """Grava `out`.png (folha horizontal) e `out`_f0.png (frame isolado).
    Também grava uma prévia ampliada em docs/reference/sprites/."""
    out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    w, h = frames[0].w, frames[0].h
    sheet = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f.to_image(), (i * w, 0))
    sheet.save(out.with_suffix(".png"))
    frames[0].to_image().save(out.with_name(out.stem + "_f0.png"))

    prev_dir = ROOT / "docs/reference/sprites"
    prev_dir.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGBA", sheet.size, rgba(RAMPS["mar"][3]))
    bg.alpha_composite(sheet)
    bg.resize((sheet.width * preview_scale, sheet.height * preview_scale), Image.NEAREST) \
        .save(prev_dir / (out.stem + ".png"))
    return out.with_suffix(".png")
