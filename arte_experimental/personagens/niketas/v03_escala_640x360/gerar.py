"""Niketas v03: escala inspirada no Blasphemous 2 (tela 640x360, personagem ~70 px).

Fluxo híbrido:
  1. remove o fundo índigo da prancha do ChatGPT (perfil olhando à direita);
  2. quantiza a prancha em alta resolução numa paleta própria de N cores;
  3. reduz por MODA: cada pixel final recebe a cor mais frequente do bloco
     (pesada para o centro), o que mantém clusters nítidos em vez da média borrada;
     a versão por MÉDIA (BOX) também é gerada para comparar;
  4. limpa pixels órfãos e aplica selout: borda externa escurecida, exceto a
     borda voltada para a esquerda (luz a oeste), que fica como contraluz;
  5. aplica as correções à mão de correcoes.txt (rosto, mãos, etc.).

Rode da raiz do projeto:
  python3 arte_experimental/personagens/niketas/v03_escala_640x360/gerar.py
Só escreve nesta pasta.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
REF = RAIZ / "arte_experimental/referencias/castrum_chatgpt/01_Niketas/01_Niketas_03_olha_direita.png"
NOME = "niketas_v03"
ALTURA = 70
CORES = 40
TOL_FUNDO = 22
LARGURA_QUADRO = 48
FUNDO_PREVIA = (41, 63, 80, 255)


# ------------------------------------------------------------------ recorte
def remover_fundo(im: Image.Image) -> Image.Image:
    rgb = im.convert("RGB")
    marcado = rgb.copy()
    w, h = rgb.size
    chave = (255, 0, 255)
    bordas = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 8) for x in (0, w - 1)]
    for p in bordas:
        if marcado.getpixel(p) != chave:
            ImageDraw.floodfill(marcado, p, chave, thresh=TOL_FUNDO)
    alfa = Image.new("L", (w, h), 0)
    pa, pm = alfa.load(), marcado.load()
    for y in range(h):
        for x in range(w):
            if pm[x, y] != chave:
                pa[x, y] = 255
    out = rgb.convert("RGBA")
    out.putalpha(alfa)
    return out.crop(alfa.getbbox())


# ------------------------------------------------------------------ paleta
def paleta_propria(recorte: Image.Image, n: int) -> list[tuple[int, int, int]]:
    """Paleta tirada só dos pixels opacos (o fundo não rouba cores)."""
    px = [p[:3] for p in recorte.getdata() if p[3]]
    amostra = Image.new("RGB", (len(px), 1))
    amostra.putdata(px)
    q = amostra.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()[: n * 3]
    return [tuple(pal[i : i + 3]) for i in range(0, len(pal), 3)]


def _luma(c) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def mais_proxima(c, pal):
    return min(pal, key=lambda p: (p[0] - c[0]) ** 2 * 0.3 + (p[1] - c[1]) ** 2 * 0.59 + (p[2] - c[2]) ** 2 * 0.11)


def indexar(recorte: Image.Image, pal) -> list[list]:
    """Mapa 2D de cores da paleta (None = transparente)."""
    w, h = recorte.size
    px = recorte.load()
    cache: dict = {}
    mapa = []
    for y in range(h):
        linha = []
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                linha.append(None)
                continue
            c = (r, g, b)
            if c not in cache:
                cache[c] = mais_proxima(c, pal)
            linha.append(cache[c])
        mapa.append(linha)
    return mapa


# ------------------------------------------------------------------ redução
def reduzir_moda(recorte: Image.Image, pal, altura: int) -> Image.Image:
    mapa = indexar(recorte, pal)
    w, h = recorte.size
    largura = round(w * altura / h)
    sx, sy = w / largura, h / altura
    out = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    po = out.load()
    for ty in range(altura):
        y0, y1 = int(ty * sy), max(int(ty * sy) + 1, int((ty + 1) * sy))
        for tx in range(largura):
            x0, x1 = int(tx * sx), max(int(tx * sx) + 1, int((tx + 1) * sx))
            cx, cy = (x0 + x1 - 1) / 2, (y0 + y1 - 1) / 2
            votos: Counter = Counter()
            vazio = 0.0
            for y in range(y0, y1):
                for x in range(x0, x1):
                    peso = 1.0 / (1.0 + ((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2)
                    c = mapa[y][x]
                    if c is None:
                        vazio += peso
                    else:
                        votos[c] += peso
            total = vazio + sum(votos.values())
            if votos and sum(votos.values()) / total >= 0.45:
                po[tx, ty] = (*votos.most_common(1)[0][0], 255)
    return out


def reduzir_media(recorte: Image.Image, pal, altura: int) -> Image.Image:
    w, h = recorte.size
    largura = round(w * altura / h)
    a = recorte.split()[3]
    pm = Image.composite(recorte, Image.new("RGBA", recorte.size, (0, 0, 0, 0)), a)
    cor = pm.convert("RGB").resize((largura, altura), Image.BOX).load()
    alfa = a.resize((largura, altura), Image.BOX).load()
    out = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    po = out.load()
    for y in range(altura):
        for x in range(largura):
            if alfa[x, y] >= 115:
                k = 255 / alfa[x, y]
                c = tuple(min(255, round(v * k)) for v in cor[x, y])
                po[x, y] = (*mais_proxima(c, pal), 255)
    return out


# ------------------------------------------------------------------ limpeza
def limpar_orfaos(im: Image.Image) -> Image.Image:
    src = im.copy()
    out = im.copy()
    ps, po = src.load(), out.load()
    w, h = src.size
    for y in range(h):
        for x in range(w):
            c = ps[x, y]
            if not c[3]:
                continue
            viz8 = [ps[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx or dy) and 0 <= x + dx < w and 0 <= y + dy < h]
            if c in viz8:
                continue
            viz4 = [ps[x + dx, y + dy] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < w and 0 <= y + dy < h and ps[x + dx, y + dy][3]]
            if len(viz4) >= 3:
                po[x, y] = max(set(viz4), key=viz4.count)
            elif not viz4:
                po[x, y] = (0, 0, 0, 0)
    return out


def selout(im: Image.Image, pal) -> Image.Image:
    """Borda externa num tom mais escuro e frio do próprio material.
    A borda que encosta no vazio só pela esquerda fica como contraluz."""
    escuro: dict = {}
    for c in pal:
        alvo = (c[0] * 0.55, c[1] * 0.55, c[2] * 0.62 + 6)
        candidatos = [p for p in pal if _luma(p) < _luma(c) - 12] or [min(pal, key=_luma)]
        escuro[c] = mais_proxima(alvo, candidatos)
    src = im.copy()
    out = im.copy()
    ps, po = src.load(), out.load()
    w, h = src.size

    def vazio(x, y):
        return not (0 <= x < w and 0 <= y < h) or not ps[x, y][3]

    for y in range(h):
        for x in range(w):
            c = ps[x, y]
            if not c[3]:
                continue
            v_esq, v_dir, v_cima, v_baixo = vazio(x - 1, y), vazio(x + 1, y), vazio(x, y - 1), vazio(x, y + 1)
            if not (v_esq or v_dir or v_cima or v_baixo):
                continue
            if v_esq and not (v_dir or v_baixo):
                continue  # contraluz a oeste
            po[x, y] = (*escuro[c[:3]], 255)
    return out


# ------------------------------------------------------------------ correções à mão
def aplicar_correcoes(im: Image.Image, arq: Path) -> Image.Image:
    """correcoes.txt: blocos com cabeçalho 'x y' seguido de linhas de caracteres.
    Legenda no topo do arquivo: 'C = #RRGGBB'. '.' = não mexe, ' ' = não mexe, '_' = apaga."""
    if not arq.exists():
        return im
    out = im.copy()
    po = out.load()
    legenda: dict[str, tuple] = {}
    origem = None
    dy = 0
    for bruta in arq.read_text().splitlines():
        linha = bruta.rstrip()
        if not linha or linha.startswith("#"):
            continue
        if "=" in linha and len(linha.split("=")[0].strip()) == 1:
            k, v = (s.strip() for s in linha.split("=", 1))
            v = v.lstrip("#")
            legenda[k] = (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)
            continue
        if linha.startswith("@"):
            x, y = (int(v) for v in linha[1:].split())
            origem, dy = (x, y), 0
            continue
        if origem is None:
            continue
        for dx, ch in enumerate(linha):
            if ch in ". ":
                continue
            x, y = origem[0] + dx, origem[1] + dy
            if 0 <= x < out.width and 0 <= y < out.height:
                po[x, y] = (0, 0, 0, 0) if ch == "_" else legenda[ch]
        dy += 1
    return out


# ------------------------------------------------------------------ saída
def emoldurar(im: Image.Image) -> Image.Image:
    """Quadro de largura fixa, pés centrados na última linha (origem nos pés)."""
    out = Image.new("RGBA", (LARGURA_QUADRO, im.height + 2), (0, 0, 0, 0))
    out.paste(im, ((LARGURA_QUADRO - im.width) // 2, 2))
    return out


def ampliar(im: Image.Image, k: int, fundo=FUNDO_PREVIA) -> Image.Image:
    base = Image.new("RGBA", im.size, fundo)
    base.alpha_composite(im)
    return base.resize((im.width * k, im.height * k), Image.NEAREST)


def cores(im: Image.Image) -> int:
    return len({p for p in im.getdata() if p[3]})


def main() -> None:
    recorte = remover_fundo(Image.open(REF))
    pal = paleta_propria(recorte, CORES)

    media = selout(limpar_orfaos(reduzir_media(recorte, pal, ALTURA)), pal)
    moda_bruta = limpar_orfaos(reduzir_moda(recorte, pal, ALTURA))
    moda_bruta.save(AQUI / f"{NOME}_moda_bruta.png")  # base para as correções (sem selout)
    moda = selout(moda_bruta, pal)
    final = aplicar_correcoes(moda, AQUI / "correcoes.txt")

    for nome, im in (("media", media), ("moda", moda), ("final", final)):
        q = emoldurar(im)
        q.save(AQUI / f"{NOME}_{nome}.png")
        print(f"{NOME}_{nome}", q.size, cores(q), "cores")

    # comparação: referência | média | moda | final, ampliado 6x
    k = 6
    fichas = [ampliar(emoldurar(im), k) for im in (media, moda, final)]
    alt = fichas[0].height
    ref = recorte.resize((round(recorte.width * (alt - 2 * k) / recorte.height), alt - 2 * k), Image.LANCZOS)
    larg = ref.width + sum(f.width for f in fichas) + 16 * 5
    prancha = Image.new("RGBA", (larg, alt + 32), FUNDO_PREVIA)
    x = 16
    prancha.alpha_composite(ref, (x, 16 + 2 * k))
    x += ref.width + 16
    for f in fichas:
        prancha.alpha_composite(f, (x, 16))
        x += f.width + 16
    prancha.save(AQUI / f"{NOME}_comparacao_x{k}.png")


if __name__ == "__main__":
    main()
