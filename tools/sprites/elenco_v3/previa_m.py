# Montagem de teste da M01 e da M02 (não é a cena): junta as peças de montanha_m.js como o
# gen_prologo_graybox.py as põe nas salas (1280x768, chão em y = 704). Sem parallax; a névoa
# entra com 35% de opacidade, como na cena.
# Uso: python3 tools/sprites/elenco_v3/previa_m.py docs/screenshots/m_montagem.png
#   -> m01_montagem_{1x,oeste,leste}.png, m02_montagem_{1x,oeste,leste}.png e m_pecas_x3.png
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[3] / 'assets'
L = lambda p: Image.open(R / p).convert('RGBA')
E = 'environment/montanha_m/'
g = lambda n: L(E + n + '.png')
W, H, F = 1280, 768, 704

# Mesmas listas que arte_m01() / arte_m02() no gerador da cena: (peça, x, chão).
M01 = dict(
    grandes=[('terracos', 128, 608), ('rochedo', 512, 544)],
    arvores=[('pinheiro', 30, F), ('arvore_seca', 440, F), ('pinheiro_b', 700, F - 160), ('pinheiro', 1000, F),
             ('pinheiro_b', 1140, F), ('arvore_seca', 1200, F)],
    miudos=[('zimbro', 20, F), ('pedra_fria_b', 420, F), ('capim_ralo', 480, F), ('zimbro', 760, F - 160),
            ('capim_ralo', 860, F - 160), ('pedra_fria_a', 960, F), ('capim_ralo', 1080, F), ('zimbro', 1180, F)],
    pegadas=[900, 964, 1028, 1092, 1156], farrapo=(1214, F - 78), pinhal=True)
M02 = dict(
    grandes=[('portal', 1028, 446), ('escadaria_rocha', 768, 576)],
    arvores=[('pinheiro_b', 60, F), ('arvore_seca', 300, F), ('pinheiro', 560, F), ('pinheiro_b', 1190, F)],
    miudos=[('pedra_fria_a', 200, F), ('zimbro', 400, F), ('capim_ralo', 650, F), ('lanterna_caida', 880, F),
            ('pedregulhos', 1150, F), ('capim_ralo', 1240, F)],
    pegadas=[640, 704, 768], farrapo=None, pinhal=False)


def monta(sala, nome):
    c = Image.new('RGBA', (W, H), (0x34, 0x32, 0x54, 255))
    nev = g('nevoa'); nev.putalpha(nev.getchannel('A').point(lambda a: a * 35 // 100))
    for x in range(0, W, 640):
        c.alpha_composite(g('fundo_montanha'), (x, F - 320))
        c.alpha_composite(g('serras'), (x, F - 250))
        c.alpha_composite(nev, (x, F - 160))
        if sala['pinhal']: c.alpha_composite(g('pinhal'), (x, F - 150))
        if nome == 'm02': c.alpha_composite(g('paredao'), (x, F - 300))
    for n, x, ch in sala['arvores']:
        img = g(n); c.alpha_composite(img, (x, ch - img.height))
    for x in range(0, W, 64):
        for y in range(F + 14, H, 56): c.alpha_composite(g('rocha_corpo'), (x, y))
        c.alpha_composite(g('trilha_topo'), (x, F - 4))
    for x in sala['pegadas']: c.alpha_composite(g('pegadas'), (x, F + 1))
    for n, x, y in sala['grandes']: c.alpha_composite(g(n), (x, y))
    for n, x, ch in sala['miudos']:
        img = g(n); c.alpha_composite(img, (x, ch - img.height))
    if sala['farrapo']: c.alpha_composite(g('farrapo'), sala['farrapo'])
    nik = L('characters/niketas/niketas_equipado_d.png')
    pos = ((100, F), (300, 608), (800, 544), (700, F)) if nome == 'm01' else ((200, F), (900, 608), (1000, 576), (1150, F))
    for x, ch in pos: c.alpha_composite(nik, (x - 48, ch - 80))
    return c


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/screenshots/m_montagem.png')
    x3 = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    for nome, sala in (('m01', M01), ('m02', M02)):
        c = monta(sala, nome); c.save(out.parent / f'{nome}_montagem_1x.png')
        x3(c.crop((0, 408, 640, 768))).save(out.parent / f'{nome}_montagem_oeste.png')
        x3(c.crop((560, 360, 1200, 720) if nome == 'm01' else (640, 380, 1280, 740))).save(out.parent / f'{nome}_montagem_leste.png')
    nomes = 'pinheiro pinheiro_b arvore_seca zimbro capim_ralo pedra_fria_a pedra_fria_b farrapo lanterna_caida pedregulhos terracos'.split()
    imgs = [g(n) for n in nomes]
    p = Image.new('RGBA', (sum(i.width + 8 for i in imgs) + 8, 190), (0x54, 0x43, 0x65, 255))
    x = 8
    for i in imgs: p.alpha_composite(i, (x, 186 - i.height)); x += i.width + 8
    x3(p).save(out.parent / 'm_pecas_x3.png')
    print('ok')
