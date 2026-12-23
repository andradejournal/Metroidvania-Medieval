# Montagem de teste da V01 (não é a cena): junta as peças de vale_v.js como o
# gen_prologo_graybox.py as põe na sala (1920x384, chão em y = 320). Sem parallax: os fundos
# repetem a cada 640 px. Também gera a prancha das peças soltas.
# Uso: python3 tools/sprites/elenco_v3/previa_v01.py docs/screenshots/v01_montagem.png
#   -> v01_montagem_1x.png (1920x384), _oeste/_meio/_leste.png (telas de 640x360 em 3x)
#      e v01_pecas_x3.png (prancha)
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/vale_v/'; P4 = 'environment/portao_p04/'; V = 'environment/props/cais_v3/'
g = lambda n: L(('backgrounds/vale/' if n in ('fundo_vale', 'colinas', 'bosque') else E) + n + '.png')
W, H, F = 1920, 384, 320

# Mesma lista que arte_v01() no gerador da cena: (peça, x, chão) com chão = topo de apoio.
ARVORES = [('carvalho', 96, F), ('cipreste', 300, F), ('arvore_b', 600, F - 24), ('cipreste', 930, F),
           ('carvalho', 1040, F), ('arvore_b', 1580, F), ('cipreste', 1736, F), ('cipreste', 1764, F)]
MIUDOS = [('arbusto_a', 20, F), ('pedra_b', 232, F), ('tufo_a', 360, F), ('samambaia', 384, F),
          ('flores', 640, F - 24), ('arbusto_b', 700, F - 24), ('pedra_a', 900, F), ('tufo_b', 960, F),
          ('cruz', 1160, F), ('flores', 1188, F), ('arbusto_a', 1236, F), ('pedra_c', 1490, F),
          ('tufo_a', 1610, F), ('arbusto_b', 1690, F), ('samambaia', 1840, F), ('pedra_a', 1880, F)]
FRENTE = [('moita_frente', 250), ('moita_frente', 1000), ('moita_frente', 1640)]


def monta(com_niketas=True):
    c = Image.new('RGBA', (W, H))
    for x in range(0, W, 640):
        c.alpha_composite(g('fundo_vale'), (x, 0))
        c.alpha_composite(g('colinas'), (x, 180))
        c.alpha_composite(g('bosque'), (x, F - 130))
    for nome, x, ch in ARVORES:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    terra, topo = L(P4 + 'terra.png'), g('estrada_topo')
    for x in range(0, W, 64):
        for y in range(F + 14, H, 56): c.alpha_composite(terra, (x, y))
        c.alpha_composite(topo, (x, F - 4))
    c.alpha_composite(g('outeiro'), (400, F - 28))
    c.alpha_composite(g('tronco'), (1276, F - 30))
    for nome, x, ch in MIUDOS:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    cx = L(V + 'caixa_pequena.png'); c.alpha_composite(cx, (1536, F - cx.height))
    if com_niketas:
        nik = L('characters/niketas/niketas_equipado_d.png')
        for x, ch in ((140, F), (640, F - 24), (1380, F - 24)):
            c.alpha_composite(nik, (x - 48, ch - 80))
    for nome, x in FRENTE:
        c.alpha_composite(g(nome), (x, H + 4 - g(nome).height))
    return c


def prancha():
    nomes = ('carvalho arvore_b cipreste tronco cruz arbusto_a arbusto_b samambaia tufo_a tufo_b '
             'flores pedra_a pedra_b pedra_c moita_frente estrada_topo').split()
    imgs = [g(n) for n in nomes]
    larg = sum(i.width + 8 for i in imgs) + 8
    p = Image.new('RGBA', (larg, 200), (0x9c, 0x5a, 0x70, 255))
    x = 8
    for i in imgs:
        p.alpha_composite(i, (x, 196 - i.height)); x += i.width + 8
    return p


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/screenshots/v01_montagem.png')
    base = out.with_suffix('')
    c = monta()
    c.save(f'{base}_1x.png')
    x3 = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    for nome, x in (('oeste', 0), ('meio', 480), ('leste', 1280)):
        x3(c.crop((x, 24, x + 640, 384))).save(f'{base}_{nome}.png')
    x3(prancha()).save(out.parent / 'v01_pecas_x3.png')
    print('ok', base)
