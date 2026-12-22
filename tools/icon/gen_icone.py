#!/usr/bin/env python3
"""Ícone do jogo (Android, janela, projeto) a partir do sprite do Niketas.

Busto do elenco V3 (elmo e escudo com o Chi-Rho) sobre o vinho de `icon.svg`, com moldura dourada,
em 48x48 px e ampliado por vizinho mais próximo (sem suavizar). Saída em assets/icon/:
  icone_48.png (fonte), icone_192.png (Android e projeto),
  icone_fg_432.png, icone_bg_432.png e icone_mono_432.png (ícone adaptativo do Android: frente, fundo e
  versão monocromática).
"""
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]
SPRITE = RAIZ / "assets/characters/niketas/niketas_equipado_d.png"
SAIDA = RAIZ / "assets/icon"
VINHO, VINHO_ESC = (72, 27, 36), (46, 16, 24)
OURO, OURO_ESC = (196, 155, 84), (122, 88, 44)
RECORTE = (30, 8, 76, 54)     # elmo, ombros e escudo (46x46)


def busto() -> Image.Image:
    return Image.open(SPRITE).convert("RGBA").crop(RECORTE)


def fundo(tam: int, moldura: bool) -> Image.Image:
    im = Image.new("RGBA", (tam, tam), VINHO + (255,))
    d = ImageDraw.Draw(im)
    for r in range(tam // 2, 0, -1):   # vinheta em degraus: mais escuro nas bordas
        t = r / (tam / 2)
        if t > 0.7:
            k = (t - 0.7) / 0.3
            cor = tuple(round(VINHO[i] * (1 - k) + VINHO_ESC[i] * k) for i in range(3))
            d.rectangle((tam // 2 - r, tam // 2 - r, tam // 2 + r - 1, tam // 2 + r - 1), outline=cor + (255,))
    if moldura:
        d.rectangle((1, 1, tam - 2, tam - 2), outline=OURO + (255,))
        d.rectangle((2, 2, tam - 3, tam - 3), outline=OURO_ESC + (255,))
        for x, y in ((1, 1), (tam - 2, 1), (1, tam - 2), (tam - 2, tam - 2)):   # cantos chanfrados
            im.putpixel((x, y), VINHO_ESC + (255,))
    return im


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    b = busto()
    ic = fundo(48, True)
    ic.alpha_composite(b, ((48 - b.width) // 2, 48 - 3 - b.height))
    ic.save(SAIDA / "icone_48.png")
    ic.resize((192, 192), Image.NEAREST).save(SAIDA / "icone_192.png")
    # Adaptativo: o Android corta a frente num círculo/squircle; a figura fica nos 2/3 do meio.
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    b5 = b.resize((b.width * 5, b.height * 5), Image.NEAREST)
    fg.alpha_composite(b5, ((432 - b5.width) // 2 - 25, (432 - b5.height) // 2 + 10))   # escudo e elmo no centro
    fg.save(SAIDA / "icone_fg_432.png")
    fundo(48, False).resize((432, 432), Image.NEAREST).save(SAIDA / "icone_bg_432.png")
    # Monocromático (ícones temáticos do Android 13+): só a silhueta, o sistema pinta a cor.
    mono = Image.new("RGBA", fg.size, (0, 0, 0, 0))
    mono.paste((255, 255, 255, 255), mask=fg.getchannel("A").point(lambda a: 255 if a > 127 else 0))
    mono.save(SAIDA / "icone_mono_432.png")
    print("ícones em", SAIDA.relative_to(RAIZ))


if __name__ == "__main__":
    main()
