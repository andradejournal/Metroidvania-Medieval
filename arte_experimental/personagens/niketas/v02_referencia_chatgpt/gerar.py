"""Niketas v02: sprite a partir da referência do ChatGPT (perfil olhando à direita).

Fluxo: remove o fundo índigo por flood fill a partir das bordas, recorta,
reduz por média de área (BOX) até a altura alvo, limiariza o alfa,
quantiza as cores e limpa pixels órfãos. Gera duas paletas para comparar:
  - oficial: só cores de tools/lib/palette.py (vizinho mais próximo em Oklab);
  - livre: paleta adaptativa de N cores tirada da própria referência.

Rode da raiz do projeto:  python3 arte_experimental/personagens/niketas/v02_referencia_chatgpt/gerar.py
Só escreve nesta pasta.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
sys.path.insert(0, str(RAIZ / "tools"))
from lib.palette import all_colors, hex_to_rgb, to_oklab  # noqa: E402

REF = RAIZ / "arte_experimental/referencias/castrum_chatgpt/01_Niketas/01_Niketas_03_olha_direita.png"
NOME = "niketas_v02"
ALTURAS = (96, 128)         # resoluções altas; a oficial é 44 px
CORES_LIVRES = 32
TOL_FUNDO = 22              # tolerância do flood fill no fundo índigo
PAD = 4                     # margem transparente em volta do sprite


def remover_fundo(im: Image.Image) -> Image.Image:
    rgb = im.convert("RGB")
    marcado = rgb.copy()
    w, h = rgb.size
    chave = (255, 0, 255)
    for x in range(0, w, 8):
        for y in (0, h - 1):
            if marcado.getpixel((x, y)) != chave:
                ImageDraw.floodfill(marcado, (x, y), chave, thresh=TOL_FUNDO)
    for y in range(0, h, 8):
        for x in (0, w - 1):
            if marcado.getpixel((x, y)) != chave:
                ImageDraw.floodfill(marcado, (x, y), chave, thresh=TOL_FUNDO)
    alfa = Image.new("L", (w, h), 0)
    pa, pm = alfa.load(), marcado.load()
    for y in range(h):
        for x in range(w):
            if pm[x, y] != chave:
                pa[x, y] = 255
    out = rgb.convert("RGBA")
    out.putalpha(alfa)
    return out.crop(alfa.getbbox())


def reduzir(im: Image.Image, altura: int) -> Image.Image:
    w, h = im.size
    largura = max(1, round(w * altura / h))
    # pré-multiplica para a cor do fundo não vazar na borda
    r, g, b, a = im.split()
    preto = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pm = Image.composite(im, preto, a)
    cor = pm.convert("RGB").resize((largura, altura), Image.BOX)
    alfa = a.resize((largura, altura), Image.BOX)
    pc, pa = cor.load(), alfa.load()
    out = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    po = out.load()
    for y in range(altura):
        for x in range(largura):
            av = pa[x, y]
            if av >= 110:
                k = 255 / av
                c = pc[x, y]
                po[x, y] = (min(255, round(c[0] * k)), min(255, round(c[1] * k)), min(255, round(c[2] * k)), 255)
    return out


def _oklab_rgb(c: tuple[int, int, int]) -> tuple[float, float, float]:
    return to_oklab("#%02X%02X%02X" % c)


def quantizar_oficial(im: Image.Image) -> Image.Image:
    pal = [(hex_to_rgb(h), to_oklab(h)) for h in all_colors()]
    cache: dict = {}
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            if (r, g, b) not in cache:
                L, A, B = _oklab_rgb((r, g, b))
                cache[(r, g, b)] = min(
                    pal, key=lambda p: (p[1][0] - L) ** 2 * 1.0 + (p[1][1] - A) ** 2 * 2.2 + (p[1][2] - B) ** 2 * 2.2
                )[0]
            px[x, y] = (*cache[(r, g, b)], 255)
    return out


def quantizar_livre(im: Image.Image, n: int) -> Image.Image:
    rgb = im.convert("RGB")
    q = rgb.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    out = q.convert("RGBA")
    out.putalpha(im.split()[3])
    return out


def limpar_orfaos(im: Image.Image, passes: int = 1) -> Image.Image:
    """Pixel cuja cor não aparece em nenhum vizinho de 8 vira a cor mais comum dos vizinhos de 4."""
    out = im.copy()
    for _ in range(passes):
        src = out.copy()
        ps, po = src.load(), out.load()
        w, h = src.size
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                c = ps[x, y]
                if c[3] == 0:
                    continue
                viz8 = [ps[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                if c in viz8:
                    continue
                viz4 = [v for v in (ps[x - 1, y], ps[x + 1, y], ps[x, y - 1], ps[x, y + 1]) if v[3]]
                if len(viz4) < 3:
                    continue
                po[x, y] = max(set(viz4), key=viz4.count)
    return out


def emoldurar(im: Image.Image) -> Image.Image:
    """Margem transparente; pés no centro da base (origem nos pés)."""
    w, h = im.size
    out = Image.new("RGBA", (w + PAD * 2, h + PAD), (0, 0, 0, 0))
    out.paste(im, (PAD, PAD))
    return out


def ampliar(im: Image.Image, k: int, fundo=(41, 63, 80, 255)) -> Image.Image:
    base = Image.new("RGBA", im.size, fundo)
    base.alpha_composite(im)
    return base.resize((im.width * k, im.height * k), Image.NEAREST)


def contar_cores(im: Image.Image) -> int:
    return len({p for p in im.getdata() if p[3]})


def main() -> None:
    recorte = remover_fundo(Image.open(REF))
    saidas: list[tuple[str, Image.Image]] = []
    for alt in ALTURAS:
        base = reduzir(recorte, alt)
        for nome_pal, sprite in (
            ("oficial", quantizar_oficial(base)),
            ("livre", quantizar_livre(base, CORES_LIVRES)),
        ):
            sprite = emoldurar(limpar_orfaos(sprite))
            arq = f"{NOME}_{alt}px_{nome_pal}"
            sprite.save(AQUI / f"{arq}.png")
            saidas.append((f"{alt}px {nome_pal} ({contar_cores(sprite)} cores)", sprite))
            print(arq, sprite.size, contar_cores(sprite), "cores")

    # prancha comparativa: todas as versões na mesma escala de tela (x6 para 64 px, x? para 44 alinhado à base)
    k = 3
    alt_max = max(s.height for _, s in saidas) * k
    larg = sum(s.width * k + 24 for _, s in saidas) + 24
    prancha = Image.new("RGBA", (larg, alt_max + 48), (41, 63, 80, 255))
    x = 24
    for _, s in saidas:
        a = ampliar(s, k)
        prancha.alpha_composite(a, (x, 24 + alt_max - a.height))
        x += a.width + 24
    prancha.save(AQUI / f"{NOME}_comparacao_x{k}.png")


if __name__ == "__main__":
    main()
