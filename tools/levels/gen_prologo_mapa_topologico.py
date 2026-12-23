#!/usr/bin/env python3
"""Mapa topológico do Prólogo (seção 3.2 do level design) em SVG.

Fonte: contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md
(tamanhos em módulos L×A da seção 3.3 e tabela de conexões especiais).
Saída: docs/level_design/prologo_mapa_topologico.svg. Não lê as cenas.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/level_design/prologo_mapa_topologico.svg"

UW, UH, GAP = 36, 44, 22  # largura/altura de um módulo e vão entre salas

# id: (nome, L, A)
SALAS = {
    "P01": ("Cais", 2, 1), "P02": ("Armazéns", 2, 2), "P03": ("Praça", 2, 1), "P04": ("Portão", 1, 2),
    "V01": ("Estrada", 3, 1), "V02": ("Ruínas baixas", 2, 2), "V03": ("Ponte", 3, 2), "V04": ("Ruínas elevadas", 2, 2),
    "M01": ("Subida", 2, 2), "M02": ("Desfiladeiro", 2, 2),
    "H01": ("Entrada rural", 2, 1), "H02": ("Praça", 2, 2), "H03": ("Casas e saída", 2, 2),
    "O01": ("Portão urbano", 2, 2), "O02": ("Pátio", 2, 1), "O03": ("Santa Sofia", 2, 2),
    "D01": ("Vestíbulo", 1, 2), "D02": ("Cripta", 2, 1), "D03": ("Poço", 1, 3), "D04": ("Ossuário", 2, 2),
    "D05": ("Fosso lateral", 1, 2), "D06": ("Celas", 2, 1), "D07": ("Câmara ritual", 2, 2), "D08": ("Arena", 2, 2),
}
COR = {"P": "#3f6f9a", "V": "#4f8a4f", "M": "#8a7a62", "H": "#b0803a", "O": "#8a5aa8", "D": "#9a4040"}
AREAS = {"P": "Porto de Dirráquio", "V": "Vale do Genuso", "M": "Montanhas da Candávia",
         "H": "Povoado", "O": "Ócrida", "D": "Catacumbas almanasianas"}

SUPERFICIE = ["P01", "P02", "P03", "P04", "V01", "V02", "V03", "V04", "M01", "M02",
              "H01", "H02", "H03", "O01", "O02", "O03"]
# (sala, coluna, linha) da masmorra, como no diagrama da seção 3.2
MASMORRA = [("D01", 0, 0), ("D02", 1, 0), ("D08", 0, 1), ("D03", 1, 1), ("D05", 2, 1),
            ("D07", 0, 2), ("D04", 1, 2), ("D06", 0, 3)]

# (a, b, tipo, rótulo)  tipo: n normal, o opcional, a atalho, f fechável
LIGACOES = [
    ("P01", "P02", "n", ""), ("P02", "P03", "n", ""), ("P03", "P04", "n", ""),
    ("P04", "V01", "n", "portão"), ("V01", "V02", "n", ""), ("V02", "V03", "n", ""),
    ("V03", "V04", "f", "portão"), ("V04", "M01", "n", "estrada"), ("M01", "M02", "n", ""),
    ("M02", "H01", "f", "porta"), ("H01", "H02", "n", ""), ("H02", "H03", "n", ""),
    ("H03", "O01", "n", "entrada"), ("O01", "O02", "n", ""), ("O02", "O03", "n", ""),
    ("V03", "D01", "n", "caverna"), ("D01", "D02", "n", ""), ("D02", "D03", "n", ""),
    ("D03", "D04", "n", ""), ("D03", "D05", "o", "opcional"), ("D04", "D06", "n", ""),
    ("D06", "D07", "n", ""), ("D07", "D08", "n", ""), ("D08", "D01", "a", "atalho"),
]


def main() -> None:
    pos = {}  # id -> (x, y, w, h)
    margem, topo = 50, 150
    chao = topo + 2 * UH  # base comum da fileira de superfície
    x = margem
    for s in SUPERFICIE:
        _, l, a = SALAS[s]
        w, h = l * UW, a * UH
        pos[s] = (x, chao - h, w, h)
        x += w + GAP
    largura = x - GAP + margem

    # masmorra: colunas e linhas de largura/altura máximas, abaixo e sob a V03 (entrada)
    cx0 = pos["V03"][0] - 40
    ly0 = chao + 90
    colw = {c: max(SALAS[s][1] * UW for s, cc, _ in MASMORRA if cc == c) for c in range(3)}
    rowh = {r: max(SALAS[s][2] * UH for s, _, rr in MASMORRA if rr == r) for r in range(4)}
    colx = {0: cx0}
    colx[1] = colx[0] + colw[0] + 70
    colx[2] = colx[1] + colw[1] + 70
    rowy = {0: ly0}
    for r in range(1, 4):
        rowy[r] = rowy[r - 1] + rowh[r - 1] + 46
    for s, c, r in MASMORRA:
        _, l, a = SALAS[s]
        w, h = l * UW, a * UH
        pos[s] = (colx[c], rowy[r], w, h)
    altura = rowy[3] + rowh[3] + 70
    largura = max(largura, colx[2] + colw[2] + margem)

    def centro(s):
        px, py, w, h = pos[s]
        return px + w / 2, py + h / 2

    def borda(s, alvo):
        """Ponto da borda de s na direção do centro de alvo (eixo dominante)."""
        px, py, w, h = pos[s]
        cx, cy = centro(s)
        tx, ty = centro(alvo)
        if abs(tx - cx) * h > abs(ty - cy) * w:
            return (px + w, cy) if tx > cx else (px, cy)
        return (cx, py + h) if ty > cy else (cx, py)

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura:.0f}" height="{altura:.0f}" '
         f'viewBox="0 0 {largura:.0f} {altura:.0f}" font-family="sans-serif">',
         '<rect width="100%" height="100%" fill="#101216"/>',
         '<text x="50" y="38" font-size="20" fill="#e8e8f0" font-weight="bold">Prólogo: Via Egnatia, mapa topológico</text>',
         '<text x="50" y="60" font-size="12" fill="#9a9ca6">Fonte: level design, seções 3.2 e 3.3. Tamanho das caixas proporcional '
         'aos módulos L×A; sem escala geográfica. Pisos da superfície alinhados.</text>']

    # legenda das áreas
    lx = 50
    for k, nome in AREAS.items():
        p.append(f'<rect x="{lx}" y="76" width="12" height="12" fill="{COR[k]}"/>'
                 f'<text x="{lx + 18}" y="87" font-size="12" fill="#c8c8d0">{k} · {nome}</text>')
        lx += 36 + len(nome) * 6.6
    p.append(f'<line x1="{lx + 10}" y1="82" x2="{lx + 40}" y2="82" stroke="#e0a030" stroke-width="2" stroke-dasharray="5 4"/>'
             f'<text x="{lx + 46}" y="87" font-size="12" fill="#c8c8d0">atalho / opcional</text>')

    # ligações
    for a, b, tipo, rot in LIGACOES:
        x1, y1 = borda(a, b)
        x2, y2 = borda(b, a)
        cor, dash = "#8a8d99", ""
        if tipo in "ao":
            cor, dash = "#e0a030", ' stroke-dasharray="5 4"'
        elif tipo == "f":
            cor = "#d06050"
        if a == "V03" and b == "D01":
            # sai da base da V03 e entra no topo do D01
            mx = pos["V03"][0] + pos["V03"][2] / 4
            x1, y1 = mx, pos["V03"][1] + pos["V03"][3]
            x2, y2 = pos["D01"][0] + pos["D01"][2] / 2, pos["D01"][1]
            ym = (y1 + y2) / 2
            d = f"M{x1:.0f},{y1:.0f} V{ym:.0f} H{x2:.0f} V{y2:.0f}"
            p.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2"{dash}/>')
            p.append(f'<text x="{(x1 + x2) / 2 + 6:.0f}" y="{ym - 4:.0f}" font-size="11" fill="#c8c8d0">{rot}</text>')
            continue
        if (a, b) == ("D04", "D06"):
            x1, y1 = pos["D04"][0], pos["D04"][1] + pos["D04"][3] / 2
            x2, y2 = pos["D06"][0] + pos["D06"][2], pos["D06"][1] + pos["D06"][3] / 2
            d = f"M{x1:.0f},{y1:.0f} H{x1 - 24:.0f} V{y2:.0f} H{x2:.0f}"
            p.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2"/>')
            continue
        p.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{cor}" stroke-width="2"{dash}/>')
        if rot and a[0] != "D" or rot in ("opcional", "atalho"):
            p.append(f'<text x="{(x1 + x2) / 2 + 4:.0f}" y="{(y1 + y2) / 2 - 6:.0f}" font-size="10" '
                     f'fill="#c8c8d0" text-anchor="{"start" if rot in ("opcional", "atalho") else "middle"}">{rot}</text>')

    # salas
    for s, (px, py, w, h) in pos.items():
        nome, l, a = SALAS[s]
        cor = COR[s[0]]
        p.append(f'<rect x="{px:.0f}" y="{py:.0f}" width="{w}" height="{h}" fill="{cor}" fill-opacity="0.35" '
                 f'stroke="{cor}" stroke-width="2"/>')
        p.append(f'<text x="{px + w / 2:.0f}" y="{py + h / 2 + 4:.0f}" font-size="12" fill="#ffffff" '
                 f'text-anchor="middle" font-weight="bold">{s}</text>')
        # nome fora da caixa: na superfície, alternando acima e abaixo para não colidir
        if s[0] == "D":
            p.append(f'<text x="{px + w / 2:.0f}" y="{py - 6:.0f}" font-size="10" fill="#c8c8d0" '
                     f'text-anchor="middle">{nome} · {l}×{a}</text>')
        else:
            i = SUPERFICIE.index(s)
            ty = py - 6 - (12 if i % 2 else 0)
            p.append(f'<text x="{px + w / 2:.0f}" y="{ty:.0f}" font-size="10" fill="#c8c8d0" '
                     f'text-anchor="middle">{nome} · {l}×{a}</text>')

    p.append(f'<text x="{pos["V03"][0] + pos["V03"][2] / 2 + 24:.0f}" y="{ly0 - 24}" font-size="13" fill="#d06060" font-weight="bold">'
             'Catacumbas: entrada única V03 ↔ D01 (caverna sob a ponte, abre quando o portão fecha); D08 → D01 é o atalho de retorno pela corda</text>')
    p.append("</svg>")
    OUT.write_text("".join(p), encoding="utf-8")
    print(f"gravado {OUT.relative_to(ROOT)} ({largura:.0f}x{altura:.0f})")


if __name__ == "__main__":
    main()
