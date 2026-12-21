"""Maquete de escala: tela atual (480x270, Niketas oficial de 44 px) ao lado da
proposta (640x360, Niketas v03 de 70 px), ambas ampliadas para 1920x1080.

O cenário da proposta é o screenshot atual redimensionado em 4/3 (vizinho mais
próximo): serve só para julgar a escala do personagem, não a qualidade do fundo.
Rode da raiz do projeto ou desta pasta.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
CENA = RAIZ / "docs/screenshots/entardecer_setor1.png"
OFICIAL = RAIZ / "arte_experimental/personagens/niketas/v00_base_oficial/niketas_idle_f0.png"
V03 = AQUI / "niketas_v03.png"
CHAO_480 = 224


def pes(im: Image.Image) -> tuple[int, int]:
    """(x central, y da última linha opaca)."""
    caixa = im.getbbox()
    return (caixa[0] + caixa[2]) // 2, caixa[3]


def colocar(tela: Image.Image, sprite: Image.Image, x: int, chao: int) -> None:
    cx, base = pes(sprite)
    tela.alpha_composite(sprite, (x - cx, chao - base))


def main() -> None:
    cena = Image.open(CENA).convert("RGBA")

    atual = cena.copy()
    colocar(atual, Image.open(OFICIAL).convert("RGBA"), 200, CHAO_480)
    atual = atual.resize((1920, 1080), Image.NEAREST)

    proposta = cena.resize((640, 360), Image.NEAREST)
    chao = round(CHAO_480 * 4 / 3)
    colocar(proposta, Image.open(V03).convert("RGBA"), 267, chao)
    proposta.save(AQUI / "maquete_640x360.png")
    proposta = proposta.resize((1920, 1080), Image.NEAREST)

    lado = Image.new("RGBA", (1920 * 2 + 40, 1080), (16, 21, 29, 255))
    lado.alpha_composite(atual, (0, 0))
    lado.alpha_composite(proposta, (1960, 0))
    lado.convert("RGB").resize((1960, 540), Image.LANCZOS).save(AQUI / "maquete_atual_vs_proposta.png")
    proposta.convert("RGB").save(AQUI / "maquete_640x360_x3.png")
    print("ok")


if __name__ == "__main__":
    main()
