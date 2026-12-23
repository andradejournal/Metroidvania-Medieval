#!/usr/bin/env python3
"""Monta a nave O03 e o candelabro de primeiro plano em escala de jogo."""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
REFERENCIAS = RAIZ / "referencias/chatgpt/O"
SAIDA = RAIZ / "assets/backgrounds/ocrida/nave_o03.png"
CANDELABRO = RAIZ / "assets/environment/ocrida_o03/candelabro_frente.png"
W, H = 1280, 768


def main() -> None:
    origem = Image.open(REFERENCIAS / "O03_santa_sofia_profundidade.png").convert("RGB")
    quadro = Image.new("RGB", (W, H))
    # Coordenadas medidas na prancha normalizada: topo da galeria, fundo do piso
    # e borda da laje. O pé do jogador (704) deve cair dentro do opus sectile.
    faixas = ((0, 526, 0, 544), (526, 674, 544, 684),
              (674, 727, 684, 736), (727, H, 736, H))
    for y0, y1, destino0, destino1 in faixas:
        recorte = origem.crop((0, round(y0 * origem.height / H),
                               origem.width, round(y1 * origem.height / H)))
        quadro.paste(recorte.resize((W, destino1 - destino0), Image.Resampling.NEAREST),
                     (0, destino0))
    quadro.quantize(colors=96, dither=Image.Dither.NONE).convert("RGB").save(SAIDA)

    imagem = Image.open(REFERENCIAS / "O03_candelabro_frente.png").convert("RGBA")
    alfa = imagem.getchannel("A").point(lambda p: 255 if p >= 128 else 0)
    imagem.putalpha(alfa)
    imagem = imagem.crop(alfa.getbbox()).resize((28, 100), Image.Resampling.NEAREST)
    alfa = imagem.getchannel("A")
    imagem = imagem.convert("RGB").quantize(colors=32, dither=Image.Dither.NONE).convert("RGBA")
    imagem.putalpha(alfa)
    imagem.save(CANDELABRO)
    print(SAIDA, quadro.size)


if __name__ == "__main__":
    main()
