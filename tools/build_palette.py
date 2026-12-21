"""Gera os arquivos de paleta a partir de tools/lib/palette.py.

Saídas:
  assets/palette/imago_dei.gpl          (GIMP / Aseprite / Krita)
  assets/palette/imago_dei.hex          (Lospec / Aseprite)
  assets/palette/imago_dei_ramps.png    (1 px por cor, uma rampa por linha)
  docs/reference/palette_preview.png    (prévia ampliada para documentação)
  scripts/core/palette.gd               (constantes para o Godot)

Uso: python3 tools/build_palette.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.palette import BASE, RAMPS, all_colors, hex_to_rgb, rgba  # noqa: E402


def write_gpl() -> None:
    lines = ["GIMP Palette", "Name: Imago Dei", "Columns: 8", "#"]
    for name, ramp in RAMPS.items():
        for i, c in enumerate(ramp):
            r, g, b = hex_to_rgb(c)
            lines.append(f"{r:3d} {g:3d} {b:3d}\t{name}_{i}")
    (ROOT / "assets/palette/imago_dei.gpl").write_text("\n".join(lines) + "\n")


def write_hex() -> None:
    (ROOT / "assets/palette/imago_dei.hex").write_text(
        "\n".join(c.lstrip("#").lower() for c in all_colors()) + "\n"
    )


def write_ramps_png() -> None:
    width = max(len(r) for r in RAMPS.values())
    img = Image.new("RGBA", (width, len(RAMPS)), (0, 0, 0, 0))
    for y, ramp in enumerate(RAMPS.values()):
        for x, c in enumerate(ramp):
            img.putpixel((x, y), rgba(c))
    img.save(ROOT / "assets/palette/imago_dei_ramps.png")


def write_preview() -> None:
    sw, label_w = 24, 90
    width = max(len(r) for r in RAMPS.values())
    img = Image.new("RGB", (label_w + width * sw, len(RAMPS) * sw), hex_to_rgb("#10151D"))
    d = ImageDraw.Draw(img)
    for y, (name, ramp) in enumerate(RAMPS.items()):
        d.text((6, y * sw + 7), name, fill=hex_to_rgb("#E2D5B8"))
        for x, c in enumerate(ramp):
            x0, y0 = label_w + x * sw, y * sw
            d.rectangle([x0, y0, x0 + sw - 1, y0 + sw - 1], fill=hex_to_rgb(c))
            if c in BASE.values():  # marca as cores-base da direção de arte
                d.rectangle([x0 + 10, y0 + 10, x0 + 13, y0 + 13], fill=hex_to_rgb("#10151D"))
    img.save(ROOT / "docs/reference/palette_preview.png")


def write_gdscript() -> None:
    out = [
        "# GERADO por tools/build_palette.py — não edite à mão.",
        "# Fonte: tools/lib/palette.py",
        "class_name Palette",
        "extends RefCounted",
        "",
    ]
    for name, c in BASE.items():
        out.append(f'const {name.upper()} := Color("{c}")')
    out.append("")
    out.append("const RAMPS := {")
    for name, ramp in RAMPS.items():
        cols = ", ".join(f'Color("{c}")' for c in ramp)
        out.append(f'\t"{name}": [{cols}],')
    out.append("}")
    (ROOT / "scripts/core/palette.gd").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    write_gpl()
    write_hex()
    write_ramps_png()
    write_preview()
    write_gdscript()
    print(f"{len(all_colors())} cores em {len(RAMPS)} rampas.")
