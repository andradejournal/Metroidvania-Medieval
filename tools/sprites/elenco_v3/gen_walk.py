#!/usr/bin/env python3
"""Rasteriza as matrizes de caminhada do elenco V3 (8 poses por personagem)."""
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).parent / 'Matrizes'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from clero.gen_clero import rasterize, mirror, W, H, PAL

# Altura da pose neutra e pivô horizontal de cada pose, calibrados nas matrizes.
CHARACTERS = {
    'guillaume': ('Guillaume de Rouen', 71, (.500, .525, .463, .466, .542, .460, .463, .515)),
    'rurik': ('Rurik', 77, (.482, .486, .485, .493, .481, .483, .486, .487)),
    'eirene': ('Eirene de Rossano', 62, (.469, .525, .519, .470, .487, .551, .549, .488)),
    'anselmo': ('Frei Anselmo', 65, (.344, .321, .316, .315, .328, .302, .295, .328)),
    'theodoros': ('Padre Theodoros', 65, (.449, .359, .346, .360, .403, .392, .371, .416)),
}
HEIGHTS = (0, -1, 0, 1, 0, -1, 0, 1)
FPS = 8


def read_frames(key, height, anchors):
    matrix = Image.open(SOURCE / f'walk_{key}.png').convert('RGBA')
    frames = []
    for index, (delta, anchor) in enumerate(zip(HEIGHTS, anchors)):
        row, col = divmod(index, 4)
        box = (round(col * matrix.width / 4), round(row * matrix.height / 2),
               round((col + 1) * matrix.width / 4), round((row + 1) * matrix.height / 2))
        frames.append(rasterize(matrix.crop(box), height + delta, anchor))
    if len(frames) != 8 or len({frame.tobytes() for frame in frames}) != 8:
        raise ValueError(f'{key}: esperado ciclo de oito poses distintas')
    return frames


def save_walk(key, title, frames):
    out = ROOT / 'assets/characters' / key / 'anim'
    out.mkdir(exist_ok=True)
    for direction in 'de':
        sheet = Image.new('RGBA', (W * len(frames), H))
        for index, frame in enumerate(frames):
            sheet.paste(frame if direction == 'd' else mirror(frame), (W * index, 0))
        sheet.save(out / f'{key}_walk_{direction}.png')
    manifest = {
        'character': title, 'cell': [W, H], 'pivot': [48, 79],
        'sheet_pattern': f'res://assets/characters/{key}/anim/{key}_{{anim}}_{{dir}}.png',
        'layout': 'Faixa horizontal, células 96x80. Gerado por tools/sprites/elenco_v3/gen_walk.py.',
        'placeholders': {variant: [f'res://assets/characters/{key}/{key}_{variant}_{direction}.png'
                                   for direction in 'de'] for variant in ('equipado', 'livre')},
        'animations': {
            'idle': {'frames': 1, 'fps': 1, 'loop': True, 'placeholder': 'equipado',
                     'notes': 'Pose de repouso estática do elenco V3.'},
            'walk': {'frames': len(frames), 'fps': FPS, 'loop': True, 'placeholder': 'equipado',
                     'notes': 'Oito poses de caminhada equipada, com apoio alternado dos pés.'},
        },
    }
    manifest_path = ROOT / 'data/animations' / f'{key}.json'
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text())
        for name, spec in previous['animations'].items():
            if name != 'walk':
                manifest['animations'][name] = spec
        if 'idle_free' in manifest['animations']:
            manifest['layout'] = previous['layout']
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent='\t') + '\n')


def preview(walks):
    sheet = Image.new('RGBA', (W * 8, H * len(walks)), PAL[34] + (255,))
    for j, frames in enumerate(walks.values()):
        for i, frame in enumerate(frames):
            sheet.alpha_composite(frame, (W * i, H * j))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.Resampling.NEAREST).save(ROOT / 'docs/screenshots/elenco_walk_x3.png')
    animation = []
    for i in range(8):
        row = Image.new('RGBA', (W * len(walks), H + 4), PAL[34] + (255,))
        for j, frames in enumerate(walks.values()):
            row.alpha_composite(frames[i], (W * j, 0))
        animation.append(row.resize((row.width * 3, row.height * 3), Image.Resampling.NEAREST).convert('RGB'))
    animation[0].save(ROOT / 'docs/screenshots/elenco_walk.gif', save_all=True,
                      append_images=animation[1:], duration=[120, 130] * 4, loop=0)


def main():
    walks = {}
    for key, (title, height, anchors) in CHARACTERS.items():
        frames = read_frames(key, height, anchors)
        save_walk(key, title, frames)
        walks[key] = frames
    preview(walks)


if __name__ == '__main__':
    main()
