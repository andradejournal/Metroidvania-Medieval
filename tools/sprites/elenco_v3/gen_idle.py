#!/usr/bin/env python3
"""Rasteriza as matrizes de respiração equipada/livre do elenco V3."""
import json
from PIL import Image
from gen_walk import CHARACTERS, ROOT, SOURCE, W, H, PAL, rasterize, mirror

# Altura de repouso e âncoras horizontais de cada uma das três poses por variante.
IDLE_CONFIG = {
    'guillaume': ((71, (.50, .50, .50)), (71, (.45, .45, .45))),
    'rurik': ((77, (.50, .50, .50)), (77, (.51, .51, .51))),
    'eirene': ((62, (.64, .64, .64)), (62, (.68, .68, .68))),
    'anselmo': ((65, (.48, .48, .48)), (65, (.59, .59, .59))),
    'theodoros': ((65, (.50, .50, .50)), (65, (.62, .62, .62))),
}
SEQUENCE = (0, 1, 1, 0, 2, 2)
HEIGHTS = (0, 1, -1)
FPS = 6


def read_idle(key, row, height, anchors):
    # A pose livre de Guillaume usa uma matriz própria para manter a postura estreita.
    separate = key == 'guillaume' and row == 1
    filename = f'idle_{key}_free.png' if separate else f'idle_{key}.png'
    matrix = Image.open(SOURCE / filename).convert('RGBA')
    top = 0 if separate else round(row * matrix.height / 2)
    bottom = matrix.height if separate else round((row + 1) * matrix.height / 2)
    deltas = (0, 0, 0) if key == 'guillaume' and row == 0 else HEIGHTS
    poses = []
    for col, (delta, anchor) in enumerate(zip(deltas, anchors)):
        box = (round(col * matrix.width / 3), top, round((col + 1) * matrix.width / 3), bottom)
        poses.append(rasterize(matrix.crop(box), height + delta, anchor))
    if len(poses) != 3 or len({pose.tobytes() for pose in poses}) != 3:
        raise ValueError(f'{key}: esperado três poses diferentes no idle')
    return [poses[index] for index in SEQUENCE]


def save_idle(key, animations):
    out = ROOT / 'assets/characters' / key / 'anim'
    out.mkdir(exist_ok=True)
    manifest_path = ROOT / 'data/animations' / f'{key}.json'
    manifest = json.loads(manifest_path.read_text())
    for name, frames in animations.items():
        for direction in 'de':
            sheet = Image.new('RGBA', (W * len(frames), H))
            for index, frame in enumerate(frames):
                sheet.paste(frame if direction == 'd' else mirror(frame), (W * index, 0))
            sheet.save(out / f'{key}_{name}_{direction}.png')
        manifest['animations'][name] = {
            'frames': len(frames), 'fps': FPS, 'loop': True,
            'placeholder': 'equipado' if name == 'idle' else 'livre',
            'notes': 'Três poses de respiração (repouso, inspiração, expiração), com os pés apoiados.',
        }
    manifest['layout'] = 'Faixa horizontal, células 96x80. Gerado por tools/sprites/elenco_v3/gen_walk.py e gen_idle.py.'
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent='\t') + '\n')


def preview(idles):
    images = []
    for i in range(len(SEQUENCE)):
        row = Image.new('RGBA', (W * len(idles), H * 2 + 4), PAL[34] + (255,))
        for col, animations in enumerate(idles.values()):
            for j, name in enumerate(('idle', 'idle_free')):
                row.alpha_composite(animations[name][i], (W * col, H * j))
        images.append(row.resize((row.width * 3, row.height * 3), Image.Resampling.NEAREST).convert('RGB'))
    images[0].save(ROOT / 'docs/screenshots/elenco_idle.gif', save_all=True,
                    append_images=images[1:], duration=[170, 160, 170] * 2, loop=0)


def main():
    idles = {}
    for key in CHARACTERS:
        equipped, free = IDLE_CONFIG[key]
        animations = {'idle': read_idle(key, 0, *equipped), 'idle_free': read_idle(key, 1, *free)}
        save_idle(key, animations)
        idles[key] = animations
    preview(idles)


if __name__ == '__main__':
    main()
