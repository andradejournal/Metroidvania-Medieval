#!/usr/bin/env python3
"""Paredão do desfiladeiro (M02) a partir da faixa de fundo do ChatGPT (referencias/chatgpt/M/M01-M02_montanhas.png).

Pega a faixa de baixo (o penhasco), reduz por BOX na escala 0.64 do atlas M, escolhe o recorte de
640 px cujo perfil do topo melhor se repete (para o parallax emendar) e esfuma 40 px de emenda.
O céu acima dos picos é a primeira linha do recorte repetida para cima, até fechar 640x360.
Grava assets/environment/chatgpt/M/paredao.png (1280x360, RGBA).
"""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
ORIGEM = RAIZ / "referencias/chatgpt/M/M01-M02_montanhas.png"
SAIDA = RAIZ / "assets/environment/chatgpt/M/paredao.png"
ESCALA, LARG, ALT, EMENDA, CORES = 0.64, 640, 360, 40, 40
LINHA0, LINHA1 = 372, 690     # faixa do penhasco na prancha (px originais)


def topo_rocha(px, x: int, alt: int) -> int:
    """Primeira linha, de cima, onde começam 8 linhas seguidas que não são céu (as estrelas, soltas, não contam)."""
    def rocha(y: int) -> bool:
        r, g, b = px[x, y]
        return r - g >= 4   # céu: r ≈ g; rocha roxa: r bem acima de g
    for y in range(alt - 8):
        if all(rocha(y + k) for k in range(8)):
            return y
    return alt


def main() -> None:
    im = Image.open(ORIGEM).convert("RGB").crop((0, LINHA0, 2172, LINHA1))
    w, h = round(im.width * ESCALA), round(im.height * ESCALA)
    im = im.resize((w, h), Image.BOX)
    px = im.load()
    perfil = [topo_rocha(px, x, h) for x in range(w)]
    melhor, x0 = 1e9, 300
    for c in range(300, 330):   # só o miolo do penhasco: antes dele há serras, depois a escada e o portal
        d = sum(abs(perfil[c + i] - perfil[c + LARG - 1 - 6 + i]) for i in range(0, 6))
        d += abs(perfil[c] - perfil[c + LARG - 1])
        if d < melhor:
            melhor, x0 = d, c
    tile = im.crop((x0, 0, x0 + LARG, h))
    # Emenda: as últimas EMENDA colunas viram mistura com as que viriam depois (x0 + LARG ...).
    resto = im.crop((x0 + LARG, 0, min(w, x0 + LARG + EMENDA), h)) if x0 + LARG + EMENDA <= w else None
    if resto is not None:
        for i in range(EMENDA):
            t = i / EMENDA
            for y in range(h):
                a, b = tile.getpixel((LARG - EMENDA + i, y)), im.getpixel((x0 + i, y))
                tile.putpixel((LARG - EMENDA + i, y), tuple(round(a[k] * (1 - t) + b[k] * t) for k in range(3)))
    # Emenda sem salto no perfil: a faixa de 1280 px é o recorte seguido do seu espelho. O céu fica
    # transparente (acima do perfil da rocha), para as serras e as estrelas do fundo aparecerem.
    dupla = Image.new("RGB", (LARG * 2, h))
    dupla.paste(tile, (0, 0))
    dupla.paste(tile.transpose(Image.FLIP_LEFT_RIGHT), (LARG, 0))
    q = dupla.quantize(colors=CORES, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    saida = Image.new("RGBA", (LARG * 2, ALT), (0, 0, 0, 0))
    src, dst = q.load(), saida.load()
    bruto = [topo_rocha(src, x, h) for x in range(LARG * 2)]
    # Colunas de sombra escura contam como céu por engano: o perfil usa o menor topo da vizinhança.
    perfil2 = [min(bruto[max(0, x - 7):x + 8]) for x in range(LARG * 2)]
    for x in range(LARG * 2):
        t = perfil2[x]
        for y in range(t, h):
            dst[x, ALT - h + y] = src[x, y] + (255,)
    q = saida
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    q.save(SAIDA)
    print(SAIDA, "x0=", x0, "dif=", melhor, "altura do recorte", h)


if __name__ == "__main__":
    main()
