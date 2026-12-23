"""Converte as pranchas originais de Vardan em sprites Godot de 128×112."""
from pathlib import Path
from statistics import median
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'referencias/vardan'
TARGET = ROOT / 'assets/enemies/boss/vardan'
CELL = (128, 112)
HEIGHT = 88
ANIMATIONS = {
    'idle': 4, 'walk': 8, 'attack': 8, 'block': 4,
    'phase_transition': 5, 'idle_phase2': 4, 'walk_phase2': 8,
    'attack_phase2': 8, 'hurt': 4, 'hurt_phase2': 4, 'death': 6,
}


def binary_alpha(image):
    image = image.convert('RGBA')
    image.putalpha(image.getchannel('A').point(lambda value: 255 if value >= 128 else 0))
    return image


def boundaries(alpha, count, horizontal):
    """Encontra os espaços transparentes mais próximos da grade esperada."""
    if not horizontal:
        alpha = alpha.transpose(Image.Transpose.TRANSPOSE)
    size, height = alpha.size
    occupancy = [sum(alpha.crop((x, 0, x + 1, height)).tobytes()) // 255 for x in range(size)]
    result = [0]
    for i in range(1, count):
        expected = size * i / count
        radius = size / count * 0.22
        cut = min(range(int(expected - radius), int(expected + radius) + 1),
                  key=lambda x: (occupancy[x], abs(x - expected)))
        result.append(cut)
    return result + [size]


def rows(path, columns):
    sheet = binary_alpha(Image.open(path))
    ys = boundaries(sheet.getchannel('A'), 2, False)
    result = []
    for top, bottom in zip(ys, ys[1:]):
        row = sheet.crop((0, top, sheet.width, bottom))
        xs = boundaries(row.getchannel('A'), columns, True)
        frames = []
        for left, right in zip(xs, xs[1:]):
            frame = row.crop((left, 0, right, row.height))
            box = frame.getchannel('A').getbbox()
            if box is None:
                raise ValueError(f'Quadro vazio: {path.name}, {left}, {top}')
            frames.append(frame.crop(box))
        result.append(frames)
    return result


def palette_for(poses):
    samples = Image.new('RGB', (256, 32))
    pixels = []
    for row in poses:
        for frame in row:
            small = frame.resize((max(1, round(frame.width * HEIGHT / frame.height)), HEIGHT), Image.Resampling.BOX)
            pixels.extend(pixel[:3] for pixel in small.get_flattened_data() if pixel[3] >= 128)
    # Amostragem uniforme das partes visíveis, evitando que a transparência domine a paleta.
    samples.putdata([pixels[i * len(pixels) // (256 * 32)] for i in range(256 * 32)])
    return samples.quantize(colors=52, dither=Image.Dither.NONE)


def limpa_fragmentos(alpha):
    """Remove pequenos resíduos de uma célula vizinha no recorte da prancha."""
    visible = {index for index, value in enumerate(alpha.tobytes()) if value}
    clean = bytearray(alpha.tobytes())
    width, height = alpha.size
    while visible:
        pixel = visible.pop()
        component = [pixel]
        for current in component:
            x, y = current % width, current // width
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        neighbor = ny * width + nx
                        if neighbor in visible:
                            visible.remove(neighbor)
                            component.append(neighbor)
        if len(component) <= 24:
            for index in component:
                clean[index] = 0
    return Image.frombytes('L', alpha.size, bytes(clean))


def sprite(frame, scale, palette, prone=False):
    size = (max(1, round(frame.width * scale)), max(1, round(frame.height * scale)))
    resized = binary_alpha(frame.resize(size, Image.Resampling.BOX))
    resized.putalpha(limpa_fragmentos(resized.getchannel('A')))
    box = resized.getchannel('A').getbbox()
    resized = resized.crop(box)
    alpha = resized.getchannel('A')
    # Mantém a referência dos pés mesmo quando as armas se estendem lateralmente.
    foot_zone = alpha.crop((0, max(0, resized.height - 22), resized.width, resized.height))
    weights = [sum(foot_zone.crop((x, 0, x + 1, foot_zone.height)).tobytes()) / 255
               for x in range(resized.width)]
    support = [x for x, weight in enumerate(weights) if weight >= max(weights) * 0.55]
    pivot = (support[0] + support[-1]) // 2 if support and not prone else resized.width // 2
    x = max(0, min(CELL[0] - resized.width, CELL[0] // 2 - pivot))
    y = CELL[1] - resized.height
    if x < 0 or y < 0 or x + resized.width > CELL[0]:
        raise ValueError(f'Quadro fora da célula: {resized.size}, posição {(x, y)}')
    colored = resized.convert('RGB').quantize(palette=palette, dither=Image.Dither.NONE).convert('RGBA')
    colored.putalpha(alpha)
    output = Image.new('RGBA', CELL)
    output.paste(colored, (x, y))
    return output


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    (TARGET / 'anim').mkdir(exist_ok=True)
    poses = rows(SOURCE / 'poses.png', 2)
    palette = palette_for(poses)
    for name, row in zip(('equipado', 'livre'), poses):
        for direction, frame in zip(('d', 'e'), row):
            sprite(frame, HEIGHT / frame.height, palette).save(TARGET / f'vardan_{name}_{direction}.png')
    previews = []
    for name, count in ANIMATIONS.items():
        path = SOURCE / f'{name}.png'
        if not path.exists():
            continue
        for direction, frames in zip(('d', 'e'), rows(path, count)):
            heights = [frame.height for frame in frames]
            representative = heights[0] if name == 'death' else median([heights[0], heights[-1]])
            scale = min(HEIGHT / representative, 110 / max(heights), 119 / max(frame.width for frame in frames))
            strip = Image.new('RGBA', (CELL[0] * count, CELL[1]))
            for i, frame in enumerate(frames):
                result = sprite(frame, scale, palette, prone=name == 'death' and i >= count - 2)
                strip.paste(result, (i * CELL[0], 0))
            strip.save(TARGET / 'anim' / f'vardan_{name}_{direction}.png')
            previews.append((name, direction, strip))
    if previews:
        width = max(strip.width for _, _, strip in previews)
        preview = Image.new('RGB', (width + 132, len(previews) * CELL[1]), '#544a43')
        draw = ImageDraw.Draw(preview)
        for i, (name, direction, strip) in enumerate(previews):
            y = i * CELL[1]
            draw.text((4, y + 40), f'{name} {direction}', fill='white')
            preview.paste(strip, (132, y), strip)
        preview.save(SOURCE / 'revisao.png')


if __name__ == '__main__':
    main()
