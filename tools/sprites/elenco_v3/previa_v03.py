# Montagem de teste da V03 no estado da ida (não é a cena): junta as peças de vale_v.js como o
# gen_prologo_graybox.py as põe na sala (1920x768, chão em y = 704). Sem parallax.
# Uso: python3 tools/sprites/elenco_v3/previa_v03.py docs/screenshots/v03_montagem.png
#   -> v03_montagem_1x.png, _oeste/_meio/_leste.png (telas de 640x360 em 3x) e v03_ponte_x3.png
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/vale_v/'; P4 = 'environment/portao_p04/'; V = 'environment/props/cais_v3/'
g = lambda n: L(('backgrounds/vale/' if n in ('fundo_vale', 'colinas', 'bosque') else E) + n + '.png')
W, H, F = 1920, 768, 704
DY, T = F - 320, 576

# Mesmas listas que arte_v03() no gerador da cena.
ARVORES = [('carvalho', 0, F), ('cipreste', 200, F), ('arvore_b', 300, F), ('cipreste', 1440, F),
           ('carvalho', 1560, F), ('cipreste', 1830, F)]
MIUDOS = [('arbusto_a', 60, F), ('juncos', 530, F), ('juncos', 1100, F), ('juncos', 1350, F),
          ('tufo_a', 790, F), ('pedra_c', 1000, F), ('arbusto_b', 1810, F), ('pedra_b', 1870, F)]
COMBOIO = [(P4 + 'carroca.png', 560, T), (V + 'barril.png', 680, T), (V + 'saco_graos.png', 702, T),
           (P4 + 'carroca.png', 930, T), (V + 'sacos_empilhados.png', 1050, T), (V + 'caixa_pano.png', 1150, T)]
NPCS = [('anselmo', 0.36), ('theodoros', 0.56), ('guillaume', 0.65)]


def monta():
    c = Image.new('RGBA', (W, H), (0x34, 0x32, 0x54, 255))
    for x in range(0, W, 640):
        c.alpha_composite(g('fundo_vale'), (x, DY))
        c.alpha_composite(g('colinas'), (x, 180 + DY))
        c.alpha_composite(g('bosque'), (x, F - 130))
    rio = g('rio').crop((0, 0, 64, 40))
    for x in range(512, 1408, 64): c.alpha_composite(rio, (x, F - 36))
    for nome, x, ch in ARVORES:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    terra, topo, casc = L(P4 + 'terra.png'), g('estrada_topo'), g('cascalho_topo')
    for x in range(0, W, 64):
        for y in range(F + 14, H, 56): c.alpha_composite(terra, (x, y))
        c.alpha_composite(casc if 512 <= x < 1408 else topo, (x, F - 4))
    c.alpha_composite(g('ponte'), (512, T - 12))
    c.alpha_composite(g('aterro_oeste'), (128, T))
    c.alpha_composite(g('aterro_leste'), (1408, T))
    for x in (640, 1184): c.alpha_composite(g('pedras_secas'), (x, F - 36))
    for nome, x, ch in MIUDOS:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    for path, x, ch in COMBOIO:
        img = L(path); c.alpha_composite(img, (x, ch - img.height))
    for nome, frac in NPCS:
        img = L(f'characters/{nome}/{nome}_livre_e.png'); x = round(W * frac); c.alpha_composite(img, (x - 48, T - 80))
    nik = L('characters/niketas/niketas_equipado_d.png')
    for x, ch in ((80, F), (300, 608), (700, 672), (960, F)):
        c.alpha_composite(nik, (x - 48, ch - 80))
    return c


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/screenshots/v03_montagem.png')
    base = out.with_suffix('')
    c = monta(); c.save(f'{base}_1x.png')
    x3 = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    x3(c.crop((0, 408, 640, 768))).save(f'{base}_oeste.png')
    x3(c.crop((640, 408, 1280, 768))).save(f'{base}_meio.png')
    x3(c.crop((1280, 408, 1920, 768))).save(f'{base}_leste.png')
    x3(c.crop((440, 520, 1480, 720))).save(out.parent / 'v03_ponte_x3.png')
    print('ok')
