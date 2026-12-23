# Montagem de teste da V04 (não é a cena): junta as peças de vale_v.js como o
# gen_prologo_graybox.py as põe na sala (1280x768, chão em y = 704). Sem parallax.
# Uso: python3 tools/sprites/elenco_v3/previa_v04.py docs/screenshots/v04_montagem.png
#   -> v04_montagem_1x.png, _oeste/_leste.png (telas de 640x360 em 3x) e v04_vigia_x3.png
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/vale_v/'; P4 = 'environment/portao_p04/'
g = lambda n: L(('backgrounds/vale/' if n in ('fundo_vale', 'colinas', 'bosque') else E) + n + '.png')
W, H, F = 1280, 768, 704
DY = F - 320

# Mesmas listas que arte_v04() no gerador da cena.
ARVORES = [('cipreste', 20, F), ('carvalho', 300, F - 128), ('arvore_b', 690, F), ('cipreste', 1010, F),
           ('carvalho', 1090, F), ('cipreste', 1230, F)]
MIUDOS = [('arbusto_a', 0, F), ('pedra_b', 40, F), ('tambor', 380, F), ('samambaia', 560, F),
          ('flores', 420, F - 128), ('tufo_a', 600, F - 128), ('capitel', 800, F - 192), ('tufo_b', 870, F - 192),
          ('pedra_c', 940, F - 192), ('coluna_quebrada', 1040, F), ('arbusto_b', 1150, F), ('pedra_a', 1200, F)]
FRENTE = [('moita_frente', 200), ('moita_frente', 1120)]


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
    c.alpha_composite(g('torre_vigia'), (768, 470))
    c.alpha_composite(g('muro_passagem'), (352, 576))
    c.alpha_composite(g('arco_ligacao'), (672, 544))
    c.alpha_composite(g('escada_sobe'), (64, 608))
    for nome, x, ch in MIUDOS:
        img = g(nome); c.alpha_composite(img, (x, ch - img.height))
    nik = L('characters/niketas/niketas_equipado_d.png')
    for x, ch in ((100, F), (300, 608), (500, 576), (720, 544), (960, 512), (500, F)):
        c.alpha_composite(nik, (x - 48, ch - 80))
    for nome, x in FRENTE:
        c.alpha_composite(g(nome), (x, H + 4 - g(nome).height))
    return c


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/screenshots/v04_montagem.png')
    base = out.with_suffix('')
    c = monta(); c.save(f'{base}_1x.png')
    x3 = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    x3(c.crop((0, 408, 640, 768))).save(f'{base}_oeste.png')
    x3(c.crop((560, 360, 1200, 720))).save(f'{base}_leste.png')
    nomes = 'escada_sobe muro_passagem arco_ligacao torre_vigia'.split()
    imgs = [g(n) for n in nomes]
    p = Image.new('RGBA', (sum(i.width + 8 for i in imgs) + 8, 250), (0x9c, 0x5a, 0x70, 255))
    x = 8
    for i in imgs: p.alpha_composite(i, (x, 246 - i.height)); x += i.width + 8
    x3(p).save(out.parent / 'v04_vigia_x3.png')
    print('ok')
