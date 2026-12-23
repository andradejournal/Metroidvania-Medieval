# Montagem de teste da P01 (não é a cena): junta as peças de cais_p01.js com o cais V3.
# Uso: python3 tools/sprites/elenco_v3/previa_p01.py docs/screenshots/p01_montagem.png
#   -> p01_montagem_1x.png (1280x360), _0.png e _1.png (as duas telas em 3x)
import sys
from PIL import Image
R='/home/cryptojedi/Documentos/METROIDVANIA MEDIEVAL/assets/'
L=lambda p: Image.open(R+p).convert('RGBA')
E='environment/cais_p01/'; V='environment/props/cais_v3/'
bg=L('backgrounds/porto/ceu_mar.png'); topo=L('environment/cais_jogavel/cantaria_topo.png'); corpo=L('environment/cais_jogavel/cantaria.png')
g={n:L(E+n+'.png') for n in 'navio_mercante prancha cais_borda agua_frente degrau_meio degrau_esq degrau_dir tabuas estaca escora arco_leste muro_quina amarra amarra_longa'.split()}
g['muralhas']=L('backgrounds/porto/muralhas.png')
agua=g['agua_frente'].crop((0,0,64,48))
nik=L('characters/niketas/niketas_equipado_d.png')
W=1280; chao=288; c=Image.new('RGBA',(W,360))
for x in range(0,W,640): c.alpha_composite(bg,(x,0))
for x in range(0,W,640): c.alpha_composite(g['muralhas'],(x,205-63))
def chao_at(x): return chao-24 if 384<=x<640 else chao
def prop(n,x,dy=0):
    im=L(V+n+'.png'); c.alpha_composite(im,(x,chao_at(x)-im.height+dy))
# navio atrás do tablado
c.alpha_composite(g['navio_mercante'],(-48,chao+30-110-6))
QX=160
for x in [10,74,138]: c.alpha_composite(g['estaca'],(x,chao+6))
for x in [22,86]: c.alpha_composite(g['escora'],(x,chao+8))
for x in range(0,QX,32): c.alpha_composite(g['tabuas'],(x,chao))
c.alpha_composite(g['prancha'],(40,chao-24))
for x in range(0,QX,64): c.alpha_composite(agua,(x,chao+28))
for x in range(QX,W,256):
    c.alpha_composite(topo,(x,chao))
    for y in range(chao+14,360,56): c.alpha_composite(corpo,(x,y))
c.alpha_composite(g['cais_borda'],(QX-16,chao))
# degrau 384..640
x=384; c.alpha_composite(g['degrau_esq'],(x,chao-24)); x+=16
while x<624: c.alpha_composite(g['degrau_meio'],(x,chao-24)); x+=64
c.alpha_composite(g['degrau_dir'],(624,chao-24))
# muro com o arco a leste
AX=1184
for y in range(chao-128-56*4,chao-128,56):
    for x in range(AX,W,256): c.alpha_composite(corpo,(x,y))
c.alpha_composite(g['arco_leste'],(AX,chao-128))
for y in range(chao-128-56*4,chao,56): c.alpha_composite(g['muro_quina'].crop((0,0,12,min(56,chao-y))),(AX-12,y))
# props
prop('cabeco_ferro',176); c.alpha_composite(g['amarra'],(150,chao-32))
prop('corda_enrolada',206); prop('barril',300); prop('barril_deitado',322); prop('caixas_empilhadas',420)
prop('sacos_empilhados',470); prop('anfora',520); prop('guindaste',700); prop('caixa_pano',830); prop('barril',860)
prop('saco_graos',1000); prop('cabeco_madeira',1100)
c.alpha_composite(nik,(102-48,chao-80))
c.save(sys.argv[1].replace('.png','_1x.png'))
for i in range(2): c.crop((i*640,0,i*640+640,360)).resize((1920,1080),Image.NEAREST).save(sys.argv[1].replace('.png',f'_{i}.png'))
