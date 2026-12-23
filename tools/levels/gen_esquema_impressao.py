#!/usr/bin/env python3
"""Esquema das salas do Prólogo em caixas, para imprimir e rabiscar (A4, 300 dpi).

Lê salas, tamanhos e ligações de gen_prologo_graybox.py (SALAS, LIGACOES_H, POCOS,
ATALHOS), então acompanha o graybox: mudou o gerador, rode este de novo.

Páginas:
  1. Visão geral: todas as salas em caixas iguais, na posição do mini mapa.
  2. Porto e Vale, caixas proporcionais ao tamanho (1 módulo = 640x384 px).
  3. Montanha, Povoado e Ócrida, proporcionais.
  4. Catacumbas (com a M02 por cima), proporcionais.
  5. Folha em branco com a grade de módulos, para desenhar salas novas.

Saída: docs/level_design/esquema_impressao/ (PDF com as 5 páginas + um PNG por página).
    python3 tools/levels/gen_esquema_impressao.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_prologo_graybox as G  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/level_design/esquema_impressao"
DPI = 300
MM = DPI / 25.4
FONTES = Path("/usr/share/fonts/truetype/dejavu")

TAM = {sid: (l, a) for sid, _, l, a, _ in G.SALAS}
REGIAO = {"P": ("Porto de Dirráquio", (232, 240, 250)), "V": ("Vale do Genuso", (232, 246, 232)),
          "M": ("Montanhas da Candávia", (243, 238, 230)), "H": ("Povoado", (250, 244, 226)),
          "O": ("Ócrida", (244, 234, 246)), "D": ("Catacumbas almanasianas", (236, 236, 236))}
TINTA = (25, 25, 25)
CINZA = (150, 150, 150)
CLARO = (205, 205, 205)


def fonte(pt: float, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONTES / nome), round(pt * DPI / 72))


def px(v: float) -> int:
    return round(v * MM)


class Pagina:
    def __init__(self, paisagem: bool, titulo: str, numero: int):
        w, h = (297, 210) if paisagem else (210, 297)
        self.w, self.h = w, h
        self.img = Image.new("RGB", (px(w), px(h)), "white")
        self.d = ImageDraw.Draw(self.img)
        self.texto(10, 8, "IMAGO DEI · Prólogo (Via Egnatia)", 9, cor=CINZA)
        self.texto(10, 13, titulo, 15, negrito=True)
        self.texto(w - 10, 8, f"pág. {numero}/5", 9, cor=CINZA, ancora="ra")

    def texto(self, x, y, s, pt, negrito=False, cor=TINTA, ancora="la"):
        self.d.text((px(x), px(y)), s, font=fonte(pt, negrito), fill=cor, anchor=ancora)

    def linha(self, pts, cor=TINTA, larg=0.35, tracejado=False):
        pts = [(px(x), px(y)) for x, y in pts]
        if not tracejado:
            self.d.line(pts, fill=cor, width=max(1, px(larg)), joint="curve")
            return
        passo, vazio = px(2.2), px(1.4)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            comp = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            t = 0.0
            while t < comp:
                t1 = min(t + passo, comp)
                a = (x0 + (x1 - x0) * t / comp, y0 + (y1 - y0) * t / comp)
                b = (x0 + (x1 - x0) * t1 / comp, y0 + (y1 - y0) * t1 / comp)
                self.d.line([a, b], fill=cor, width=max(1, px(larg)))
                t = t1 + vazio

    def seta(self, pts, cor=TINTA, larg=0.35, tracejado=False, dupla=False):
        self.linha(pts, cor, larg, tracejado)
        self._ponta(pts[-2], pts[-1], cor)
        if dupla:
            self._ponta(pts[1], pts[0], cor)

    def _ponta(self, a, b, cor, tam=2.0):
        (x0, y0), (x1, y1) = a, b
        dx, dy = x1 - x0, y1 - y0
        n = (dx * dx + dy * dy) ** 0.5 or 1
        ux, uy = dx / n, dy / n
        p1 = (x1 - ux * tam + uy * tam * 0.5, y1 - uy * tam - ux * tam * 0.5)
        p2 = (x1 - ux * tam - uy * tam * 0.5, y1 - uy * tam + ux * tam * 0.5)
        self.d.polygon([(px(x1), px(y1)), (px(p1[0]), px(p1[1])), (px(p2[0]), px(p2[1]))], fill=cor)

    def caixa(self, sid, x, y, w, h, grade=None, detalhe=True):
        cor = REGIAO[sid[0]][1]
        self.d.rectangle([px(x), px(y), px(x + w), px(y + h)], fill=cor)
        if grade:  # subdivisão em módulos, pontilhada
            l, a = grade
            for i in range(1, l):
                self.linha([(x + w * i / l, y), (x + w * i / l, y + h)], CLARO, 0.2, True)
            for j in range(1, a):
                self.linha([(x, y + h * j / a), (x + w, y + h * j / a)], CLARO, 0.2, True)
        self.d.rectangle([px(x), px(y), px(x + w), px(y + h)], outline=TINTA, width=px(0.5))
        nome = G.EXIBIR[sid]
        if detalhe:
            l, a = TAM[sid]
            self.texto(x + 2, y + 1.8, sid, 11, negrito=True)
            self.texto(x + 2, y + 7, nome, 8)
            self.texto(x + w - 1.5, y + 1.8, f"{l}×{a}", 7, cor=CINZA, ancora="ra")
        else:
            self.texto(x + w / 2, y + 3.2, sid, 9, negrito=True, ancora="mm")
            partes = nome.split(" ", 1) if len(nome) > 10 else [nome]
            for i, parte in enumerate(partes):
                self.texto(x + w / 2, y + 7.3 + i * 2.6, parte, 5.5, ancora="mm")

    def linhas_notas(self, x, y, w, h, titulo="Notas"):
        self.texto(x, y, titulo, 9, negrito=True)
        yy = y + 9
        while yy < y + h:
            self.linha([(x, yy), (x + w, yy)], CLARO, 0.25)
            yy += 7

    def legenda(self, x, y, regioes):
        self.texto(x, y, "Legenda", 9, negrito=True)
        yy = y + 6
        self.seta([(x, yy), (x + 10, yy)], dupla=True)
        self.texto(x + 13, yy - 1.6, "passagem lateral (porta)", 7)
        yy += 5
        self.seta([(x + 5, yy - 1.5), (x + 5, yy + 3)])
        self.texto(x + 13, yy - 0.6, "poço / queda (seta = sentido)", 7)
        yy += 6
        self.seta([(x, yy), (x + 10, yy)], tracejado=True)
        self.texto(x + 13, yy - 1.6, "atalho de mão única", 7)
        yy += 5
        self.texto(x, yy, "2×1 = largura × altura, em módulos", 7, cor=CINZA)
        self.texto(x, yy + 3.6, "(1 módulo = 640×384 px)", 7, cor=CINZA)
        yy += 8.5
        for letra in regioes:
            nome, cor = REGIAO[letra]
            self.d.rectangle([px(x), px(yy), px(x + 6), px(yy + 3.5)], fill=cor, outline=TINTA)
            self.texto(x + 8, yy + 0.1, nome, 7)
            yy += 5
        return yy

    def salvar(self, caminho: Path):
        self.img.save(caminho, dpi=(DPI, DPI))


def desenha_ligacoes(p: Pagina, r: dict, outras: dict | None = None, pular=()):
    """r: sid -> (x, y, w, h) em mm. Ligação com sala fora da página vira seta com rótulo.
    `pular`: salas cujas ligações não se desenham aqui (ou pares (A, B) desenhados à mão)."""
    outras = outras or {}
    for a, b in G.LIGACOES_H:
        if a in pular or b in pular or (a, b) in pular:
            continue
        if a in r and b in r:
            ax, ay, aw, ah = r[a]
            bx, by, bw, bh = r[b]
            ya, yb = ay + ah - 3, by + bh - 3
            if abs(ya - yb) < 0.5 and bx - (ax + aw) < 15:
                if bx - (ax + aw) < 1:  # caixas encostadas: seta curta sobre a parede
                    p.seta([(ax + aw - 4, ya), (bx + 4, yb)], dupla=True, larg=0.5)
                else:
                    p.seta([(ax + aw, ya), (bx, yb)], dupla=True)
            else:  # quebra de linha: contorna por fora
                meio = (ay + ah + by) / 2 if by > ay else ay + ah + 4
                p.seta([(ax + aw, ya), (ax + aw + 4, ya), (ax + aw + 4, meio),
                        (bx - 4, meio), (bx - 4, yb), (bx, yb)], dupla=True)
        elif a in r:
            ax, ay, aw, ah = r[a]
            ya = ay + ah - 3
            p.seta([(ax + aw, ya), (ax + aw + 7, ya)])
            p.texto(ax + aw + 8, ya - 1.6, f"{b} {outras.get(b, '')}".strip(), 7)
        elif b in r:
            bx, by, bw, bh = r[b]
            yb = by + bh - 3
            p.seta([(bx - 7, yb), (bx, yb)])
            p.texto(bx - 8, yb - 1.6, f"{a} {outras.get(a, '')}".strip(), 7, ancora="ra")
    for a, xa, _, b, xb, _ in G.POCOS:
        if (a, b) in pular:
            continue
        la, lb = TAM[a][0] * G.MOD_W, TAM[b][0] * G.MOD_W
        if a in r and b in r:
            ax, ay, aw, ah = r[a]
            bx, by, bw, bh = r[b]
            x0, x1 = ax + aw * xa / la, bx + bw * xb / lb
            ym = (ay + ah + by) / 2
            p.seta([(x0, ay + ah - 2), (x0, ym), (x1, ym), (x1, by + 2)], larg=0.5)
            continue
        elif a in r:
            ax, ay, aw, ah = r[a]
            x0 = ax + aw * xa / la
            p.seta([(x0, ay + ah - 2), (x0, ay + ah + 6)], larg=0.5)
            p.texto(x0 + 1.5, ay + ah + 3, f"{b} {outras.get(b, '')}".strip(), 7)
        elif b in r:
            bx, by, bw, bh = r[b]
            x1 = bx + bw * xb / lb
            p.seta([(x1, by - 6), (x1, by + 2)], larg=0.5)
            p.texto(x1 + 1.5, by - 6, f"de {a} {outras.get(a, '')}".strip(), 7)
    for a, xa, _, b, xb in G.ATALHOS:
        if a in r and b in r:
            ax, ay, aw, ah = r[a]
            bx, by, bw, bh = r[b]
            borda = min(ax, bx) - 6
            p.seta([(ax, ay + ah * 0.3), (borda, ay + ah * 0.3), (borda, by + bh * 0.5), (bx, by + bh * 0.5)],
                   tracejado=True, larg=0.4)
            p.texto(borda - 1, (ay + by + bh) / 2, "atalho", 7, ancora="rm")


def proporcional(ordem_linhas, x0, y0, w_mod, gap_linha):
    """Linhas de salas lado a lado, alinhadas pelo piso (borda de baixo)."""
    h_mod = w_mod * G.MOD_H / G.MOD_W
    r, y = {}, y0
    for linha in ordem_linhas:
        alto = max(TAM[s][1] for s in linha) * h_mod
        x = x0
        for s in linha:
            l, a = TAM[s]
            r[s] = (x, y + alto - a * h_mod, l * w_mod, a * h_mod)
            x += l * w_mod
        y += alto + gap_linha
    return r, y


def pagina_geral() -> Pagina:
    p = Pagina(True, "Visão geral: as 24 salas e como se ligam", 1)
    cw, ch, gx, gy = 15, 12.5, 2.4, 6
    x0, y0 = 10, 30
    r = {}
    # Como o mini mapa, mas com as catacumbas em ordem de descida (poços sempre para baixo).
    pos = dict(G.POSICAO_MAPA)
    pos.update({"D01": (9, 1), "D02": (10, 1), "D03": (10, 2), "D05": (11, 2),
                "D04": (10, 3), "D06": (9, 3), "D07": (9, 4), "D08": (9, 5)})
    for sid, (c, l) in pos.items():
        r[sid] = (x0 + c * (cw + gx), y0 + l * (ch + gy), cw, ch)
    for sid, (x, y, w, h) in r.items():
        p.caixa(sid, x, y, w, h, detalhe=False)
    desenha_ligacoes(p, r)
    # nomes das regiões acima da linha da superfície
    for letra in "PVMHO":
        sids = [s for s in G.CADEIA if s[0] == letra]
        xa, xb = r[sids[0]][0], r[sids[-1]][0] + cw
        p.linha([(xa, y0 - 3), (xb, y0 - 3)], CINZA, 0.3)
        p.texto((xa + xb) / 2, y0 - 4.5, REGIAO[letra][0], 7, cor=CINZA, ancora="mb")
    p.legenda(10, 120, "PVMHOD")
    p.linhas_notas(195, 120, 92, 80)
    return p


def pagina_porto_vale() -> Pagina:
    p = Pagina(True, "Porto de Dirráquio e Vale do Genuso (caixas em escala)", 2)
    r, fim = proporcional([["P01", "P02", "P03", "P04"], ["V01", "V02", "V03", "V04"]], 28, 34, 24, 20)
    for s, (x, y, w, h) in r.items():
        p.caixa(s, x, y, w, h, grade=TAM[s])
    desenha_ligacoes(p, r, {"M01": "(p. 3)"})
    p.legenda(10, fim + 2, "PV")
    p.linhas_notas(110, fim - 4, 177, 200 - fim)
    return p


def pagina_montanha_ocrida() -> Pagina:
    p = Pagina(True, "Montanhas da Candávia, Povoado e Ócrida (caixas em escala)", 3)
    r, fim = proporcional([["M01", "M02", "H01", "H02", "H03"], ["O01", "O02", "O03"]], 28, 34, 24, 20)
    for s, (x, y, w, h) in r.items():
        p.caixa(s, x, y, w, h, grade=TAM[s])
    desenha_ligacoes(p, r, {"V04": "(p. 2)", "D01": "(p. 4)"})
    p.legenda(10, fim + 2, "MHO")
    p.linhas_notas(110, fim - 4, 177, 200 - fim)
    return p


def pagina_catacumbas() -> Pagina:
    p = Pagina(False, "Catacumbas almanasianas (caixas em escala)", 4)
    w, x0, y0 = 24, 24, 32
    h = w * G.MOD_H / G.MOD_W
    # (coluna, linha do topo) em módulos; alinhado com as ligações do gerador
    pos = {"M02": (0, 0), "D01": (1, 2.7), "D02": (2, 3.7), "D03": (3, 5.4), "D05": (4, 5.4 - 416 / G.MOD_H),
           "D04": (3, 9.1), "D06": (1, 10.1), "D07": (1, 11.8), "D08": (1, 14.5)}
    r = {s: (x0 + c * w, y0 + l * h, TAM[s][0] * w, TAM[s][1] * h) for s, (c, l) in pos.items()}
    for s, (x, y, ww, hh) in r.items():
        p.caixa(s, x, y, ww, hh, grade=TAM[s])
    desenha_ligacoes(p, r, pular={"M01", "H01", ("D03", "D05")})
    # D03 → D05 sai pela abertura alta da parede (y 256–352 px), não pelo piso.
    x3, y3, w3, h3 = r["D03"]
    ya = y3 + h3 * 340 / (3 * G.MOD_H)
    p.seta([(x3 + w3 - 4, ya), (x3 + w3 + 4, ya)], dupla=True, larg=0.5)
    p.texto(x3 + 2, ya + 1, "abertura alta →", 6, cor=CINZA)
    p.legenda(150, 32, "MD")
    p.linhas_notas(150, 92, 50, 195)
    return p


def pagina_grade() -> Pagina:
    p = Pagina(True, "Folha livre: grade de módulos para salas novas", 5)
    w = 13.0
    h = w * G.MOD_H / G.MOD_W
    x0, y0, cols, lins = 13.5, 28, 20, 21
    for i in range(cols + 1):
        p.linha([(x0 + i * w, y0), (x0 + i * w, y0 + lins * h)], CLARO, 0.25)
    for j in range(lins + 1):
        p.linha([(x0, y0 + j * h), (x0 + cols * w, y0 + j * h)], CLARO, 0.25)
    p.texto(x0, y0 + lins * h + 3, "Cada quadrado = 1 módulo (640×384 px, uma tela e pouco). Uma sala 2×1 ocupa dois quadrados lado a lado.",
            7, cor=CINZA)
    return p


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    paginas = [pagina_geral(), pagina_porto_vale(), pagina_montanha_ocrida(), pagina_catacumbas(), pagina_grade()]
    for i, p in enumerate(paginas, 1):
        caminho = OUT / f"pagina_{i}.png"
        p.salvar(caminho)
        print(caminho.relative_to(ROOT))
    pdf = OUT / "prologo_esquema_salas.pdf"
    imgs = [p.img for p in paginas]
    imgs[0].save(pdf, save_all=True, append_images=imgs[1:], resolution=DPI)
    print(pdf.relative_to(ROOT))


if __name__ == "__main__":
    main()
