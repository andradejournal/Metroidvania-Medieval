#!/usr/bin/env python3
"""Converte matrizes de poses dos inimigos V3 em folhas Godot de 96 × 80."""
import json
import sys
from pathlib import Path
from statistics import median
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).parent / 'Matrizes'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from clero.gen_clero import rasterize, mirror, W, H, PAL

ENEMIES = {
    'almanasiano': ('almanasianos/almanasiano01', 'Almanasiano', 71, 'Estocada com cajado ritual.'),
    'devotano': ('devotanos/devotano01', 'Devotano Penitente', 64, 'Chicotada com o flagelo.'),
    'kenosiano': ('kenosianos/kenosiano01', 'Kenosiano Contemplativo', 68, 'Balanço do incensário.'),
    'reanimado': ('almanasianos/reanimado01', 'Soldado Imperial Reanimado', 69, 'Corte com a espada lascada.'),
}


def isolate_poses(matrix):
    """Separa silhuetas completas, inclusive armas que cruzam a grade nominal."""
    width, height = matrix.size
    alpha = matrix.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    expanded = alpha.filter(ImageFilter.MaxFilter(3))
    pixels = bytearray(expanded.tobytes())
    components = []
    for start in range(len(pixels)):
        if not pixels[start]:
            continue
        pixels[start] = 0
        pending = [start]
        component = []
        while pending:
            index = pending.pop()
            component.append(index)
            x = index % width
            for neighbor in (index - 1 if x else -1,
                             index + 1 if x < width - 1 else -1,
                             index - width, index + width):
                if 0 <= neighbor < len(pixels) and pixels[neighbor]:
                    pixels[neighbor] = 0
                    pending.append(neighbor)
        if len(component) > width * height / 400:
            components.append(component)
    if len(components) != 16:
        raise ValueError(f'Esperadas 16 silhuetas, encontradas {len(components)}')
    def center_y(component):
        return sum(i // width for i in component) / len(component)
    def center_x(component):
        return sum(i % width for i in component) / len(component)
    components.sort(key=center_y)
    crops = []
    for row in range(4):
        for component in sorted(components[row * 4:(row + 1) * 4], key=center_x):
            mask = Image.new('L', matrix.size)
            mask_pixels = mask.load()
            for index in component:
                mask_pixels[index % width, index // width] = 255
            isolated = Image.new('RGBA', matrix.size)
            isolated.paste(matrix, mask=mask)
            crops.append(isolated.crop(isolated.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox()))
    return crops


def read_poses(key, height):
    matrix = Image.open(SOURCE / f'anim_{key}.png').convert('RGBA')
    crops = isolate_poses(matrix)
    scale = (height - 2) / median(crop.height for crop in crops[:4])
    frames = []
    for crop in crops:
        alpha = crop.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
        foot_band = alpha.crop((0, round(crop.height * .88), crop.width, crop.height))
        foot_box = foot_band.getbbox()
        anchor = (foot_box[0] + foot_box[2]) / (2 * crop.width)
        target_h = min(78, round(crop.height * scale) + 2, round(88 * crop.height / crop.width) + 2)
        width = round(crop.width * (target_h - 2) / crop.height)
        anchor = max((width - 45) / width, min(45 / width, anchor))
        frames.append(rasterize(crop, target_h, anchor))
    return frames


def save_animations(key, info, poses):
    folder, title, _, attack_notes = info
    relative = f'assets/enemies/{folder}'
    output = ROOT / relative / 'anim'
    output.mkdir(exist_ok=True)
    manifest_path = ROOT / 'data/animations' / f'{key}.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    manifest.update(character=title, cell=[W, H], pivot=[48, 79],
                    sheet_pattern=f'res://{relative}/anim/{key}_{{anim}}_{{dir}}.png',
                    layout='Faixa horizontal, células 96x80, pivô (48,79).',
                    placeholders={variant: [f'res://{relative}/{key}_{variant}_{direction}.png'
                                  for direction in 'de'] for variant in ('equipado', 'livre')})
    specs = manifest.setdefault('animations', {})
    sequences = {
        'idle': ([0, 1, 1, 2, 3, 3], 6, True, 'Respiração e movimento do tecido.'),
        'walk': (list(range(4, 12)), 8, True, 'Ciclo de caminhada de oito poses.'),
        'attack': ([12, 12, 13, 14, 14, 15, 15, 12, 12], 10, False, attack_notes),
    }
    if key == 'reanimado':
        sequences['chase'] = (list(range(4, 12)), 10, True, 'Passos rápidos de perseguição.')
    for name, (indices, fps, loop, notes) in sequences.items():
        for direction in 'de':
            sheet = Image.new('RGBA', (W * len(indices), H))
            for index, pose in enumerate(indices):
                frame = poses[pose]
                sheet.paste(frame if direction == 'd' else mirror(frame), (W * index, 0))
            sheet.save(output / f'{key}_{name}_{direction}.png')
        specs[name] = dict(frames=len(indices), fps=fps, loop=loop, placeholder='equipado', notes=notes)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent='\t') + '\n')
    return sequences


def preview(all_poses, sequences):
    out = ROOT / 'docs/screenshots'
    for anim in ('idle', 'walk', 'attack'):
        frames = []
        for index in range(len(sequences[anim][0])):
            row = Image.new('RGBA', (W * len(all_poses), H + 4), PAL[34] + (255,))
            for col, poses in enumerate(all_poses.values()):
                row.alpha_composite(poses[sequences[anim][0][index]], (col * W, 0))
            frames.append(row.resize((row.width * 3, row.height * 3), Image.Resampling.NEAREST).convert('RGB'))
        frames[0].save(out / f'enemies_{anim}.gif', save_all=True, append_images=frames[1:],
                       duration=round(1000 / sequences[anim][1]), loop=0, disposal=2)
    montage = Image.new('RGBA', (W * 16, H * len(all_poses)), PAL[34] + (255,))
    for row, poses in enumerate(all_poses.values()):
        for col, frame in enumerate(poses):
            montage.alpha_composite(frame, (col * W, row * H))
    montage.resize((montage.width * 2, montage.height * 2), Image.Resampling.NEAREST).save(out / 'enemies_poses_x2.png')


def main():
    poses = {}
    for key, info in ENEMIES.items():
        poses[key] = read_poses(key, info[2])
        sequences = save_animations(key, info, poses[key])
    preview(poses, sequences)


if __name__ == '__main__':
    main()
