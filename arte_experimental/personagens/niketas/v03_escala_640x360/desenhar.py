"""Niketas v03 retocado à mão: mapa ASCII em niketas_v03_mao.txt (70 px de altura).

A base veio da redução da prancha do ChatGPT (gerar.py) e foi redesenhada em
clusters limpos. A paleta é própria, tirada da referência (fora da paleta
oficial; ver NOTAS.md). O selout de gerar.py é aplicado na saída.

Rode da raiz do projeto:
  python3 arte_experimental/personagens/niketas/v03_escala_640x360/desenhar.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from gerar import FUNDO_PREVIA, LARGURA_QUADRO, REF, ampliar, remover_fundo, selout

AQUI = Path(__file__).resolve().parent

LEGENDA = {
    # manto carmesim, escuro -> claro
    "r": "#2A0D18", "e": "#45121F", "d": "#6B1827", "c": "#8F242C", "b": "#A6292D", "a": "#C8432F",
    # ouro
    "y": "#7A4A24", "G": "#C0843A", "Y": "#E8B45E", "w": "#F6D995",
    # púrpura da túnica e do elmo
    "1": "#0F0A1A", "2": "#1C142B", "3": "#2B1F40", "4": "#3D2C56", "5": "#56427A",
    # lamela e couro
    "l": "#26140F", "m": "#45261A", "n": "#6A3C26", "o": "#8E5532", "p": "#B87A44", "q": "#DDA25C",
    # pele
    "s": "#3E2219", "t": "#6E3F2B", "u": "#9C6044", "v": "#C78A5E",
    # cabelo e barba
    "h": "#170E12", "i": "#2E1E1E",
    # malha
    "6": "#1E2230", "7": "#3A4050", "8": "#6A7080", "9": "#A0A6B0",
}


def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def carregar(arq: Path) -> Image.Image:
    linhas = arq.read_text().splitlines()
    im = Image.new("RGBA", (max(len(l) for l in linhas), len(linhas)), (0, 0, 0, 0))
    px = im.load()
    for y, linha in enumerate(linhas):
        for x, ch in enumerate(linha):
            if ch == ".":
                continue
            if ch not in LEGENDA:
                raise SystemExit(f"caractere desconhecido {ch!r} na linha {y}, coluna {x}")
            px[x, y] = (*_rgb(LEGENDA[ch]), 255)
    return im


def main() -> None:
    pal = [_rgb(h) for h in LEGENDA.values()]
    sprite = selout(carregar(AQUI / "niketas_v03_mao.txt"), pal)
    quadro = Image.new("RGBA", (LARGURA_QUADRO, sprite.height + 2), (0, 0, 0, 0))
    quadro.paste(sprite, ((LARGURA_QUADRO - sprite.width) // 2, 2))
    quadro.save(AQUI / "niketas_v03.png")

    k = 8
    grande = ampliar(quadro, k)
    ref = remover_fundo(Image.open(REF))
    alt = sprite.height * k
    ref = ref.resize((round(ref.width * alt / ref.height), alt), Image.LANCZOS)
    prancha = Image.new("RGBA", (grande.width + ref.width + 48, grande.height + 32), FUNDO_PREVIA)
    prancha.alpha_composite(grande, (16, 16))
    prancha.alpha_composite(ref, (grande.width + 32, 16 + 2 * k))
    prancha.save(AQUI / "niketas_v03_preview_x8.png")
    print("ok", quadro.size)


if __name__ == "__main__":
    main()
