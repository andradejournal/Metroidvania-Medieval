"""Niketas v02 desenhado à mão: mapa ASCII em niketas_v02_mao.txt.

A referência do ChatGPT (perfil à direita) é o guia; a redução automática
de gerar.py serve só para conferir proporção. Cada caractere é uma cor das
rampas oficiais de tools/lib/palette.py.

Rode da raiz do projeto:
  python3 arte_experimental/personagens/niketas/v02_referencia_chatgpt/desenhar.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
sys.path.insert(0, str(RAIZ / "tools"))
from lib.palette import RAMPS, B, rgba  # noqa: E402

LEGENDA = {
    "0": B["sombra_profunda"],
    # manto (imperial)
    "1": RAMPS["imperial"][1], "2": RAMPS["imperial"][2], "3": RAMPS["imperial"][3],
    "4": RAMPS["imperial"][4], "5": RAMPS["imperial"][5],
    # ouro
    "g": RAMPS["ouro"][1], "G": RAMPS["ouro"][2], "Y": RAMPS["ouro"][3],
    # púrpura
    "q": RAMPS["purpura"][1], "P": RAMPS["purpura"][2], "Q": RAMPS["purpura"][3],
    # couro / lamela / botas
    "b": RAMPS["terracota"][0], "c": RAMPS["terracota"][1], "T": RAMPS["terracota"][2], "A": RAMPS["terracota"][3],
    # pele
    "x": RAMPS["pele"][0], "y": RAMPS["pele"][1], "s": RAMPS["pele"][2], "S": RAMPS["pele"][3],
    # cabelo e barba
    "h": RAMPS["pedra"][1],
    # malha do elmo
    "m": RAMPS["metal"][2], "M": RAMPS["metal"][3], "W": RAMPS["metal"][4],
}
FUNDO_PREVIA = (41, 63, 80, 255)


def carregar(arq: Path) -> Image.Image:
    linhas = [l.rstrip("\n") for l in arq.read_text().splitlines()]
    w = max(len(l) for l in linhas)
    im = Image.new("RGBA", (w, len(linhas)), (0, 0, 0, 0))
    px = im.load()
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha):
            if ch == ".":
                continue
            if ch not in LEGENDA:
                raise SystemExit(f"caractere desconhecido {ch!r} na linha {y}, coluna {x}")
            px[x, y] = rgba(LEGENDA[ch])
    return im


def emoldurar(im: Image.Image, largura: int = 32) -> Image.Image:
    """Quadro de largura fixa; pés (base) na última linha."""
    out = Image.new("RGBA", (largura, im.height + 2), (0, 0, 0, 0))
    out.paste(im, ((largura - im.width) // 2, 2))
    return out


def ampliar(im: Image.Image, k: int) -> Image.Image:
    base = Image.new("RGBA", im.size, FUNDO_PREVIA)
    base.alpha_composite(im)
    return base.resize((im.width * k, im.height * k), Image.NEAREST)


def main() -> None:
    sprite = emoldurar(carregar(AQUI / "niketas_v02_mao.txt"))
    sprite.save(AQUI / "niketas_v02_mao.png")
    k = 8
    grande = ampliar(sprite, k)
    # referência na mesma altura, ao lado
    from gerar import REF, remover_fundo  # noqa: E402
    ref = remover_fundo(Image.open(REF))
    alt = (sprite.height - 2) * k
    ref = ref.resize((round(ref.width * alt / ref.height), alt), Image.LANCZOS)
    prancha = Image.new("RGBA", (grande.width + ref.width + 48, grande.height + 32), FUNDO_PREVIA)
    prancha.alpha_composite(grande, (16, 16))
    prancha.alpha_composite(ref, (grande.width + 32, 16 + 2 * k))
    prancha.save(AQUI / "niketas_v02_mao_preview_x8.png")
    print("ok", sprite.size)


if __name__ == "__main__":
    main()
