#!/usr/bin/env python3
"""Fundos (camadas de parallax) a partir das pranchas de cenário do ChatGPT (referencias/chatgpt/<L>/*).

Cada fileira da prancha é um cenário já pintado em camadas (céu, serras, mata...). O script reduz a
fileira por BOX (ESCALA, a mesma do atlas), separa as camadas por cor (função `prof` de cada área:
0 céu e longe, 1 meio, 2 perto, 3 o que não é fundo, como rochas e chão) e monta cada camada no
MESMO quadro do asset oficial que ela substitui, com o chão da prancha na linha do chão da cena.
Assim as cenas e o gerador do Prólogo não mudam: só o PNG (promove.py faz a troca e arquiva o antigo).

  - o que fica atrás de uma camada mais perto vira a cor dominante da própria camada naquela linha
    (com o parallax, o vão entre os planos mostra corpo de serra, não um pedaço de árvore);
  - as faixas repetem a cada 640 px: a emenda mistura as últimas colunas com as de antes do começo;
  - o céu sobe repetindo um bloco da própria prancha, escurecendo até a cor do CeuTopo da cena.

Saída em assets/environment/chatgpt/<L>/fundo_*.png e prancha de revisão em
assets/environment/chatgpt/fundos_prancha.png.

    python3 tools/sprites/atlas_chatgpt/fundos_chatgpt.py [m v p h o]   # gera (todas, sem argumento)
    python3 tools/sprites/atlas_chatgpt/fundos_chatgpt.py --promove     # troca os oficiais (TROCAS)
"""
import sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[3]
REF = RAIZ / "referencias/chatgpt"
CG = RAIZ / "assets/environment/chatgpt"
ESCALA, LARG, EMENDA = 0.64, 640, 32
CEU_TOPO = (52, 50, 84)   # Color(0.2039, 0.1961, 0.3294): faixa de cima atrás de tudo nas cenas


# ---------------------------------------------------------------- utilidades

def fileira(arquivo: str, caixa: tuple) -> Image.Image:
    """Recorte (x0, y0, x1, y1) da prancha, reduzido por BOX na ESCALA."""
    im = Image.open(REF / arquivo).convert("RGB").crop(caixa)
    return im.resize((round(im.width * ESCALA), round(im.height * ESCALA)), Image.BOX)


def mapa(im: Image.Image, prof) -> list:
    px = im.load()
    return [[prof(px[x, y], y) for x in range(im.width)] for y in range(im.height)]


def perfil(m: list, x: int, teste, corrida: int = 4) -> int:
    """Primeira linha (de cima) onde começam `corrida` linhas seguidas que passam no teste."""
    h = len(m)
    for y in range(h - corrida):
        if all(teste(m[y + k][x]) for k in range(corrida)):
            return y
    return h


def suaviza(p: list, raio: int = 2) -> list:
    """Mínimo na vizinhança: uma coluna escura isolada não abre um buraco na silhueta."""
    return [min(p[max(0, x - raio):x + raio + 1]) for x in range(len(p))]


def desoculta(p: list, perto: list, folga: int = 2) -> list:
    """Topo de uma camada onde um plano mais perto o cobre (perto <= p + folga): interpola entre as
    colunas descobertas dos lados, para a silhueta da serra não copiar o pé dos pinheiros."""
    w = len(p)
    livre = [perto[x] > p[x] + folga for x in range(w)]
    out = p[:]
    x = 0
    while x < w:
        if livre[x]:
            x += 1
            continue
        a = x
        while x < w and not livre[x]:
            x += 1
        ya = p[a - 1] if a > 0 else (p[x] if x < w else p[a])
        yb = p[x] if x < w else ya
        for k in range(a, x):
            t = (k - a + 1) / (x - a + 1)
            out[k] = round(ya * (1 - t) + yb * t)
    return out


def sem_hastes(p: list, larg: int = 2, alt: int = 8) -> list:
    """Tira do perfil pontas finas (até `larg` px) e altas (mais de `alt` px), como mastros e
    estacas; as cruzes das cúpulas, baixas, ficam."""
    w = len(p)
    out = p[:]
    for x in range(w):
        esq = max(p[max(0, x - larg):x + 1])
        dir_ = max(p[x:min(w, x + larg + 1)])
        aberto = min(esq, dir_)
        if aberto - p[x] > alt:
            out[x] = aberto
    return out


def moda_linha(im: Image.Image, m: list, nivel: int) -> list:
    """Cor mais comum do nível em cada linha (None se a linha não tem o nível)."""
    px, out = im.load(), []
    for y in range(im.height):
        c = Counter(px[x, y] for x in range(im.width) if m[y][x] == nivel)
        out.append(c.most_common(1)[0][0] if c else None)
    ult = next((c for c in out if c), (0, 0, 0))
    for y in range(len(out)):   # linhas sem o nível herdam a de cima
        out[y] = out[y] or ult
        ult = out[y]
    return out


def tapado(m: list, x: int, y: int, nivel: int) -> bool:
    """Pixel de um plano mais longe cercado pelo plano da camada (furo de 1 px numa copa): fica."""
    h, w = len(m), len(m[0])
    viz = [m[yy][xx] >= nivel for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
           if 0 <= xx < w and 0 <= yy < h]
    return sum(viz) >= 3


def vazio_ligado(m: list, topo: list, nivel: int) -> list:
    """Máscara (h x w) do que é plano mais longe (céu, lago) E se liga, por vizinhos, ao céu acima de
    `topo`: o lago entre as casas vaza; uma janela azulada no meio da parede, não."""
    from collections import deque
    h, w = len(m), len(m[0])
    vaz = [[False] * w for _ in range(h)]
    fila = deque()
    for x in range(w):
        for y in range(min(topo[x], h)):
            vaz[y][x] = True
            fila.append((x, y))
    while fila:
        x, y = fila.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and not vaz[yy][xx] and m[yy][xx] < nivel:
                vaz[yy][xx] = True
                fila.append((xx, yy))
    return vaz


def sem_ilhas(img: Image.Image) -> Image.Image:
    """Apaga os pedaços opacos que não se ligam à linha de baixo (brilho do lago, nuvem solta)."""
    from collections import deque
    w, h = img.size
    a = img.getchannel("A").load()
    liga = [[False] * w for _ in range(h)]
    fila = deque((x, h - 1) for x in range(w) if a[x, h - 1])
    for x, y in fila:
        liga[y][x] = True
    while fila:
        x, y = fila.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and not liga[yy][xx] and a[xx, yy]:
                liga[yy][xx] = True
                fila.append((xx, yy))
    out = img.copy()
    for y in range(h):
        for x in range(w):
            if a[x, y] and not liga[y][x]:
                out.putpixel((x, y), (0, 0, 0, 0))
    return out


def camada(im: Image.Image, m: list, topo: list, fim: list, nivel: int, opaca: bool = False,
           alcance: int = 80) -> Image.Image:
    """RGBA: transparente acima de `topo` (a não ser `opaca`), a prancha entre `topo` e `fim` (sem
    os pixels de planos mais longe, como o céu entre as copas, a não ser furos de 1 px) e,
    de `fim` para baixo (o que um plano mais perto tapa), o pixel do nível mais próximo na MESMA
    linha (até `alcance` colunas): o corpo da serra segue o relevo dos lados. Sem vizinho, repete
    a linha de cima; no fim de tudo, a cor dominante do nível na linha."""
    w, h = im.size
    moda = moda_linha(im, m, nivel)
    src, saida = im.load(), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = saida.load()
    for y in range(h):
        livres = [x for x in range(w) if topo[x] <= y < fim[x] and m[y][x] == nivel]
        j = 0
        for x in range(w):
            if y < topo[x] and not opaca:
                continue
            if y < fim[x]:
                if opaca or m[y][x] >= nivel or tapado(m, x, y, nivel):
                    dst[x, y] = src[x, y] + (255,)
                continue
            while j + 1 < len(livres) and abs(livres[j + 1] - x) <= abs(livres[j] - x):
                j += 1
            if livres and abs(livres[j] - x) <= alcance:
                dst[x, y] = src[livres[j], y] + (255,)
            elif y > 0 and dst[x, y - 1][3]:
                dst[x, y] = dst[x, y - 1]
            else:
                dst[x, y] = moda[y] + (255,)
    return saida


def silhueta(img: Image.Image) -> bool:
    return img.mode == "RGBA" and img.getchannel("A").getextrema()[0] == 0


def junta(partes: list) -> Image.Image:
    """Cola recortes lado a lado misturando EMENDA colunas em cada junção."""
    total = sum(p.width for p in partes) - EMENDA * (len(partes) - 1)
    out = Image.new("RGBA", (total, partes[0].height), (0, 0, 0, 0))
    x, seco = 0, any(silhueta(p) for p in partes)
    for i, p in enumerate(partes):
        if i == 0:
            out.paste(p, (0, 0))
        else:
            out.paste(p.crop((EMENDA, 0, p.width, p.height)), (x + EMENDA, 0))
            for k in range(EMENDA):
                t = (k + 0.5) / EMENDA
                for y in range(p.height):
                    out.putpixel((x + k, y), mistura(out.getpixel((x + k, y)), p.getpixel((k, y)), t, seco))
        x += p.width - EMENDA
    return out


def mistura(a: tuple, b: tuple, t: float, seco: bool = False) -> tuple:
    """Mistura de cor (céu, fundo opaco); com `seco` (camada com silhueta), corte seco no meio da
    emenda: misturar árvore com árvore faz blocos."""
    if seco or a[3] == 0 or b[3] == 0:
        return a if t < 0.5 else b
    return tuple(round(a[k] * (1 - t) + b[k] * t) for k in range(3)) + (255,)


def ladrilho(faixa: Image.Image, x0: int) -> Image.Image:
    """LARG colunas a partir de x0 + EMENDA; as últimas EMENDA misturam com as de antes do começo,
    então a coluna LARG-1 emenda com a 0 quando o Parallax2D repete."""
    assert x0 + LARG + EMENDA <= faixa.width, (x0, faixa.width)
    t = faixa.crop((x0 + EMENDA, 0, x0 + EMENDA + LARG, faixa.height))
    seco = silhueta(faixa)
    for k in range(EMENDA):
        f = (k + 0.5) / EMENDA
        for y in range(faixa.height):
            t.putpixel((LARG - EMENDA + k, y), mistura(t.getpixel((LARG - EMENDA + k, y)), faixa.getpixel((x0 + k, y)), f, seco))
    return t


def melhor_x0(faixa: Image.Image, faixa_x: range) -> int:
    """Começo cujo perfil de alfa mais se parece com o de LARG colunas depois (emenda menos visível)."""
    a = faixa.getchannel("A").load()
    h = faixa.height

    def topo(x):
        return next((y for y in range(h) if a[x, y]), h)
    melhor, x0 = 1e9, faixa_x.start
    for c in faixa_x:
        d = sum(abs(topo(c + i) - topo(c + LARG + i)) for i in range(EMENDA))
        if d < melhor:
            melhor, x0 = d, c
    return x0


def ceu_acima(im: Image.Image, altura: int, bloco: tuple, faixas: int = 7) -> Image.Image:
    """Estende `im` para cima até `altura` com um degradê em faixas lisas (pixel art), da cor média
    das linhas bloco[0]..bloco[1] da prancha até CEU_TOPO no alto; a emenda de cada faixa é um
    xadrez de 2 linhas. Nada é esticado."""
    extra = altura - im.height
    if extra <= 0:
        return im.crop((0, im.height - altura, im.width, im.height))
    b0, b1 = bloco
    px = im.load()
    amostra = [px[x, y][:3] for y in range(b0, b1) for x in range(0, im.width, 3)]
    base = tuple(sum(c[k] for c in amostra) / len(amostra) for k in range(3))
    out = Image.new(im.mode, (im.width, altura))
    out.paste(im, (0, extra))
    alt_f = extra / faixas

    def cor(i):   # faixa 0 no alto (CEU_TOPO), faixa `faixas` encosta na prancha
        t = (i / faixas) ** 0.8
        c = tuple(round(CEU_TOPO[k] * (1 - t) + base[k] * t) for k in range(3))
        return c + ((255,) if im.mode == "RGBA" else ())
    o = out.load()
    for y in range(extra):
        i = int(y / alt_f)
        dentro = y - i * alt_f
        for x in range(im.width):
            j = i
            if dentro < 2 and i > 0 and (x + y) % 2 == 0:
                j = i - 1
            o[x, y] = cor(j)
    return out


def no_quadro(camada_img: Image.Image, chao_prancha: int, w: int, h: int, chao_quadro: int) -> Image.Image:
    """Põe a camada num quadro w x h com a linha `chao_prancha` dela na linha `chao_quadro`.
    Do chão para baixo (fica sob o piso da cena) é uma cor só: a mais comum logo acima do chão."""
    dy = chao_quadro - chao_prancha
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(camada_img.crop((0, 0, camada_img.width, chao_prancha)), (0, dy))
    faixa = camada_img.crop((0, max(0, chao_prancha - 6), camada_img.width, chao_prancha))
    cheios = [c for c in faixa.get_flattened_data() if c[3]]
    if cheios:
        corpo = Counter(cheios).most_common(1)[0][0]
        a = out.getchannel("A").load()
        for x in range(w):
            if a[x, chao_quadro - 1]:   # só onde a camada chega ao chão
                out.paste(corpo, (x, chao_quadro, x + 1, h))
    return out


def fundo_opaco(fundo: Image.Image, x0: int, chao_prancha: int, h: int, chao_quadro: int, bloco: tuple) -> Image.Image:
    """Camada do fundo (opaca): ladrilho, céu estendido para cima e chão da prancha no chão do quadro."""
    t = ladrilho(fundo, x0)
    dy = chao_quadro - chao_prancha
    if dy > 0:
        t = ceu_acima(t, t.height + dy, bloco)
        chao_prancha += dy
    return no_quadro(t, chao_prancha, LARG, h, chao_quadro)


def quantiza(img: Image.Image, cores: int) -> Image.Image:
    a = img.getchannel("A")
    q = img.convert("RGB").quantize(colors=cores, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = q.convert("RGBA")
    q.putalpha(a.point(lambda v: 255 if v >= 128 else 0))
    return q


def sem_frestas(img: Image.Image) -> Image.Image:
    """Tapa a fresta de 1 px (pixel transparente com as duas colunas vizinhas opacas na mesma linha)
    com a cor da vizinha da esquerda. Vem dos recortes por coluna (perfil, limpa, camada): uma coluna
    clara da prancha vira céu e o fundo de trás aparece por ela. Circular em x, como o Parallax2D."""
    w, h = img.size
    a = img.getchannel("A").load()
    out = img.copy()
    px = out.load()
    for y in range(h):
        for x in range(w):
            if not a[x, y] and a[(x - 1) % w, y] and a[(x + 1) % w, y]:
                px[x, y] = px[(x - 1) % w, y]
    return out


def sem_vaos(img: Image.Image, larg: int = 6) -> Image.Image:
    """Tapa o vazio que não é céu: (1) o que não se liga à linha de cima por vizinhos transparentes
    (furo dentro da serra, buraco no muro); (2) a fenda de até `larg` px que desce até a linha de
    baixo (a base do pinhal é maciça). Cada trecho da linha recebe a cor das vizinhas opacas, metade
    de cada lado; sem vizinha na linha, a de baixo. Circular em x."""
    from collections import deque
    w, h = img.size
    out = img.copy()
    px = out.load()
    a = out.getchannel("A").load()
    ceu = [[False] * w for _ in range(h)]
    fila = deque((x, 0) for x in range(w) if not a[x, 0])
    for x, y in fila:
        ceu[y][x] = True
    while fila:
        x, y = fila.popleft()
        for xx, yy in (((x - 1) % w, y), ((x + 1) % w, y), (x, y - 1), (x, y + 1)):
            if 0 <= yy < h and not ceu[yy][xx] and not a[xx, yy]:
                ceu[yy][xx] = True
                fila.append((xx, yy))
    poco = [False] * w   # coluna transparente desde a linha de baixo até a linha atual
    for y in range(h - 1, -1, -1):
        poco = [poco[x] or y == h - 1 for x in range(w)]
        vazio = [not px[x, y][3] for x in range(w)]
        poco = [poco[x] and vazio[x] for x in range(w)]
        if all(vazio):
            continue
        ini = next(x for x in range(w) if not vazio[x])   # começa num opaco: trechos não cruzam o 0
        x = 1
        while x <= w:
            if not vazio[(ini + x) % w]:
                x += 1
                continue
            s = x
            while vazio[(ini + x) % w]:
                x += 1
            trecho = [(ini + k) % w for k in range(s, x)]
            preso = any(not ceu[y][c] for c in trecho)
            fenda = len(trecho) <= larg and all(poco[c] for c in trecho)
            if preso or fenda:
                esq, dir_ = px[(ini + s - 1) % w, y], px[(ini + x) % w, y]
                for k, c in enumerate(trecho):   # `poco` fica: a fenda tapada continua subindo
                    px[c, y] = esq if k < len(trecho) / 2 else dir_
    return out


def sem_ilhas_circular(img: Image.Image) -> Image.Image:
    """sem_ilhas com a coluna LARG-1 vizinha da 0: depois do ladrilho, um pedaço solto que caiu na
    emenda (metade em cada ponta) some; o que se liga ao chão pelo outro lado da emenda fica."""
    from collections import deque
    w, h = img.size
    a = img.getchannel("A").load()
    liga = [[False] * w for _ in range(h)]
    fila = deque((x, h - 1) for x in range(w) if a[x, h - 1])
    for x, y in fila:
        liga[y][x] = True
    while fila:
        x, y = fila.popleft()
        for xx, yy in (((x - 1) % w, y), ((x + 1) % w, y), (x, y - 1), (x, y + 1)):
            if 0 <= yy < h and not liga[yy][xx] and a[xx, yy]:
                liga[yy][xx] = True
                fila.append((xx, yy))
    out = img.copy()
    px = out.load()
    for y in range(h):
        for x in range(w):
            if a[x, y] and not liga[y][x]:
                px[x, y] = (0, 0, 0, 0)
    return out


def grava(img: Image.Image, letra: str, nome: str, cores: int) -> Path:
    destino = CG / letra / (nome + ".png")
    destino.parent.mkdir(parents=True, exist_ok=True)
    img = quantiza(img, cores)
    if silhueta(img):   # camada recortada (as opacas, céu e mar, não têm alfa 0); depois da
        img = sem_ilhas_circular(sem_vaos(sem_vaos(sem_frestas(img))))   # paleta: só copia cor que já existe
        # (a 2ª passada fecha o pé de uma fenda larga cujo meio a 1ª tapou: virou vão preso)
    img.save(destino)
    print(destino.relative_to(RAIZ), img.size)
    return destino


# ---------------------------------------------------------------- M: montanha (hora azul)

def prof_m(c: tuple, y: int) -> int:
    r, g, b = c
    lum = (r + g + b) / 3
    if r > g and b < g:
        return 2                   # tronco seco
    if g - r >= 5 and r < 40:
        return 2                   # pinheiro
    if g - r >= 3 or lum > 140:
        return 3                   # rocha, capim, chão
    if r - g >= 3 and lum < 62:
        return 1                   # serra escura
    return 0                       # céu, picos e névoa rosada


def area_m() -> list:
    im = fileira("M/M01-M02_montanhas.png", (20, 18, 2160, 358))
    m = mapa(im, prof_m)
    w, h = im.size
    CHAO = 195                     # linha do capim na fileira reduzida
    p1 = suaviza([perfil(m, x, lambda v: v == 1, 3) for x in range(w)])
    p2 = suaviza([perfil(m, x, lambda v: v >= 2, 5) for x in range(w)], 1)
    fim0 = [min(a, b) for a, b in zip(p1, p2)]
    # Só os trechos sem as rochas e degraus da M01 (são jogáveis, não fundo), nas três camadas.
    trechos = ((972, 1370), (0, 210), (470, 600))

    def tira(c):
        return junta([c.crop((a, 0, b, h)) for a, b in trechos])
    p1 = desoculta(p1, p2)
    fundo = tira(camada(im, m, [0] * w, fim0, 0, opaca=True, alcance=w))
    serra = tira(camada(im, m, p1, p2, 1))
    pinho = tira(camada(im, m, p2, [h] * w, 2))
    x0 = melhor_x0(pinho, range(0, pinho.width - LARG - EMENDA + 1))
    return [grava(fundo_opaco(fundo, x0, CHAO, 384, 320, (8, 40)), "M", "fundo_montanha", 40),
            grava(no_quadro(ladrilho(serra, x0), CHAO, LARG, 300, 250), "M", "serras", 24),
            grava(no_quadro(ladrilho(pinho, x0), CHAO, LARG, 170, 150), "M", "pinhal", 24)]


# ---------------------------------------------------------------- V: vale (pôr do sol)

def prof_v(c: tuple, y: int) -> int:
    r, g, b = c
    lum = (r + g + b) / 3
    if lum > 165:
        return 0                   # sol e brilho do horizonte
    if lum < 72 or b < g - 4:
        return 2                   # mata, copas, troncos, capim e pedras do chão
    if y > 25 and lum < 118:
        return 1                   # colinas roxas (o roxo do alto do céu fica acima da linha 25)
    return 0                       # céu


def longe(c: Image.Image, escala: float, tom: tuple, quanto: float) -> Image.Image:
    """Mesma silhueta, menor (BOX) e puxada para o tom do ar: um plano mais distante."""
    r = c.resize((round(c.width * escala), round(c.height * escala)), Image.BOX)
    px = r.load()
    for y in range(r.height):
        for x in range(r.width):
            p = px[x, y]
            if p[3] < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = tuple(round(p[k] * (1 - quanto) + tom[k] * quanto) for k in range(3)) + (255,)
    return r


def area_v() -> list:
    im = fileira("V/V01-V04_vale.png", (8, 6, 2166, 174))
    # Sem o mar e o sol da ponta oeste nem o barranco que sobe a leste: estrada plana.
    im = im.crop((110, 0, 1085, im.height))
    m = mapa(im, prof_v)
    w, h = im.size
    CHAO = 97                      # topo do chão de terra na fileira reduzida
    p2 = suaviza([perfil(m, x, lambda v: v >= 2, 6) for x in range(w)], 1)
    m0 = [[0 if v <= 1 else 2 for v in linha] for linha in m]   # céu e colinas roxas: um plano só
    fundo = camada(im, m0, [0] * w, p2, 0, opaca=True, alcance=w)
    mata = camada(im, m, p2, [h] * w, 2)
    x0 = melhor_x0(mata, range(0, w - LARG - EMENDA, 2))
    # Mata distante (0.5): a mesma mata a 70 %, no roxo das colinas; a emenda de 640 sai de
    # duas voltas da faixa reduzida.
    dist = longe(mata.crop((0, 0, w, CHAO)), 0.7, (112, 74, 108), 0.55)
    dist = junta([dist, dist])
    xd = melhor_x0(dist, range(0, dist.width - LARG - EMENDA, 2))
    return [grava(fundo_opaco(fundo, x0, CHAO, 384, 320, (1, 8)), "V", "fundo_vale", 40),
            grava(no_quadro(ladrilho(dist, xd), dist.height, LARG, 204, 112), "V", "colinas", 20),
            grava(no_quadro(ladrilho(mata, x0), CHAO, LARG, 150, 130), "V", "bosque", 32)]


# ---------------------------------------------------------------- P: porto de Dirráquio (fim de tarde)

def lum(c: tuple) -> float:
    return (c[0] + c[1] + c[2]) / 3


def limpa(im: Image.Image, m: list) -> Image.Image:
    """Opaca: fica o pixel de nível 0; os outros viram o pixel de nível 0 mais próximo na linha
    (sem nenhum na linha, o de cima)."""
    w, h = im.size
    src, out = im.load(), Image.new("RGBA", (w, h))
    dst = out.load()
    for y in range(h):
        livres = [x for x in range(w) if m[y][x] == 0]
        j = 0
        for x in range(w):
            if m[y][x] == 0:
                dst[x, y] = src[x, y] + (255,)
                continue
            while j + 1 < len(livres) and abs(livres[j + 1] - x) <= abs(livres[j] - x):
                j += 1
            dst[x, y] = (src[livres[j], y] + (255,)) if livres else (dst[x, y - 1] if y else (0, 0, 0, 255))
    return out


def mar_abaixo(faixa: Image.Image, altura: int, passo: int = 211, escurece: float = 0.35) -> Image.Image:
    """Mar: repete a faixa (já do tamanho do quadro e emendável em x) para baixo; cada volta anda
    `passo` px para o lado, para a repetição não formar colunas, e as voltas de baixo escurecem
    em degraus (o mar perto do cais fica mais fundo)."""
    out = Image.new("RGBA", (faixa.width, altura))
    voltas = (altura + faixa.height - 1) // faixa.height
    for v in range(voltas):
        d = (v * passo) % faixa.width
        volta = Image.new("RGBA", faixa.size)
        volta.paste(faixa.crop((d, 0, faixa.width, faixa.height)), (0, 0))
        volta.paste(faixa.crop((0, 0, d, faixa.height)), (faixa.width - d, 0))
        k = 1 - escurece * min(1.0, v / max(1, voltas - 1))
        volta = Image.eval(volta.convert("RGB"), lambda c: round(c * k)).convert("RGBA")
        out.paste(volta, (0, v * faixa.height))
    return out


def area_p() -> list:
    im = fileira("P/P01-P04_porto.png", (8, 6, 2166, 176))
    w, h = im.size
    HZ, MAR = 68, (70, 87)          # linha do horizonte e faixa de mar na fileira reduzida
    px = im.load()

    def ceu(c):
        return lum(c) >= 98 and c[0] > c[1] + 20
    # Céu: só os pixels de céu de cada linha (sem cidade, colinas, mastros); o resto vem do vizinho.
    m = [[0 if ceu(px[x, y]) else 2 for x in range(w)] for y in range(HZ)]
    ceu_t = ladrilho(limpa(im.crop((0, 0, w, HZ)), m), 100)
    # Mar: trecho de 160 px sem barcos, redes nem caixas, alternado com o espelho (água emenda sem
    # costura: 4 x 160 = 640).
    mar = im.crop((772, MAR[0], 932, MAR[1])).convert("RGBA")
    mar_t = Image.new("RGBA", (LARG, mar.height))
    for i in range(4):
        mar_t.paste(mar if i % 2 == 0 else mar.transpose(Image.FLIP_LEFT_RIGHT), (i * 160, 0))
    # Cidade de Dirráquio (muralhas, torres, cúpulas): a silhueta escura sobre o céu; as redes de
    # pesca do cais (castanhas, na frente) viram o muro vizinho.
    cid = im.crop((440, 0, 1140, HZ))
    mc = mapa(cid, lambda c, y: 0 if lum(c) < 98 and c[2] >= c[1] else 2)
    topo = sem_hastes([perfil(mc, x, lambda v: v == 0, 3) for x in range(cid.width)])
    for x in range(180, 266):        # a rede de pesca do cais (x 625..700 na fileira) fica na frente
        for y in range(44, HZ):
            mc[y][x] = 2
    cidade = limpa(cid, [[v if y >= topo[x] - 0 else 2 for x, v in enumerate(linha)] for y, linha in enumerate(mc)])
    for x in range(cid.width):
        for y in range(min(topo[x], HZ)):
            cidade.putpixel((x, y), (0, 0, 0, 0))
    for x in range(cid.width):   # janelas acesas e frestas dentro da silhueta continuam como na prancha
        for y in range(topo[x], HZ):
            if mc[y][x] == 2 and not (180 <= x < 266 and y >= 44) and lum(cid.getpixel((x, y))) >= 98 \
                    and cid.getpixel((x, y))[2] >= cid.getpixel((x, y))[1] - 30:
                cidade.putpixel((x, y), cid.getpixel((x, y)) + (255,))
    cidade_t = ladrilho(cidade, melhor_x0(cidade, range(0, cid.width - LARG - EMENDA + 1)))

    def ceu_mar(alt: int, horizonte: int) -> Image.Image:
        q = Image.new("RGBA", (LARG, alt))
        q.paste(ceu_acima(ceu_t, horizonte, (0, 8)), (0, 0))
        q.paste(mar_abaixo(mar_t, alt - horizonte), (0, horizonte))
        return q
    saidas = [grava(ceu_mar(360, 206), "P", "ceu_mar", 40)]   # horizonte onde as cenas põem as muralhas
    mur = Image.new("RGBA", (LARG, 64), (0, 0, 0, 0))
    mur.paste(cidade_t.crop((0, HZ - 64, LARG, HZ)), (0, 0))
    saidas.append(grava(mur, "P", "muralhas", 32))
    # Portão (P04, sala de 640x768, chão em 704, sem parallax): o mesmo céu e mar, a cidade no horizonte.
    p4 = ceu_mar(768, 612)
    p4.alpha_composite(cidade_t.crop((0, 0, LARG, HZ)), (0, 612 - HZ))
    saidas.append(grava(p4, "P", "fundo_p04", 48))
    # Fachadas da praça (P03, parallax 0.7): o casario da fileira 3, sem o vão do porto (sol e barco)
    # e sem a arcada (que é jogável).
    f3 = fileira("P/P01-P04_porto.png", (8, 407, 2166, 582))
    m3 = mapa(f3, lambda c, y: 0 if (c[0] - c[1] > 25 and c[2] > c[1] + 8) or lum(c) > 190
              or (c[0] - c[1] > 60 and lum(c) > 140) else 1)
    t3 = suaviza([perfil(m3, x, lambda v: v == 1, 4) for x in range(f3.width)], 1)
    m3 = [[1] * f3.width for _ in range(f3.height)]   # abaixo do perfil é tudo parede: sem furos
    fach = camada(f3, m3, t3, [f3.height] * f3.width, 1)
    fach = junta([fach.crop((a, 0, b, f3.height)) for a, b in ((0, 252), (355, 685), (1030, 1381))])
    x3 = melhor_x0(fach, range(0, fach.width - LARG - EMENDA + 1))
    saidas.append(grava(no_quadro(ladrilho(fach, x3), 100, LARG, 144, 144), "P", "fachadas", 40))
    return saidas


# ---------------------------------------------------------------- O: Ócrida (lago e cidade no morro)

def espelhada(a: Image.Image) -> Image.Image:
    """a + a espelhada: emenda sem costura com o dobro da largura."""
    out = Image.new("RGBA", (a.width * 2, a.height))
    out.paste(a.convert("RGBA"), (0, 0))
    out.paste(a.convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT), (a.width, 0))
    return out


def area_o() -> list:
    # Céu, serras e lago de Ócrida: a faixa larga da fileira do povoado (H01), que é o mesmo lago
    # visto da outra margem; ciprestes e copas na frente viram o céu/serra vizinho da linha.
    hv = fileira("H/H01-H03_povoado.png", (0, 0, 2172, 220))
    HZ = 58                        # margem do lago na fileira reduzida
    ceu = hv.crop((230, 0, 230 + LARG + EMENDA, HZ))
    pc = ceu.load()
    mh = [[0 if (pc[x, y][2] > pc[x, y][1] + 5 and lum(pc[x, y]) > 70) or lum(pc[x, y]) > 200 else 2
           for x in range(ceu.width)]
          for y in range(HZ)]
    ceu = ladrilho(limpa(ceu, mh), 0)
    # Lago: a água limpa da margem leste de O01 (160 px, alternada com o espelho: 4 x 160 = 640).
    agua = fileira("O/O01-O03_ocrida.png", (0, 0, 2172, 233)).crop((1100, 106, 1260, 137)).convert("RGBA")
    lago = Image.new("RGBA", (LARG, agua.height))
    for i in range(4):
        lago.paste(agua if i % 2 == 0 else agua.transpose(Image.FLIP_LEFT_RIGHT), (i * 160, 0))
    q = Image.new("RGBA", (LARG, 360))
    q.paste(ceu_acima(ceu, 206, (0, 6)), (0, 0))   # margem na altura do horizonte do ceu_mar
    q.paste(mar_abaixo(lago, 360 - 206, passo=160), (0, 206))
    saidas = [grava(q, "O", "fundo_ocrida", 40)]
    # Cidade no morro (O01/O02, parallax 0.7): do primeiro cipreste ao fim do morro, cortada no
    # topo do terraço; embaixo, o corpo do morro.
    cid = fileira("O/O01-O03_ocrida.png", (0, 0, 2172, 233)).crop((308, 0, 1000, 96))

    def ceu_o(c, y):
        r, g, b = c
        ceu = b - g > 36 or (r - g > 45 and lum(c) > 100 and b > g + 10) or (r - g > 80 and lum(c) > 140 and b > 105)
        return 0 if ceu else 1
    mc = mapa(cid, ceu_o)
    topo = sem_hastes(suaviza([perfil(mc, x, lambda v: v == 1, 4) for x in range(cid.width)], 1))
    vaz = vazio_ligado(mc, topo, 1)
    morro = camada(cid, [[0 if vaz[y][x] else 1 for x in range(cid.width)] for y in range(cid.height)],
                   topo, [cid.height] * cid.width, 1)   # o lago entre as casas fica vazado
    morro = sem_ilhas(morro)
    x0 = melhor_x0(morro, range(0, cid.width - LARG - EMENDA + 1, 2))
    saidas.append(grava(no_quadro(ladrilho(morro, x0), 94, LARG, 220, 200), "O", "casario_o01", 40))
    return saidas


# ---------------------------------------------------------------- H: povoado (aldeia na encosta)

def area_h() -> list:
    im = fileira("H/H01-H03_povoado.png", (0, 0, 2172, 220))
    vila = im.crop((700, 0, 1390, im.height))

    def fundo_h(c, y):
        r, g, b = c
        return 0 if b > g + 5 or (r - g > 60 and b > g - 15 and lum(c) > 120) else 1
    mv = mapa(vila, fundo_h)
    topo = sem_hastes(suaviza([perfil(mv, x, lambda v: v == 1, 4) for x in range(vila.width)], 1))
    vaz = vazio_ligado(mv, topo, 1)
    casas = camada(vila, [[0 if vaz[y][x] else 1 for x in range(vila.width)] for y in range(vila.height)],
                   topo, [vila.height] * vila.width, 1)   # o lago entre as casas fica vazado
    casas = sem_ilhas(casas)
    x0 = melhor_x0(casas, range(0, vila.width - LARG - EMENDA + 1))
    return [grava(no_quadro(ladrilho(casas, x0), 118, LARG, 144, 144), "H", "casario_rural", 40)]


AREAS = {"m": area_m, "v": area_v, "p": area_p, "o": area_o, "h": area_h}


def prancha(arquivos: list) -> None:
    ims = [Image.open(a).convert("RGBA") for a in arquivos]
    h = sum(i.height + 14 for i in ims)
    out = Image.new("RGBA", (LARG * 2, h), (255, 0, 255, 255))
    d, y = ImageDraw.Draw(out), 0
    for a, i in zip(arquivos, ims):
        d.text((2, y), Path(a).relative_to(CG).as_posix(), fill=(0, 0, 0, 255))
        out.alpha_composite(i, (0, y + 12))
        out.alpha_composite(i, (LARG, y + 12))   # repetida: mostra a emenda
        y += i.height + 14
    out.save(CG / "fundos_prancha.png")


# Fundo gerado aqui -> asset oficial que ele substitui (mesmo quadro; as cenas não mudam).
TROCAS = [
    ("M/fundo_montanha", "../backgrounds/montanha/fundo_montanha"), ("M/serras", "../backgrounds/montanha/serras"),
    ("M/pinhal", "../backgrounds/montanha/pinhal"),
    ("V/fundo_vale", "../backgrounds/vale/fundo_vale"), ("V/colinas", "../backgrounds/vale/colinas"), ("V/bosque", "../backgrounds/vale/bosque"),
    ("P/ceu_mar", "../backgrounds/porto/ceu_mar"), ("P/muralhas", "../backgrounds/porto/muralhas"),
    ("P/fachadas", "../backgrounds/porto/fachadas"), ("P/fundo_p04", "../backgrounds/porto/fundo_p04"),
    ("O/fundo_ocrida", "../backgrounds/ocrida/fundo_ocrida"), ("O/casario_o01", "../backgrounds/ocrida/casario_o01"),
    ("H/casario_rural", "../backgrounds/povoado/casario_rural"),
]
GERADORES = "`cais_jogavel.js`, `cais_p01.js`, `praca_p03.js`, `portao_p04.js`, `vale_v.js`, `montanha_m.js`, " \
    "`povoado_h.js` e `ocrida_o01.js` (em `tools/sprites/elenco_v3/`)"


def promove() -> None:
    """Arquiva cada fundo antigo em assets/assets_antigos/ (promove.arquiva) e põe o novo no caminho
    oficial; registra a tabela na seção "Fundos" do LEIA-ME."""
    import shutil
    sys.path.insert(0, str(Path(__file__).parent))
    from promove import ENV, arquiva, rotulo
    linhas = []
    for novo, oficial in TROCAS:
        fonte = CG / (novo + ".png")
        moveu = arquiva(oficial)
        destino = ENV / (oficial + ".png")
        a, b = Image.open(fonte).size, (Image.open(destino).size if destino.exists() else None)
        shutil.copy2(fonte, destino)
        linhas.append(f"| `{rotulo(oficial)}.png` | `chatgpt/{novo}.png` ({a[0]}x{a[1]}) | "
                      f"{'arquivado' if moveu else 'já arquivado'} |")
        assert b is None or b == a, (oficial, a, b)
    doc = RAIZ / "assets/assets_antigos/LEIA-ME.md"
    texto = doc.read_text(encoding="utf-8")
    secao = ("## Fundos (camadas de parallax)\n\n"
             "Feitos por `tools/sprites/atlas_chatgpt/fundos_chatgpt.py` a partir das pranchas de cenário do ChatGPT\n"
             "(`referencias/chatgpt/<L>/*_<area>.png`), no mesmo quadro do antigo e com o chão da prancha na linha do\n"
             f"chão da cena. Os geradores antigos destes fundos, {GERADORES}, os sobrescreveriam.\n\n"
             "| Oficial (antigo está aqui) | Fundo novo (origem) | Estado |\n|---|---|---|\n" + "\n".join(linhas) + "\n")
    if "## Fundos (camadas de parallax)" in texto:
        ini = texto.index("## Fundos (camadas de parallax)")
        fim = texto.find("\n## ", ini + 1)
        texto = texto[:ini] + secao + (texto[fim + 1:] if fim >= 0 else "")
    else:
        texto = texto.rstrip("\n") + "\n\n" + secao
    doc.write_text(texto, encoding="utf-8")
    print(len(linhas), "fundos promovidos")


def main() -> None:
    args = sys.argv[1:]
    if args == ["--promove"]:
        promove()
        return
    pedidas = args or list(AREAS)
    feitos = []
    for k in pedidas:
        feitos += AREAS[k]()
    prancha(feitos)


if __name__ == "__main__":
    main()
