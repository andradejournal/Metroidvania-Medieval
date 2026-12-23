# Montagem de teste da V02 (não é a cena): junta as peças de vale_v.js como o
# gen_prologo_graybox.py as põe na sala (1280x768, chão em y = 704). Sem parallax.
# Uso: python3 tools/sprites/elenco_v3/previa_v02.py docs/screenshots/v02_montagem.png
#   -> v02_montagem_1x.png, _oeste/_leste.png (telas de 640x360 em 3x) e v02_ruinas_x3.png
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/vale_v/'; P4 = 'environment/portao_p04/'
g = lambda n: L(('backgrounds/vale/' if n in ('fundo_vale', 'colinas', 'bosque') else E) + n + '.png')
W, H, F = 1280, 768, 704
DY = F - 320                     # o fundo da V01 foi feito para o chão em 320

# Mesmas listas que arte_v02() no gerador da cena.
ARVORES = [('carvalho', 120, F), ('cipreste', 270, F), ('arvore_b', 640, 576), ('cipreste', 830, 576),
           ('carvalho', 1150, F)]
MIUDOS = [('arbusto_a', 30, F), ('coluna_quebrada', 210, F), ('tambor', 250, F), ('samambaia', 300, F),
          ('capitel', 600, F), ('pedra_b', 760, F), ('tufo_a', 880, F), ('arbusto_b', 470, 576),
          ('flores', 820, 576), ('tufo_b', 700, 480), ('pedra_a', 1230, F), ('tambor', 1100, F)]
FRENTE = [('moita_frente', 140), ('moita_frente', 1010)]


def monta():
    c = Image.new('RGBA', (W, H), (0x34, 0x32, 0x54, 255))
    for x in range(0, W, 640):
        c.alpha_composite(g('fundo_vale'), (x, DY))
        c.alpha_composite(g('colinas'), (x, 180 + DY))
        c.alpha_composite(g('bosque'), (x, F - 130))
    for nome, x, ch in ARVORES:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    terra, topo = L(P4 + 'terra.png'), g('estrada_topo')
    for x in range(0, W, 64):
        for y in range(F + 14, H, 56): c.alpha_composite(terra, (x, y))
        c.alpha_composite(topo, (x, F - 4))
    c.alpha_composite(g('muro_arco'), (448, 480))
    c.alpha_composite(g('portico'), (416, 576))
    c.alpha_composite(g('escadaria'), (928, 608))
    c.alpha_composite(g('mureta'), (320, 670))
    for nome, x, ch in MIUDOS:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    nik = L('characters/niketas/niketas_equipado_d.png')
    for x, ch in ((100, F), (360, 672), (700, 576), (680, 480), (1060, 640)):
        c.alpha_composite(nik, (x - 48, ch - 80))
    for nome, x in FRENTE:
        c.alpha_composite(g(nome), (x, H + 4 - g(nome).height))
    return c


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/screenshots/v02_montagem.png')
    base = out.with_suffix('')
    c = monta(); c.save(f'{base}_1x.png')
    x3 = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    x3(c.crop((240, 380, 880, 740))).save(f'{base}_oeste.png')
    x3(c.crop((640, 408, 1280, 768))).save(f'{base}_leste.png')
    nomes = 'mureta portico escadaria muro_arco coluna_quebrada tambor capitel'.split()
    imgs = [g(n) for n in nomes]
    p = Image.new('RGBA', (sum(i.width + 8 for i in imgs) + 8, 140), (0x9c, 0x5a, 0x70, 255))
    x = 8
    for i in imgs: p.alpha_composite(i, (x, 136 - i.height)); x += i.width + 8
    x3(p).save(out.parent / 'v02_ruinas_x3.png')
    print('ok')
