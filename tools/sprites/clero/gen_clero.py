#!/usr/bin/env python3
"""Rasteriza matrizes ilustradas do clero para a grade e paleta do elenco V3."""
import json
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).parent / 'Matrizes'
W, H = 96, 80
PAL = [tuple(bytes.fromhex(value)) for value in re.search(
    r"const palette='([0-9a-f ]+)'",
    (ROOT / 'tools/sprites/elenco_v3/raster.js').read_text(),
).group(1).split()]

CHARS = {
    'papa': ('Papa (Roma, 1064)', 74),
    'patriarca': ('Patriarca (Constantinopla, 1064)', 69),
}
ANCHORS = {
    'papa': (.50, .48, .50, .38, .52, .47, .46, .55),
    'patriarca': (.45, .49, .48, .36, .46, .49, .48, .52),
}
IDLE_ANCHORS = {
    'papa': (.48, .48, .48),
    'patriarca': (.46, .46, .46),
}
# A matriz de caminhada tem uma pose por quadro, em ordem de leitura (4×2).
WALK_HEIGHTS = (0, -1, 0, 1, 0, -1, 0, 1)
WALK_ORDER = {
    'papa': (0, 1, 2, 3, 4, 5, 7, 6),
    'patriarca': tuple(range(8)),
}
WALK_ANCHORS = {
    'papa': (.493, .498, .467, .446, .419, .474, .427, .509),
    'patriarca': (.43, .47, .47, .43, .45, .44, .47, .44),
}
# Índices das poses desenhadas: 0–7 matriz inicial, 8–10 respiração,
# 11–18 caminhada completa.
ANIMS = {
    'idle': ([8, 9, 9, 8, 10, 10], 6, True, 'Três poses de respiração com pés apoiados e báculo.'),
    'walk': (list(range(11, 19)), 8, True, 'Oito poses de marcha: contato, apoio, passagem e elevação em cada passo.'),
    'bless': ([1, 2, 2, 3, 3, 2, 2, 1], 8, False, 'Ergue a mão, estende-a e retorna à pose livre.'),
}


def nearest(rgb):
    return min(PAL, key=lambda c: (rgb[0] - c[0]) ** 2 + 1.35 * (rgb[1] - c[1]) ** 2 + (rgb[2] - c[2]) ** 2)


def rasterize(source, height, anchor):
    alpha = source.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    box = alpha.getbbox()
    if not box:
        raise ValueError('Pose vazia na matriz')
    source = source.crop(box)
    width = round(source.width * (height - 2) / source.height)
    if width > W - 4:
        raise ValueError('Pose larga demais para a célula')
    source = source.resize((width, height - 2), Image.Resampling.LANCZOS)
    # Centro dos pés, excluindo o báculo quando há um ponto de apoio separado.
    anchor *= width
    canvas = Image.new('RGBA', (W, H))
    canvas.paste(source, (round(48 - anchor), H - height + 1))
    result = Image.new('RGBA', (W, H))
    for y in range(H):
        for x in range(W):
            r, g, b, a = canvas.getpixel((x, y))
            if a >= 105:
                rgb = (r, g, b)
                lum = .26 * r + .62 * g + .12 * b
                rgb = tuple(lum * 1.04 + (v - lum) * 1.15 for v in rgb)
                result.putpixel((x, y), nearest(rgb) + (255,))
            elif any(0 <= nx < W and 0 <= ny < H and canvas.getpixel((nx, ny))[3] >= 105
                     for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1))):
                result.putpixel((x, y), PAL[0] + (255,))
    box = result.getbbox()
    if not box or box[3] != H or box[0] <= 0 or box[2] >= W:
        raise ValueError(f'Pose fora da célula: {box}')
    return result


def read_poses(key, height):
    matrix = Image.open(SOURCE / f'{key}.png').convert('RGBA')
    poses = []
    for row in range(2):
        for col in range(4):
            box = (round(col * matrix.width / 4), round(row * matrix.height / 2),
                   round((col + 1) * matrix.width / 4), round((row + 1) * matrix.height / 2))
            poses.append(rasterize(matrix.crop(box), height, ANCHORS[key][row * 4 + col]))
    idle_matrix = Image.open(SOURCE / f'{key}_idle.png').convert('RGBA')
    for col, delta in enumerate((0, 1, -1)):
        box = (round(col * idle_matrix.width / 3), 0,
               round((col + 1) * idle_matrix.width / 3), idle_matrix.height)
        poses.append(rasterize(idle_matrix.crop(box), height + delta, IDLE_ANCHORS[key][col]))
    walk_matrix = Image.open(SOURCE / f'{key}_walk.png').convert('RGBA')
    for index, delta in zip(WALK_ORDER[key], WALK_HEIGHTS):
        row, col = divmod(index, 4)
        box = (round(col * walk_matrix.width / 4), round(row * walk_matrix.height / 2),
               round((col + 1) * walk_matrix.width / 4), round((row + 1) * walk_matrix.height / 2))
        poses.append(rasterize(walk_matrix.crop(box), height + delta, WALK_ANCHORS[key][index]))
    return poses


def mirror(img):
    return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def main():
    for key, (title, height) in CHARS.items():
        poses = read_poses(key, height)
        out = ROOT / 'assets/characters' / key
        statics = {'equipado': poses[8], 'livre': poses[1]}
        for name, img in statics.items():
            img.save(out / f'{key}_{name}_d.png')
            mirror(img).save(out / f'{key}_{name}_e.png')
        manifest = {
            'character': title, 'cell': [W, H], 'pivot': [48, 79],
            'sheet_pattern': f'res://assets/characters/{key}/anim/{key}_{{anim}}_{{dir}}.png',
            'layout': 'Faixa horizontal, células 96x80, pivô (48,79). Folhas _d e _e. Gerado por tools/sprites/clero/gen_clero.py.',
            'placeholders': {name: [f'res://assets/characters/{key}/{key}_{name}_{direction}.png'
                                    for direction in 'de'] for name in statics},
            'animations': {},
        }
        for name, (indices, fps, loop, notes) in ANIMS.items():
            for direction in 'de':
                sheet = Image.new('RGBA', (W * len(indices), H))
                for i, index in enumerate(indices):
                    frame = poses[index]
                    sheet.paste(frame if direction == 'd' else mirror(frame), (W * i, 0))
                sheet.save(out / 'anim' / f'{key}_{name}_{direction}.png')
            manifest['animations'][name] = {
                'frames': len(indices), 'fps': fps, 'loop': loop,
                'placeholder': 'equipado', 'notes': notes,
            }
        (ROOT / 'data/animations' / f'{key}.json').write_text(json.dumps(manifest, ensure_ascii=False, indent='\t') + '\n')
    preview()


def preview():
    assets = ROOT / 'assets/characters'
    row = [assets / 'niketas/niketas_livre_d.png'] + [assets / key / f'{key}_{variant}_d.png' for key in CHARS for variant in ('equipado', 'livre')]
    img = Image.new('RGBA', (W * len(row), H), PAL[34] + (255,))
    for i, file in enumerate(row):
        img.alpha_composite(Image.open(file), (W * i, 0))
    sheets = [Image.open(assets / key / 'anim' / f'{key}_{name}_d.png') for key in CHARS for name in ANIMS]
    big = Image.new('RGBA', (max(s.width for s in sheets), H * (1 + len(sheets))), PAL[34] + (255,))
    big.alpha_composite(img, (0, 0))
    for i, sheet in enumerate(sheets):
        big.alpha_composite(sheet, (0, H * (i + 1)))
    img.resize((img.width * 6, H * 6), Image.Resampling.NEAREST).save(ROOT / 'docs/screenshots/clero_estatico_x6.png')
    big.resize((big.width * 3, big.height * 3), Image.Resampling.NEAREST).save(ROOT / 'docs/screenshots/clero_base_x3.png')
    walk_sheets = [Image.open(assets / key / 'anim' / f'{key}_walk_d.png') for key in CHARS]
    frames = []
    for index in range(len(ANIMS['walk'][0])):
        frame = Image.new('RGBA', (W * len(CHARS), H + 4), PAL[34] + (255,))
        for col, sheet in enumerate(walk_sheets):
            sprite = sheet.crop((index * W, 0, (index + 1) * W, H))
            frame.alpha_composite(sprite, (col * W, 0))
        frames.append(frame.resize((frame.width * 4, frame.height * 4), Image.Resampling.NEAREST).convert('RGB'))
    frames[0].save(ROOT / 'docs/screenshots/clero_walk.gif', save_all=True,
                   append_images=frames[1:], duration=[120, 130] * 4, loop=0)



if __name__ == '__main__':
    main()
