#!/usr/bin/env python3
"""Gera o graybox do Prólogo (Via Egnatia): as 24 salas do documento.

Fonte editável das cenas em scenes/environments/prologo/ e do mapa
docs/level_design/prologo_graybox_mapa.svg. Geometria descartável: retângulos
cinza, sem arte. Ver docs/Metroidvania_Medieval_Prologo_Level_Design.md (seção 3).

Ligações:
- LIGACOES_H: (A, B) liga A.E com B.W. Passagem horizontal, chegada em
  EntradaOeste / EntradaLeste.
- POCOS: (A, xA, B, xB, nivelA). Buraco no piso (ou na plataforma em nivelA)
  que leva a B; B tem o buraco de volta em xB. Quem cai chega ao piso de B,
  perto de xB. Descida e subida são só queda por enquanto; escadas não existem.
- ATALHOS: (A, xA, B, xC): passagem de mão única, sem buraco em B.

ARTE: salas que já têm arte. A colisão continua a mesma do graybox; o cinza
some e entram os sprites (P01: peças de tools/sprites/elenco_v3/cais_p01.js e
props do cais V3; P02: cais_p02.js; P03: praca_p03.js; P04: portao_p04.js). Ver
arte_p01(), arte_p02(), arte_p03() e arte_p04().

Coordenadas locais: origem no canto superior esquerdo, Y para baixo.
    python3 tools/levels/gen_prologo_graybox.py
"""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "scenes/environments/prologo"
MAP_OUT = ROOT / "docs/level_design/prologo_graybox_mapa.svg"
MAPA_JSON = ROOT / "data/level/prologo_mapa.json"
GRAY = "Color(0.5, 0.5, 0.52, 1)"
GRAY_ONE_WAY = "Color(0.65, 0.65, 0.68, 1)"

MOD_W, MOD_H = 640, 384
PISO = 64              # espessura do chão principal, a partir de f
POCO_LARGURA = 64
CHEGADA_DX = 96        # quanto a chegada fica longe do buraco
# Medidas do M0 (docs/PROGRESS.md). Atualizar se a física mudar.
A_MEDIDO = 51.3
J_MEDIDO = 89.4
MAX_DESNIVEL = 0.7 * A_MEDIDO
MAX_VAO = 0.7 * J_MEDIDO


def sol(x, y, w, h, atravessavel=False, rampa=None, estrutura=False):
    """Sólido ou plataforma atravessável por baixo (x, y, largura, altura).

    `rampa` = "sobe" ou "desce": triângulo dentro do retângulo, com a ponta alta
    à direita ("sobe") ou à esquerda ("desce"). Rampa suave: altura pequena.
    `estrutura`: peça só de suporte (pilar sob a ponte); não entra na validação de alcance.
    """
    return (x, y, w, h, atravessavel, rampa, estrutura)


def zigzag(x_min, x_max, y0, n, largura=96, passo=32):
    """Plataformas atravessáveis descendo em ziguezague (poço vertical, D03)."""
    out, x, d = [], x_min, 1
    for i in range(n):
        out.append(sol(x, y0 + i * passo, largura, 32, True))
        nx = x + d * largura
        if nx > x_max or nx < x_min:
            d = -d
            nx = x + d * largura
        x = nx
    return out


def degraus_sobe(x0, f, n, largura=96, passo=32):
    return [sol(x0 + i * largura, f - (i + 1) * passo, largura, 32, True) for i in range(n)]


def degraus_desce(x0, f, n, largura=96, passo=32):
    return [sol(x0 + i * largura, f - (n - i) * passo, largura, 32, True) for i in range(n)]


# id, nome, módulos (L, A), peças extras (w, h, f) -> lista de sólidos
SALAS = [
    # --- Porto de Dirráquio ---
    ("P01", "Cais", 2, 1, lambda w, h, f: [sol(384, f - 24, 256, 24)]),
    ("P02", "Armazens", 2, 2,
     lambda w, h, f: degraus_sobe(64, f, 3) + [sol(352, f - 128, 416, 32, True)]
     + degraus_sobe(768, f - 128, 3) + [sol(1056, f - 224, 160, 32, True)]),  # recesso acima do corredor
    ("P03", "Praca", 2, 1, lambda w, h, f: [sol(448, f - 32, 128, 32)]),
    ("P04", "Portao", 1, 2, lambda w, h, f: degraus_sobe(96, f, 3) + [sol(384, f - 128, 192, 32, True)]),
    # --- Vale do Genuso ---
    ("V01", "Estrada", 3, 1,
     lambda w, h, f: [sol(400, f - 24, 160, 24, False, "sobe"), sol(560, f - 24, 160, 24),
                      sol(720, f - 24, 160, 24, False, "desce"), sol(1280, f - 24, 192, 24)]),
    ("V02", "Ruinas_baixas", 2, 2,
     lambda w, h, f: [sol(320, f - 32, 96, 32), sol(416, f - 128, 512, 32, True)] + degraus_desce(928, f, 3)
     + degraus_sobe(448, f - 128, 3, largura=48) + [sol(592, f - 224, 192, 32, True)]),  # recesso no alto
    # V03: a ponte B (laje plana a f-128, margens largas nas pontas) é a rota principal,
    # subida por escadas nas duas entradas. A camada L é o piso sob a laje: dois bolsões
    # opcionais de pedras secas, um por margem, separados por um pilar central.
    ("V03", "Ponte", 3, 2,
     lambda w, h, f: degraus_sobe(128, f, 4) + [sol(512, f - 128, 896, 32)]
     + degraus_desce(1408, f, 4)
     + [sol(832, f - 96, 256, 96, False, None, True),
        sol(640, f - 32, 96, 32), sol(1184, f - 32, 96, 32)]),
    ("V04", "Ruinas_elevadas", 2, 2,
     lambda w, h, f: degraus_sobe(64, f, 3)
     + [sol(352, f - 128, 320, 32, True), sol(672, f - 160, 96, 32, True), sol(768, f - 192, 224, 32, True)]),
    # --- Montanhas da Candávia ---
    ("M01", "Subida", 2, 2,
     lambda w, h, f: degraus_sobe(128, f, 3) + degraus_sobe(512, f, 5, largura=32)
     + [sol(672, f - 160, 256, 32, True)]),
    # M02: buraco na plataforma elevada (nível f-128) leva à D01. Não fica no piso,
    # porque a rota pelo piso precisa passar por ali.
    ("M02", "Desfiladeiro", 2, 2,
     lambda w, h, f: degraus_sobe(768, f, 4, largura=48) + [sol(960, f - 128, 96, 32, True)]),
    # --- Povoado ---
    ("H01", "Entrada_rural", 2, 1, lambda w, h, f: [sol(384, f - 24, 256, 24)]),
    ("H02", "Praca_povoado", 2, 2,
     lambda w, h, f: degraus_sobe(64, f, 3) + degraus_sobe(352, f, 4, largura=32)
     + [sol(480, f - 128, 480, 32, True)]),
    ("H03", "Casas_saida", 2, 2,
     lambda w, h, f: degraus_sobe(0, f, 4, largura=32) + [sol(128, f - 128, 256, 32, True)]
     + degraus_sobe(640, f, 4, largura=32) + [sol(768, f - 128, 384, 32, True)]),
    # --- Ócrida ---
    ("O01", "Portao_urbano", 2, 2, lambda w, h, f: degraus_sobe(64, f, 4)),
    ("O02", "Patio", 2, 1, lambda w, h, f: [sol(448, f - 32, 128, 32)]),
    ("O03", "Santa_sofia", 2, 2,   # nave com duas galerias superiores, uma de cada lado
     lambda w, h, f: degraus_sobe(32, f, 5, largura=32) + [sol(192, f - 160, 224, 32, True),
                                                         sol(864, f - 160, 224, 32, True)]
     + degraus_desce(1088, f, 5, largura=32)),
    # --- Catacumbas almanasianas ---
    # D01: entrada pelo topo (borda alta com o gatilho de subida para a M02), corredor E.
    ("D01", "Vestibulo", 1, 2,
     lambda w, h, f: degraus_sobe(96, f, 6, largura=32) + [sol(288, f - 192, 192, 32, True)]),
    ("D02", "Cripta", 2, 1,   # dois patamares
     lambda w, h, f: degraus_sobe(128, f, 3, largura=32) + [sol(224, f - 96, 160, 32, True)]
     + degraus_sobe(416, f, 2, largura=32) + [sol(480, f - 64, 160, 32, True)]),
    # D03: poço vertical. Entrada pelo topo, patamares alternados descendo em ziguezague
    # (dá para subir de volta com o kit básico), saída F no piso e lateral E (D05) no patamar do 1º giro.
    ("D03", "Poco", 1, 3,
     lambda w, h, f: zigzag(32, 512, 192, 28) + [sol(528, 352, 112, 32, True)]),
    ("D04", "Ossuario", 2, 2,   # galeria com plataformas intermediárias
     lambda w, h, f: degraus_sobe(640, f, 4) + [sol(1024, f - 128, 192, 32, True)]
     + degraus_sobe(320, f, 4, largura=32) + [sol(448, f - 128, 128, 32, True)]),
    ("D05", "Fosso_lateral", 1, 2, lambda w, h, f: degraus_sobe(128, f, 4, largura=32) + [sol(256, f - 128, 128, 32, True)]),
    ("D06", "Celas", 2, 1, lambda w, h, f: [sol(448, f - 32, 64, 32), sol(704, f - 32, 64, 32)]),
    ("D07", "Camara_ritual", 2, 2, lambda w, h, f: degraus_sobe(384, f, 6, largura=32) + [sol(576, f - 192, 320, 32, True)]),
    # D08: piso central largo; acesso superior ao atalho para D01 no canto direito.
    ("D08", "Arena", 2, 2,
     lambda w, h, f: degraus_sobe(880, f, 6, largura=32) + [sol(1072, f - 192, 192, 32, True)]),
]

CADEIA = ["P01", "P02", "P03", "P04", "V01", "V02", "V03", "V04",
          "M01", "M02", "H01", "H02", "H03", "O01", "O02", "O03"]
LIGACOES_H = list(zip(CADEIA, CADEIA[1:])) + [("D01", "D02"), ("D03", "D05"), ("D06", "D04")]
# (A, xA, nivelA, B, xB, nivelB). nivel None = buraco no piso; número = altura
# relativa ao piso (negativa, em px) de uma plataforma onde o buraco fica.
# nivel: None = buraco no piso; número = buraco numa plataforma a essa altura (px, negativa)
# do piso; ("acima", dy) = gatilho de subida logo acima de uma borda a dy do piso
# (a "escada": o jogador pula e é levado).
POCOS = [
    ("M02", 1056, -128, "D01", 320, ("acima", -192)),  # M02: buraco na plataforma, não no piso da rota
    ("D02", 960, None, "D03", 32, ("acima", -896)),  # topo do poço (y=192 em D03)
    ("D03", 288, None, "D04", 256, None),
    ("D06", 1024, None, "D07", 256, None),
    ("D07", 1024, None, "D08", 256, None),
]
# (A, xA, nivelA, B, xChegada): mão única, liberado pelo lado D08. Gatilho no alto, na borda.
ATALHOS = [("D08", 1120, ("acima", -192), "D01", 480)]
# Aberturas parciais na parede lateral: (sala, lado) -> (y0, y1). Padrão: parede aberta toda.
ABERTURAS = {("D03", "E"): (256, 352)}
# Marcadores de chegada que não ficam no piso: (sala, nome) -> (x, y, facing, y_relativo_ao_piso)
MARCADOR_OVERRIDE = {
    ("D03", "EntradaPoco_D02"): (80, 192, 1, False),
    ("D03", "EntradaLeste"): (576, 352, -1, False),
    ("D01", "EntradaPoco_M02"): (352, -192, 1, True),
}

NOMES = {sid: nome for sid, nome, *_ in SALAS}
# Nome de exibição (com acento) e posição no mini mapa (coluna, linha).
# Superfície em linha (linha 0); catacumbas abaixo da M02, como no esquema do documento.
EXIBIR = {
    "P01": "Cais", "P02": "Armazéns", "P03": "Praça", "P04": "Portão",
    "V01": "Estrada florestal", "V02": "Ruínas da estrada", "V03": "Ponte do Genuso",
    "V04": "Ruínas da encosta", "M01": "Subida", "M02": "Desfiladeiro",
    "H01": "Entrada rural", "H02": "Praça do povoado", "H03": "Casas e saída",
    "O01": "Portão urbano", "O02": "Pátio", "O03": "Santa Sofia",
    "D01": "Vestíbulo", "D02": "Cripta", "D03": "Poço", "D04": "Ossuário",
    "D05": "Fosso lateral", "D06": "Celas", "D07": "Câmara ritual", "D08": "Arena",
}
POSICAO_MAPA = {sid: (i, 0) for i, sid in enumerate(CADEIA)}
POSICAO_MAPA.update({
    "D01": (9, 1), "D02": (10, 1), "D08": (9, 2), "D03": (10, 2), "D05": (11, 2),
    "D07": (9, 3), "D04": (10, 3), "D06": (9, 4),
})



def caminho(sid: str) -> str:
    return f"res://scenes/environments/prologo/{sid}_{NOMES[sid].lower()}.tscn"


def chegada(x_poco: float, w: float, lado: int) -> float:
    """Ponto de chegada longe do buraco, no lado `lado` (+1 direita, -1 esquerda).

    Se o lado preferido não couber na sala, usa o outro. Preferir o lado da
    saída horizontal faz a rota não cruzar o próprio buraco.
    """
    x = x_poco + lado * CHEGADA_DX
    if 32 <= x <= w - 32:
        return x
    return x_poco - lado * CHEGADA_DX


def monta_todas() -> list[dict]:
    dim = {sid: (ml * MOD_W, ma * MOD_H) for sid, _, ml, ma, _ in SALAS}
    fl = {sid: h - PISO for sid, (w, h) in dim.items()}
    buracos_piso = {sid: [] for sid in dim}
    for a, xa, na, b, xb, nb in POCOS:
        if na is None:
            buracos_piso[a].append(xa)
        if nb is None:
            buracos_piso[b].append(xb)
    for a, xa, na, b, xc in ATALHOS:
        if na is None:
            buracos_piso[a].append(xa)
    e_aberto = {a for a, _ in LIGACOES_H}
    w_aberto = {b for _, b in LIGACOES_H}

    salas = []
    for sid, nome, _, _, extras in SALAS:
        w, h = dim[sid]
        f = fl[sid]
        solidos = [sol(0, -32, w, 32)]
        x = 0
        for g in sorted(buracos_piso[sid]):
            if g > x:
                solidos.append(sol(x, f, g - x, PISO))
            x = g + POCO_LARGURA
        if x < w:
            solidos.append(sol(x, f, w - x, PISO))
        solidos += extras(w, h, f)
        for lado, aberto, x_parede in (("W", sid in w_aberto, -32), ("E", sid in e_aberto, w)):
            ab = ABERTURAS.get((sid, lado))
            if not aberto:
                solidos.append(sol(x_parede, 0, 32, h))
            elif ab:
                solidos.append(sol(x_parede, 0, 32, ab[0]))
                solidos.append(sol(x_parede, ab[1], 32, h - ab[1]))
        # Ponto de nascimento: primeiro x sem buraco por perto (o buraco leva embora).
        furos = buracos_piso[sid]
        spawn = next((x for x in (96, 200, 300, w // 2, w - 160)
                      if not any(g - 40 <= x <= g + POCO_LARGURA + 8 for g in furos)), 96)
        salas.append({
            "id": sid, "nome": nome, "w": w, "h": h, "piso": f,
            "spawn_x": spawn,
            "solidos": solidos,
            "passagens": [],
            "marcadores": [("EntradaOeste", 64, f, 1), ("EntradaLeste", w - 64, f, -1)],
        })
    por_id = {s["id"]: s for s in salas}

    for a, b in LIGACOES_H:
        ra, rb = por_id[a], por_id[b]
        ya, ha = ABERTURAS.get((a, "E"), (0, ra["h"]))
        yb, hb = ABERTURAS.get((b, "W"), (0, rb["h"]))
        ra["passagens"].append(dict(nome="PassagemLeste", x=ra["w"] - 16, y=ya, w=16, h=ha - ya if (a, "E") in ABERTURAS else ha,
                                    alvo=b, entrada="EntradaOeste"))
        rb["passagens"].append(dict(nome="PassagemOeste", x=0, y=yb, w=16, h=hb - yb if (b, "W") in ABERTURAS else hb,
                                    alvo=a, entrada="EntradaLeste"))

    for a, xa, na, b, xb, nb in POCOS:
        ra, rb = por_id[a], por_id[b]
        for (r, x, nivel, alvo) in ((ra, xa, na, b), (rb, xb, nb, a)):
            y, alt = geom_passagem(r, nivel)
            r["passagens"].append(dict(nome=f"PassagemPoco_{alvo}", x=x, y=y,
                                       w=POCO_LARGURA, h=alt, alvo=alvo, entrada=f"EntradaPoco_{r['id']}"))
        lado_b = -1 if b in w_aberto else 1
        lado_a = -1 if a in w_aberto else 1
        chega_b = chegada(xb, rb["w"], lado_b)
        chega_a = chegada(xa, ra["w"], lado_a)
        rb["marcadores"].append((f"EntradaPoco_{a}", chega_b, rb["piso"], 1 if chega_b > xb else -1))
        ra["marcadores"].append((f"EntradaPoco_{b}", chega_a, ra["piso"], 1 if chega_a > xa else -1))

    for a, xa, na, b, xc in ATALHOS:
        ra, rb = por_id[a], por_id[b]
        y, alt = geom_passagem(ra, na)
        ra["passagens"].append(dict(nome=f"PassagemPoco_{b}", x=xa, y=y,
                                    w=POCO_LARGURA, h=alt, alvo=b, entrada=f"EntradaPoco_{a}"))
        rb["marcadores"].append((f"EntradaPoco_{a}", xc, rb["piso"], 1 if xc > 320 else -1))

    # Chegadas que não ficam no piso (poço vertical, borda alta).
    for (sid, nome), (x, y, facing, relativo) in MARCADOR_OVERRIDE.items():
        r = por_id[sid]
        y = r["piso"] + y if relativo else y
        r["marcadores"] = [m for m in r["marcadores"] if m[0] != nome] + [(nome, x, y, facing)]

    return salas


def geom_passagem(r, nivel):
    """(y, altura) da área de passagem de um buraco ou de uma subida."""
    if nivel is None:                      # buraco no piso
        return r["piso"] + POCO_PASSAGEM_Y, PISO - POCO_PASSAGEM_Y
    if isinstance(nivel, tuple):           # gatilho logo acima de uma borda
        return r["piso"] + nivel[1] - 96, 32
    # Buraco numa plataforma: a área ocupa só a espessura dela (32 px), para
    # quem anda por baixo, no piso, não ser levado.
    return r["piso"] + nivel, 32


POCO_PASSAGEM_Y = 16


# --- Validação de alcance -----------------------------------------------------

def superficies(room):
    out = []
    for s in room["solidos"]:
        x, y, w, h = s[:4]
        if y + h <= 0 or x + w <= 0 or x >= room["w"] or s[6]:
            continue
        out.append((y, x, x + w))
    return out


def valida(room) -> list[str]:
    surf = superficies(room)
    f = room["piso"]
    alcancadas = {i for i, s in enumerate(surf) if s[0] == f}
    pilha = list(alcancadas)
    while pilha:
        a = surf[pilha.pop()]
        for j, t in enumerate(surf):
            if j in alcancadas:
                continue
            vao = max(0.0, t[1] - a[2], a[1] - t[2])
            subida = a[0] - t[0]
            if vao <= MAX_VAO and subida <= MAX_DESNIVEL:
                alcancadas.add(j)
                pilha.append(j)
    return [f"{room['id']}: topo y={s[0]} x={s[1]}..{s[2]} inalcançável"
            for i, s in enumerate(surf) if i not in alcancadas]


# --- Arte ----------------------------------------------------------------------

def png_size(res_path: str) -> tuple[int, int]:
    """Largura e altura de um PNG do projeto (lidas do cabeçalho IHDR)."""
    with open(ROOT / res_path.removeprefix("res://"), "rb") as fh:
        head = fh.read(24)
    return struct.unpack(">II", head[16:24])


class Arte:
    """Acumula ext_resources e nós de sprite para uma sala."""

    def __init__(self):
        self.exts: list[tuple[str, str, str]] = []
        self.lines: list[str] = []
        self._ids: dict[str, str] = {}

    def tex(self, path: str) -> str:
        if path not in self._ids:
            key = f"t{len(self._ids)}"
            self._ids[path] = key
            self.exts.append((key, "Texture2D", path))
        return self._ids[path]

    def node(self, nome, tipo, parent, *props):
        self.lines += ["", f'[node name="{nome}" type="{tipo}" parent="{parent}"]', *props]

    def sprite(self, nome, path, x, y, parent="Arte", region=None, extra=()):
        """Sprite2D com o canto superior esquerdo em (x, y). `region` (w, h) repete a textura."""
        props = [f'texture = ExtResource("{self.tex(path)}")', "centered = false",
                 f"position = Vector2({fmt(x)}, {fmt(y)})"]
        if region:
            props = ["texture_repeat = 2"] + props + ["region_enabled = true",
                                                      f"region_rect = Rect2(0, 0, {fmt(region[0])}, {fmt(region[1])})"]
        self.node(nome, "Sprite2D", parent, *props, *extra)

    def no_chao(self, nome, path, x, chao, parent="Arte"):
        """Prop apoiado no chão: base do PNG em y = chao."""
        self.sprite(nome, path, x, chao - png_size(path)[1], parent)


CJ = "res://assets/environment/cais_jogavel/"
P1 = "res://assets/environment/cais_p01/"
V3 = "res://assets/environment/props/cais_v3/"


def arte_p01(room: dict) -> Arte:
    """Cais de Dirráquio. Mesma montagem de tools/sprites/elenco_v3/previa_p01.py,
    no chão do graybox (f = 320): tablado de tábuas a oeste com o navio atrás e a
    água na frente, cantaria daí até o fim, o degrau do graybox (384..640, 24 px) e o
    muro com o arco da saída leste."""
    a = Arte()
    w, f = room["w"], room["piso"]
    QX, AX = 160, 1184                      # fim do tablado / início do muro do arco
    # Fundo: céu e mar do cais V3 (parallax como no cais jogável) e muralhas de Dirráquio.
    a.node("Fundo", "Parallax2D", ".", "scroll_scale = Vector2(0.4, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    # O ceu_mar foi feito para o chão em y = 288; aqui o chão está em f: o fundo desce
    # f - 288 px (senão a faixa escura do abismo, no pé da imagem, aparece acima do cais)
    # e a faixa de cima ganha a cor do topo do céu (#343254, primeira faixa do ceu_mar).
    dy = f - 288
    a.node("CeuTopo", "ColorRect", "Fundo", "offset_right = 640.0", f"offset_bottom = {fmt(dy)}.0",
           "color = Color(0.203922, 0.196078, 0.329412, 1)")
    a.sprite("CeuMar", CJ + "ceu_mar.png", 0, dy, "Fundo")
    a.node("Muralhas", "Parallax2D", ".", "scroll_scale = Vector2(0.45, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Trecho", P1 + "muralhas.png", 0, dy + 205 - 63, "Muralhas")
    a.node("Arte", "Node2D", ".")
    # Navio atracado atrás do tablado; prancha descendo até as tábuas.
    a.sprite("Navio", P1 + "navio_mercante.png", -48, f + 30 - 110 - 6)
    for i, x in enumerate((10, 74, 138)):
        a.sprite(f"Estaca{i}", P1 + "estaca.png", x, f + 6)
    for i, x in enumerate((22, 86)):
        a.sprite(f"Escora{i}", P1 + "escora.png", x, f + 8)
    a.sprite("Tablado", P1 + "tabuas.png", 0, f, region=(QX, 10))
    a.sprite("Prancha", P1 + "prancha.png", 40, f - 24)
    # Água da frente (4 quadros, 6 FPS) cobrindo o fundo do navio e as estacas.
    a.node("Agua", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 6.0")
    for i, x in enumerate(range(0, QX, 64)):
        a.sprite(f"Faixa{i}", P1 + "agua_frente.png", x, f + 28, "Arte/Agua", extra=("hframes = 4",))
    # Cantaria do cais e a ponta oeste.
    a.sprite("CaisTopo", CJ + "cantaria_topo.png", QX, f, region=(w - QX, 14))
    a.sprite("CaisCorpo", CJ + "cantaria.png", QX, f + 14, region=(w - QX, room["h"] - f - 14))
    a.sprite("CaisPonta", P1 + "cais_borda.png", QX - 16, f)
    # Degrau do graybox: sol(384, f - 24, 256, 24).
    a.sprite("DegrauEsq", P1 + "degrau_esq.png", 384, f - 24)
    a.sprite("DegrauMeio", P1 + "degrau_meio.png", 400, f - 24, region=(224, 24))
    a.sprite("DegrauDir", P1 + "degrau_dir.png", 624, f - 24)
    # Muro com o arco da saída leste (atrás do jogador; a passagem fica em x = w - 16).
    a.sprite("Muro", CJ + "cantaria.png", AX, 0, region=(w - AX, f - 128))
    a.sprite("Arco", P1 + "arco_leste.png", AX, f - 128)
    a.sprite("MuroQuina", P1 + "muro_quina.png", AX - 12, 0, region=(12, f))
    # Props do cais V3 e a amarra do navio ao cabeço.
    chao = lambda x: f - 24 if 384 <= x < 640 else f
    props = [("cabeco_ferro", 176), ("corda_enrolada", 206), ("barril", 300), ("barril_deitado", 322),
             ("caixas_empilhadas", 420), ("sacos_empilhados", 470), ("anfora", 520), ("guindaste", 700),
             ("caixa_pano", 830), ("barril", 860), ("saco_graos", 1000), ("cabeco_madeira", 1100)]
    for i, (nome, x) in enumerate(props):
        a.no_chao(f"Prop{i}_{nome}", V3 + nome + ".png", x, chao(x))
    a.sprite("Amarra", P1 + "amarra.png", 150, f - 32)
    return a


P2 = "res://assets/environment/cais_p02/"


def arte_p02(room: dict) -> Arte:
    """Armazéns do porto. Interior: forro e tesouras no alto (linha em y = 300), parede de
    cascalho, três janelas altas com feixes de luz que param na primeira superfície, paredes
    de cantaria nas pontas com o portal de arco (só a metade de dentro aparece). Patamares,
    mezanino e recesso do graybox viram tablados de tábua sobre esteios. Peças de
    tools/sprites/elenco_v3/cais_p02.js e props do cais V3; a colisão é a do graybox."""
    a = Arte()
    w, f = room["w"], room["piso"]
    LINHA = 300                              # pé da linha das tesouras
    PONTA = 56                               # largura visível das paredes das pontas
    PORTAL_Y = f - 136
    plats = [s for s in room["solidos"] if s[4]]                 # atravessáveis
    topos = [(s[1], s[0], s[0] + s[2]) for s in plats] + [(f, 0, w)]

    def apoio(x: float, y: float) -> float:
        """Topo da primeira superfície abaixo de y no x dado."""
        return min(t for t, x0, x1 in topos if t > y and x0 <= x < x1)

    a.node("Arte", "Node2D", ".")
    # Telhado: forro escuro e tesouras centradas na sala (pendurais em 64 + 192k).
    a.sprite("Forro", P2 + "forro.png", 0, 0, region=(w, LINHA))
    a.sprite("Tesouras", P2 + "tesoura.png", -32, LINHA - 112, region=(w + 64, 112))
    a.sprite("Parede", P2 + "parede.png", 0, LINHA, region=(w, f - LINHA))
    a.sprite("ParedeBase", P2 + "parede_base.png", 0, f - 24, region=(w, 24))
    # Janelas altas entre as tesouras e os feixes de luz (descem 0.42 px por linha).
    for i, cx in enumerate((160, 544, 928)):
        a.sprite(f"Janela{i}", P2 + "janela.png", cx - 20, LINHA + 12)
        y0 = LINHA + 52
        y = next(yy for yy in range(y0 + 1, f + 1)
                 if any(t == yy and x0 <= cx + 12 + (yy - y0) * 0.42 < x1 for t, x0, x1 in topos))
        a.sprite(f"Feixe{i}", P2 + "feixe.png", cx - 12, y0, region=(168, y - y0 + 4),
                 extra=("modulate = Color(1, 1, 1, 0.3)",))
    # Paredes das pontas: cantaria com as fiadas casando com o portal (topo em PORTAL_Y).
    topo_fiada = PORTAL_Y - 14 * ((PORTAL_Y // 14) + 1)
    for nome, x in (("Oeste", 0), ("Leste", w - PONTA)):
        a.sprite(f"Ponta{nome}", CJ + "cantaria.png", x, topo_fiada, region=(PONTA, PORTAL_Y - topo_fiada))
        a.sprite(f"Portal{nome}", P2 + "portal.png", x - PONTA if nome == "Oeste" else x, PORTAL_Y)
    a.sprite("QuinaLeste", P1 + "muro_quina.png", w - PONTA - 12, 0, region=(12, PORTAL_Y))
    # Guarda-corpos de ripas (atrás dos props) no fundo do mezanino e do recesso.
    a.sprite("GuardaMezanino", P2 + "guarda_corpo.png", 448, 576 - 20, region=(256, 20))
    a.sprite("GuardaRecesso", P2 + "guarda_corpo.png", 1072, 480 - 20, region=(128, 20))
    # Estantes e props do cais V3 no chão, sob os patamares e o mezanino.
    for i, x in enumerate((470, 556, 1000)):
        a.no_chao(f"Estante{i}", P2 + ("prateleira_a.png", "prateleira_b.png")[i % 2], x, f)
    a.no_chao("EstanteMezanino", P2 + "prateleira_b.png", 600, 576)
    props = [("sacos_empilhados", 186), ("barril", 268), ("barril_deitado", 290),
             ("caixas_empilhadas", 366), ("caixa_alta", 400), ("caixa_pequena", 426),
             ("anfora_tampada", 640), ("anfora", 660), ("carroca_mao", 780), ("sacos_empilhados", 880),
             ("escada_mao", 1070), ("saco_graos", 1104), ("caixa_pano", 1132), ("corda_enrolada", 1176)]
    for i, (nome, x) in enumerate(props):
        a.no_chao(f"Prop{i}_{nome}", V3 + nome + ".png", x, f)
    no_alto = [("caixa_alta", 392, 576), ("sacos_empilhados", 420, 576), ("anfora_oliveira", 712, 576),
               ("barril", 736, 576), ("cesto_vazio", 1168, 480)]
    for i, (nome, x, chao) in enumerate(no_alto):
        a.no_chao(f"PropAlto{i}_{nome}", V3 + nome + ".png", x, chao)
    a.sprite("Lanterna0", V3 + "lanterna_parede.png", 806, 600)
    a.sprite("Lanterna1", V3 + "lanterna_parede.png", 300, 520)
    a.sprite("Talha", P2 + "talha.png", 832 - 16, LINHA - 2)
    # Esteios: na ponta oeste de cada tablado, na ponta leste quando nada continua dali,
    # e a cada ~128 px nos tablados longos; escoras nos esteios do meio.
    n = 0
    for x, y, pw, _ph, *_ in plats:
        xs = [x + 2] + [x + k for k in range(128, int(pw) - 64, 128)]
        if not any(abs(o[0] - (x + pw)) < 1 for o in plats):   # o tablado seguinte já tem esteio ali
            xs.append(x + pw - 12)
        for k, px in enumerate(xs):
            pe = apoio(px + 5, y)
            a.sprite(f"Esteio{n}", P2 + "esteio.png", px, y + 12, region=(10, pe - y - 12))
            if pe == f:
                a.sprite(f"Sapata{n}", P2 + "sapata.png", px - 2, f - 6)
            if 0 < k < len(xs) - 1:
                a.sprite(f"EscoraD{n}", P1 + "escora.png", px + 10, y + 12)
                a.sprite(f"EscoraE{n}", P2 + "escora_e.png", px - 32, y + 12)
            n += 1
    for i, (x, y, pw, _ph, *_) in enumerate(plats):
        a.sprite(f"Tablado{i}", P2 + "plataforma.png", x, y, region=(pw, 12))
    a.sprite("Piso", P2 + "piso.png", 0, f, region=(w, room["h"] - f))
    return a


P3 = "res://assets/environment/praca_p03/"


def arte_p03(room: dict) -> Arte:
    """Praça de Dirráquio. Peças de tools/sprites/elenco_v3/praca_p03.js, céu do cais V3.

    Oeste: muro do armazém com o portal (saída para a P02) e o oratório com o banco
    (descanso, 20%). Meio: o patamar do graybox (448..576) virou tribuna de pedra.
    Leste: a arcada (640..1134) com nichos, estandartes e as bagagens das delegações
    (55–75%), e a carroça de mão junto à saída para a P04. Atrás de
    tudo, o casario da cidade em parallax com uma abertura para o porto.
    Os nichos do documento são visuais (no fundo da arcada): a rota não muda."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    AX0, NV = 640, 5                        # arcada: início e número de vãos de 96
    AX1 = AX0 + NV * 96
    # Fundo: o mesmo céu e mar da P01 (o porto ao longe) e o casario em parallax (L4).
    a.node("Fundo", "Parallax2D", ".", "scroll_scale = Vector2(0.4, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    dy = f - 288
    a.node("CeuTopo", "ColorRect", "Fundo", "offset_right = 640.0", f"offset_bottom = {fmt(dy)}.0",
           "color = Color(0.203922, 0.196078, 0.329412, 1)")
    a.sprite("CeuMar", CJ + "ceu_mar.png", 0, dy, "Fundo")
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Fachadas", P3 + "fachadas.png", 0, f - 144, "Casario")
    a.node("Arte", "Node2D", ".")
    # Chão: lajeado por cima, cantaria do cais no corpo.
    a.sprite("Lajes", P3 + "lajes_topo.png", 0, f, region=(w, 14))
    a.sprite("ChaoCorpo", CJ + "cantaria.png", 0, f + 14, region=(w, h - f - 14))
    # Muro do armazém com o portal da saída oeste; o muro sobe até o teto.
    a.sprite("MuroOeste", P3 + "muro_oeste.png", 0, f - 144 - 224, region=(120, 224))
    a.sprite("Portal", P3 + "portal_oeste.png", 0, f - 144)
    a.no_chao("LanternaPortal", V3 + "lanterna_parede.png", 116, f - 84)
    # Descanso (20%): oratório e banco; sacos do armazém junto ao muro.
    a.no_chao("Oratorio", CJ + "oratorio.png", 232, f)
    a.no_chao("BancoOratorio", P3 + "banco.png", 296, f)
    a.no_chao("Sacos", V3 + "sacos_empilhados.png", 140, f)
    # Patamar do graybox: sol(448, f - 32, 128, 32).
    a.sprite("Patamar", P3 + "patamar.png", 448, f - 32)
    # Arcada: vãos de 96 a partir de AX0 e o pilar que fecha a leste.
    for i in range(NV):
        a.sprite(f"Vao{i}", P3 + "arcada_vao.png", AX0 + i * 96, f - 152)
    a.sprite("ArcadaFim", P3 + "arcada_fim.png", AX1, f - 152)
    # Nichos no fundo do 2º e do 4º vão (no meio do vão: pilar de 14 + 41).
    for i in (1, 3):
        a.sprite(f"Nicho{i}", P3 + "nicho.png", AX0 + i * 96 + 55 - 14, f - 5 - 44)
    a.no_chao("BancoArcada0", P3 + "banco.png", AX0 + 36, f)
    a.no_chao("BancoArcada1", P3 + "banco.png", AX0 + 2 * 96 + 36, f)
    for i in (2, 4):
        a.no_chao(f"Lanterna{i}", V3 + "lanterna_parede.png", AX0 + i * 96 - 6, f - 92)
    # Estandartes (8 quadros, 8 FPS) pendurados da cornija, sobre os pilares de dentro.
    a.node("Estandartes", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 8.0")
    for i in (1, 3, 5):
        a.sprite(f"Estandarte{i}", P3 + "estandarte.png", AX0 + i * 96, f - 152 + 16, "Arte/Estandartes",
                 extra=("hframes = 8", f"metadata/frame_offset = {i}"))
    # Bagagens das delegações (delegações em 55–75%: 704..960).
    a.no_chao("Bau0", P3 + "bau.png", 596, f)
    a.no_chao("Fardos0", P3 + "fardos.png", 1000, f)
    a.no_chao("Bau1", P3 + "bau.png", 1040, f)
    a.no_chao("CaixaPano", V3 + "caixa_pano.png", 1072, f)
    a.no_chao("Carroca", V3 + "carroca_mao.png", 1146, f)
    return a


P4 = "res://assets/environment/portao_p04/"


def arte_p04(room: dict) -> Arte:
    """Portão de Dirráquio. Mesma montagem de tools/sprites/elenco_v3/previa_p04.py,
    no chão do graybox (f = 704). A muralha aparece em corte: os degraus do graybox
    (96..384) viram a escada de cantaria, a plataforma alta (384..576, f - 128) é o
    adarve sobre o túnel do portão, com a torre atrás; a leste, a estrada de terra."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    MX = 576                                 # face de fora da muralha: daí para leste, terra
    # Fundo: céu, cidade e serras numa peça só (a sala tem a largura da tela: sem parallax).
    a.node("Fundo", "Node2D", ".")
    a.sprite("Ceu", P4 + "fundo.png", 0, 0, "Fundo")
    a.node("Arte", "Node2D", ".")
    # Torre atrás do adarve; escada encostada na muralha; corte da muralha com o túnel.
    a.sprite("Torre", P4 + "torre.png", 392, f - 352)
    a.sprite("Escada", P4 + "escada.png", 96, f - 96)
    a.sprite("Muralha", P4 + "muralha_portao.png", 384, f - 160)
    a.sprite("FolhaPortao", P4 + "portao_aberto.png", 508, f - 92)
    a.sprite("Lanterna", V3 + "lanterna_parede.png", 440, f - 90)
    # Chão: calçamento e cantaria dentro da cidade e no túnel; terra fora.
    a.sprite("RuaTopo", P4 + "calcada_topo.png", 0, f, region=(MX, 14))
    a.sprite("RuaCorpo", CJ + "cantaria.png", 0, f + 14, region=(MX, h - f - 14))
    a.sprite("TerraCorpo", P4 + "terra.png", MX, f + 14, region=(w - MX, h - f - 14))
    a.sprite("TerraTopo", P4 + "terra_topo.png", MX, f - 4, region=(w - MX, 18))
    # Comboio do EV03 (carroça) e carga; marco miliário da Via Egnatia fora do portão.
    for i, (path, x) in enumerate(((P4 + "carroca.png", 0), (V3 + "barril.png", 300),
                                   (V3 + "saco_graos.png", 322), (P4 + "marco.png", 598))):
        a.no_chao(f"Prop{i}_{Path(path).stem}", path, x, f)
    return a


ARTE = {"P01": arte_p01, "P02": arte_p02, "P03": arte_p03, "P04": arte_p04}
# Ócrida O01–O03: tools/levels/arte_ocrida.py.
import arte_ocrida  # noqa: E402
ARTE.update(arte_ocrida.instala(globals()))


# --- Personagens ---------------------------------------------------------------
# NPCs do elenco V3 nas posições da tabela da seção 5 do documento (X% da largura,
# no piso B). As falas são rascunhos a partir do roteiro da seção 6 (EV01, EV02);
# nomes e papéis dos acompanhantes ainda dependem de aprovação do dono.
# (cena, nome do nó, X%, olha para a direita, falas)
NPCS = {
    "P01": [
        ("eirene", "Eirene", 0.35, False, (
            "Bem-vindo a Dirráquio, soldado. Os navios de Constantinopla chegam cansados, e os homens também.",
            "Os enviados de Roma desembarcaram ontem. Esperam na praça, depois dos armazéns.",
            "Andam sumindo viajantes na Via Egnatia. Que Deus guarde o teu caminho.")),
        ("rurik", "Rurik", 0.78, False, (
            "Alto. Ah, és da escolta. Passa.",
            "Servi a guarda do imperador em Constantinopla. Aqui me pagam para vigiar caixas de azeite.",
            "A praça fica a leste, depois dos armazéns. A delegação já te espera.")),
    ],
    "P03": [
        ("guillaume", "Guillaume", 0.42, True, (
            "Guillaume, da escolta dos enviados latinos. Meu povo e o teu brigam na Apúlia; aqui, vamos pela mesma estrada.",
            "Faz o reconhecimento das passagens. Se houver perigo, avisa antes de seguirmos.",
            "Fala com os religiosos. Depois, o portão fica a leste.")),
        ("anselmo", "Anselmo", 0.60, False, (
            "Agradecemos a escolta. Há notícias inquietantes sobre a estrada.",
            "Anoto cada passo desta viagem. Que fique escrito que viemos para ouvir.")),
        ("theodoros", "Theodoros", 0.72, False, (
            "O caminho para Ócrida exige cautela. Seguiremos juntos.",
            "Rezemos antes de partir. As montanhas de Candávia não perdoam o descuido.")),
    ],
}


def chao_em(room: dict, x: float) -> float:
    """Topo da superfície sólida mais alta sob x, perto do piso (degraus, blocos)."""
    f = room["piso"]
    tops = [s[1] for s in room["solidos"]
            if not s[4] and not s[5] and s[0] <= x < s[0] + s[2] and f - 100 <= s[1] <= f]
    return min(tops, default=f)


def tscn_str(t: str) -> str:
    return '"' + t.replace("\\", "\\\\").replace('"', '\\"') + '"'


# --- Cena ----------------------------------------------------------------------

def fmt(x: float) -> str:
    return f"{x:g}"


def build_room(room: dict) -> str:
    lines: list[str] = []
    subs: list[str] = []
    solidos = room["solidos"]

    for i, s in enumerate(solidos):
        _, _, w, h = s[:4]
        if s[5]:
            continue
        subs.append(
            f'[sub_resource type="RectangleShape2D" id="Shape_{i}"]\n'
            f"size = Vector2({fmt(w)}, {fmt(h)})"
        )

    arte = ARTE[room["id"]](room) if room["id"] in ARTE else None
    exts = [
        ("nik", "PackedScene", "res://scenes/player/niketas_jogador.tscn"),
        ("cam", "Script", "res://scripts/camera/follow_camera.gd"),
        ("hud", "Script", "res://scripts/ui/game_hud.gd"),
        ("pass", "Script", "res://scripts/level/passage.gd"),
        ("sala", "Script", "res://scripts/ui/prologo_sala_hud.gd"),
    ]
    if arte:
        exts += [("ciclo", "Script", "res://scripts/level/frame_cycler.gd")] + arte.exts
    npcs = NPCS.get(room["id"], [])
    if npcs:
        exts.append(("int", "Script", "res://scripts/level/interactable.gd"))
        for cena, *_ in npcs:
            exts.append((f"npc_{cena}", "PackedScene", f"res://scenes/characters/{cena}.tscn"))
    lines.append(f"[gd_scene load_steps={1 + len(exts) + len(subs)} format=3]")
    lines.append("")
    for key, typ, path in exts:
        lines.append(f'[ext_resource type="{typ}" path="{path}" id="{key}"]')
    lines.append("")
    lines.extend(subs)
    lines.append("")
    lines.append(f'[node name="{room["id"]}_{room["nome"]}" type="Node2D"]')
    lines.append(f'metadata/room_id = "{room["id"]}"')
    lines.append(f"metadata/camera_bounds = Rect2(0, 0, {fmt(room['w'])}, {fmt(room['h'])})")
    if arte:
        lines.extend(arte.lines)

    for i, s in enumerate(solidos):
        x, y, w, h = s[:4]
        one_way, rampa = s[4], s[5]
        cx, cy = x + w / 2, y + h / 2
        half_w, half_h = w / 2, h / 2
        lines.append("")
        lines.append(f'[node name="Solido_{i}" type="StaticBody2D" parent="."]')
        lines.append(f"position = Vector2({fmt(cx)}, {fmt(cy)})")
        if rampa == "sobe":
            pts = [(-half_w, half_h), (half_w, half_h), (half_w, -half_h)]
        elif rampa == "desce":
            pts = [(-half_w, -half_h), (half_w, half_h), (-half_w, half_h)]
        else:
            pts = [(-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h)]
        # PackedVector2Array em .tscn usa floats planos: x1, y1, x2, y2, ...
        poly = "PackedVector2Array(" + ", ".join(fmt(v) for p in pts for v in p) + ")"
        lines.append("")
        if rampa:
            lines.append(f'[node name="Forma" type="CollisionPolygon2D" parent="Solido_{i}"]')
            lines.append(f"polygon = {poly}")
        else:
            lines.append(f'[node name="Forma" type="CollisionShape2D" parent="Solido_{i}"]')
            lines.append(f'shape = SubResource("Shape_{i}")')
            if one_way:
                lines.append("one_way_collision = true")
        if arte:
            continue                       # sala com arte: a colisão fica, o cinza sai
        lines.append("")
        lines.append(f'[node name="Visual" type="Polygon2D" parent="Solido_{i}"]')
        lines.append(f"color = {GRAY_ONE_WAY if one_way else GRAY}")
        lines.append(f"polygon = {poly}")

    for nome, x, y, facing in room["marcadores"]:
        lines.append("")
        lines.append(f'[node name="{nome}" type="Marker2D" parent="."]')
        lines.append(f"position = Vector2({fmt(x)}, {fmt(y)})")
        lines.append(f"metadata/facing = {facing}")

    for p in room["passagens"]:
        lines.append("")
        lines.append(f'[node name="{p["nome"]}" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt(p['x'])}, {fmt(p['y'])})")
        lines.append('script = ExtResource("pass")')
        lines.append(f'target_scene = "{caminho(p["alvo"])}"')
        lines.append(f'entry = &"{p["entrada"]}"')
        lines.append(f"size = Vector2i({fmt(p['w'])}, {fmt(p['h'])})")

    if npcs:
        lines.append("")
        lines.append('[node name="Personagens" type="Node2D" parent="."]')
    for cena, nome, frac, direita, falas in npcs:
        x = round(room["w"] * frac)
        lines.append("")
        lines.append(f'[node name="{nome}" parent="Personagens" instance=ExtResource("npc_{cena}")]')
        lines.append(f"position = Vector2({fmt(x)}, {fmt(chao_em(room, x))})")
        lines.append(f"facing_right = {'true' if direita else 'false'}")
        lines.append("")
        # Propriedades do script depois da linha script = (antes, o Godot as descarta).
        lines.append(f'[node name="Conversa" type="Area2D" parent="Personagens/{nome}"]')
        lines.append('script = ExtResource("int")')
        lines.append(f"speaker = {tscn_str(nome)}")
        lines.append("lines = PackedStringArray(" + ", ".join(tscn_str(t) for t in falas) + ")")

    lines.append("")
    lines.append('[node name="SalaHUD" type="CanvasLayer" parent="."]')
    lines.append('script = ExtResource("sala")')
    lines.append(f'room_id = "{room["id"]}"')
    lines.append("")
    lines.append('[node name="Niketas" parent="." instance=ExtResource("nik")]')
    lines.append(f"position = Vector2({fmt(room['spawn_x'])}, {fmt(room['piso'])})")
    lines.append("")
    lines.append('[node name="Camera" type="Camera2D" parent="."]')
    lines.append('script = ExtResource("cam")')
    lines.append('target_path = NodePath("../Niketas")')
    lines.append(f"world_rect = Rect2(0, 0, {fmt(room['w'])}, {fmt(room['h'])})")
    lines.append("")
    lines.append('[node name="HUD" type="CanvasLayer" parent="."]')
    lines.append('script = ExtResource("hud")')
    lines.append('player_path = NodePath("../Niketas")')

    return "\n".join(lines) + "\n"


# --- Mapa em SVG, alinhado pelo piso ------------------------------------------

def build_map(salas: list[dict]) -> str:
    escala, folga = 0.25, 24
    cor = {"P": "#3a6ea5", "V": "#4f8f5b", "M": "#8a6d4b", "H": "#b0803a", "O": "#6a5acd", "D": "#8a4a6b"}
    fundo_y = 70 + max(r["h"] for r in salas) * escala
    pecas = []
    linhas = [("superficie", [r for r in salas if not r["id"].startswith("D")]),
              ("catacumbas", [r for r in salas if r["id"].startswith("D")])]
    base = 0.0
    chao_y = {}
    for nome_linha, rooms in linhas:
        x = 40
        for r in rooms:
            w, h = r["w"] * escala, r["h"] * escala
            y0 = (fundo_y + base) - r["piso"] * escala - PISO * escala
            chao_y[r["id"]] = (x, y0)
            pecas.append(f'<rect x="{x}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#1b1d24" stroke="#6b7080"/>')
            pecas.append(f'<text x="{x+4}" y="{y0-8:.1f}" font-size="12" fill="#e8e8f0" font-family="sans-serif">{r["id"]} {r["nome"]}</text>')
            for s in r["solidos"]:
                sx, sy, sw, sh = s[:4]
                fill = "#9a9ca6" if s[4] else "#55585f"
                if s[5]:
                    X, Y, W, H = x + sx * escala, y0 + sy * escala, sw * escala, sh * escala
                    pts = (f"{X:.1f},{Y+H:.1f} {X+W:.1f},{Y+H:.1f} {X+W:.1f},{Y:.1f}" if s[5] == "sobe"
                           else f"{X:.1f},{Y:.1f} {X+W:.1f},{Y+H:.1f} {X:.1f},{Y+H:.1f}")
                    pecas.append(f'<polygon points="{pts}" fill="{fill}"/>')
                else:
                    pecas.append(f'<rect x="{x+sx*escala:.1f}" y="{y0+sy*escala:.1f}" width="{sw*escala:.1f}" height="{sh*escala:.1f}" fill="{fill}"/>')
            for p in r["passagens"]:
                pecas.append(f'<circle cx="{x+(p["x"]+p["w"]/2)*escala:.1f}" cy="{y0+(p["y"]+p["h"]/2)*escala:.1f}" r="3" fill="#e0a030"/>')
            x += w + folga
        base += (max(r["h"] for r in rooms) * escala) + 90
    largura = max(x for x, _ in chao_y.values()) + 300
    titulo = ("Prólogo: graybox das 24 salas (escala 1:4, pisos alinhados). "
              "Cinza escuro = sólido, claro = atravessável, laranja = passagem (poço ou horizontal).")
    altura = fundo_y + base + 60
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura:.0f}" height="{altura:.0f}" '
            f'viewBox="0 0 {largura:.0f} {altura:.0f}"><rect width="100%" height="100%" fill="#101216"/>'
            f'<text x="40" y="34" font-size="15" fill="#e8e8f0" font-family="sans-serif">{titulo}</text>'
            + "".join(pecas) + "</svg>")


def mapa_json() -> dict:
    """Dados do mini mapa do HUD: salas com posição e ligações entre elas."""
    salas = {sid: {"nome": EXIBIR[sid], "col": POSICAO_MAPA[sid][0], "row": POSICAO_MAPA[sid][1]}
             for sid in NOMES}
    ligacoes = [[a, b] for a, b in LIGACOES_H]
    ligacoes += [[a, b] for a, _, _, b, _, _ in POCOS]
    ligacoes += [[a, b] for a, _, _, b, _ in ATALHOS]
    return {"salas": salas, "ligacoes": ligacoes}


def main() -> None:
    salas = monta_todas()
    problemas = [p for r in salas for p in valida(r)]
    if problemas:
        print("SALAS COM PEÇAS INALCANÇÁVEIS:")
        for p in problemas:
            print("  ", p)
        raise SystemExit(1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.tscn"):
        old.unlink()
    for r in salas:
        path = OUT_DIR / f"{r['id']}_{r['nome'].lower()}.tscn"
        path.write_text(build_room(r), encoding="utf-8")
        print(path.relative_to(ROOT))
    MAPA_JSON.parent.mkdir(parents=True, exist_ok=True)
    MAPA_JSON.write_text(json.dumps(mapa_json(), ensure_ascii=False, indent=1), encoding="utf-8")
    print(MAPA_JSON.relative_to(ROOT))
    MAP_OUT.parent.mkdir(parents=True, exist_ok=True)
    MAP_OUT.write_text(build_map(salas), encoding="utf-8")
    print(MAP_OUT.relative_to(ROOT))
    print("Validação de alcance: tudo alcançável (desnível <= %.1f px, vão <= %.1f px)."
          % (MAX_DESNIVEL, MAX_VAO))


if __name__ == "__main__":
    main()
