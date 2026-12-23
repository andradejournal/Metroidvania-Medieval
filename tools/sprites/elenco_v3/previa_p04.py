# Montagem de teste da P04 (não é a cena): junta as peças de portao_p04.js como o
# gen_prologo_graybox.py as põe na sala (640x768, chão em y = 704).
# Uso: python3 tools/sprites/elenco_v3/previa_p04.py docs/screenshots/p04_montagem.png
#   -> p04_montagem_1x.png (640x768), _chao.png e _adarve.png (duas telas em 3x)
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/portao_p04/'; V = 'environment/props/cais_v3/'; CJ = 'environment/cais_jogavel/'
g = {n: L(E + n + '.png') for n in 'torre muralha_portao escada calcada_topo terra_topo terra portao_aberto carroca marco'.split()}
g['fundo'] = L('backgrounds/porto/fundo_p04.png')
W, H, F = 640, 768, 704
c = Image.new('RGBA', (W, H))
c.alpha_composite(g['fundo'], (0, 0))
c.alpha_composite(g['torre'], (392, 352))
c.alpha_composite(g['escada'], (96, 608))
c.alpha_composite(g['muralha_portao'], (384, 544))
c.alpha_composite(g['portao_aberto'], (508, 612))
c.alpha_composite(L(V + 'lanterna_parede.png'), (440, 614))
corpo = L(CJ + 'cantaria.png')
for x in range(0, 576, 64): c.alpha_composite(g['calcada_topo'], (x, F))
for x in range(0, 576, 256):
    for y in range(F + 14, H, 56): c.alpha_composite(corpo.crop((0, 0, min(256, 576 - x), 56)), (x, y))
for x in range(576, W, 64):
    for y in range(F + 14, H, 56): c.alpha_composite(g['terra'], (x, y))
    c.alpha_composite(g['terra_topo'], (x, F - 4))
def chao(img, x): c.alpha_composite(img, (x, F - img.height))
chao(g['carroca'], 0); chao(L(V + 'barril.png'), 300); chao(L(V + 'saco_graos.png'), 322); chao(g['marco'], 598)
nik = L('characters/niketas/niketas_equipado_d.png')
c.alpha_composite(nik, (200 - 48, F - 80)); c.alpha_composite(nik, (470 - 48, 576 - 80))
out = sys.argv[1]
c.save(out.replace('.png', '_1x.png'))
for nome, y in (('chao', H - 360), ('adarve', 360)):
    c.crop((0, y, W, y + 360)).resize((1920, 1080), Image.NEAREST).save(out.replace('.png', f'_{nome}.png'))
