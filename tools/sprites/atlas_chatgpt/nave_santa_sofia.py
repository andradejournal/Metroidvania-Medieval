#!/usr/bin/env python3
"""Nave de Santa Sofia (O03) a partir da prancha do ChatGPT (referencias/chatgpt/O/O03_santa_sofia.png).

A prancha casa com a colisão do graybox na escala 0.565 (as galerias caem em x 192 e 864 e a
passadeira em y 544 do quadro 1280x768, com o piso em y 704). Fluxo: reduz por BOX, quantiza numa
paleta única sem dither, estende as bordas (esquerda, direita e o alto repetem a última linha:
pilares e correntes seguem subindo) e grava em assets/environment/chatgpt/O/nave_o03.png.
"""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
ORIGEM = RAIZ / "referencias/chatgpt/O/O03_santa_sofia.png"
SAIDA = RAIZ / "assets/environment/chatgpt/O/nave_o03.png"
ESCALA, OX, OY, CORES = 0.565, 22, 338, 48
CENTRO0, CENTRO1 = 425, 855   # abside central (x no quadro final)
W, H = 1280, 768


def main() -> None:
    im = Image.open(ORIGEM).convert("RGB")
    w, h = round(im.width * ESCALA), round(im.height * ESCALA)
    im = im.resize((w, h), Image.BOX)
    quadro = Image.new("RGB", (W, H))
    # Alto: repete a primeira linha da peça; lados: repete a primeira e a última coluna.
    topo = im.crop((0, 0, w, 1)).resize((w, OY + 1), Image.NEAREST)
    # O facho de luz do canto não sobe pelo alto: fora da abside central o alto é a cor da parede.
    parede = im.getpixel((int(w * 0.30), 4))
    cor = topo.load()
    for x in range(w):
        if not (CENTRO0 <= x + OX <= CENTRO1):
            for y in range(OY + 1):
                cor[x, y] = parede
    quadro.paste(topo, (OX, 0))
    quadro.paste(im, (OX, OY))
    pe = H - (OY + h)
    if pe > 0:
        quadro.paste(Image.new("RGB", (w, pe), (38, 30, 46)), (OX, OY + h))   # laje escura sob o mosaico
    esq = quadro.crop((OX, 0, OX + 1, H)).resize((OX, H), Image.NEAREST)
    dir_ = quadro.crop((OX + w - 1, 0, OX + w, H)).resize((W - OX - w, H), Image.NEAREST)
    quadro.paste(esq, (0, 0))
    quadro.paste(dir_, (OX + w, 0))
    # O alto escurece em degradê: o teto some na sombra em vez de virar uma faixa lisa.
    px = quadro.load()
    for y in range(OY):
        k = 0.4 + 0.6 * (y / OY)
        for x in range(W):
            r, g, b = px[x, y]
            px[x, y] = (round(r * k), round(g * k), round(b * k))
    q = quadro.quantize(colors=CORES, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    q.convert("RGB").save(SAIDA)
    print(SAIDA, quadro.size)


if __name__ == "__main__":
    main()
