#!/usr/bin/env python3
"""Gera o graybox do Prólogo (Via Egnatia): as 24 salas do documento.

Fonte editável das cenas em scenes/environments/prologo/ e do mapa
docs/level_design/prologo_graybox_mapa.svg. Geometria descartável: retângulos
cinza, sem arte. Ver contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md (seção 3).

Ligações:
- LIGACOES_H: (A, B) liga A.E com B.W. Passagem horizontal, chegada em
  EntradaOeste / EntradaLeste.
- POCOS: (A, xA, B, xB, nivelA). Buraco no piso (ou na plataforma em nivelA)
  que leva a B; B tem o buraco de volta em xB. Quem cai chega ao piso de B,
  perto de xB. Descida e subida são só queda por enquanto; escadas não existem.
- ATALHOS: (A, xA, B, xC): passagem de mão única, sem buraco em B.

ARTE: salas que já têm arte. A colisão continua a mesma do graybox; o cinza
some e entram os sprites (P01: peças de tools/sprites/elenco_v3/cais_p01.js e
props do cais V3; P02: cais_p02.js; P03: praca_p03.js; P04: portao_p04.js; V01–V04: kit do
Vale em vale_v.js). Ver arte_p01() ... arte_p04() e arte_v01() ... arte_v04().

Coordenadas locais: origem no canto superior esquerdo, Y para baixo.
    python3 tools/levels/gen_prologo_graybox.py
"""
import json
import random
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
# Medidas do M0 (contexto/projeto/PROGRESS.md). Atualizar se a física mudar.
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
    # V03: a ponte B (laje plana a f-128, margens largas nas pontas) é a única travessia,
    # subida por escadas nas duas entradas. Sob a laje corre o rio (640..1280, ver RIOS), que
    # não dá para atravessar a pé; o pilar central fica na água. Na margem oeste (512..640),
    # a caverna das catacumbas.
    ("V03", "Ponte", 3, 2,
     lambda w, h, f: degraus_sobe(128, f, 4) + [sol(512, f - 128, 896, 32)]
     + degraus_desce(1408, f, 4)
     + [sol(832, f - 96, 256, 96, False, None, True)]),
    ("V04", "Ruinas_elevadas", 2, 2,
     lambda w, h, f: degraus_sobe(64, f, 3)
     + [sol(352, f - 128, 320, 32, True), sol(672, f - 160, 96, 32, True), sol(768, f - 192, 224, 32, True)]),
    # --- Montanhas da Candávia ---
    ("M01", "Subida", 2, 2,
     lambda w, h, f: degraus_sobe(128, f, 3) + degraus_sobe(512, f, 5, largura=32)
     + [sol(672, f - 160, 256, 32, True)]),
    # M02: a escadaria de rocha leva ao portal antigo, hoje desmoronado (a entrada das
    # catacumbas passou para a V03, sob a ponte).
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
    # D01: entrada pelo topo (borda alta com o gatilho de subida para a V03), corredor E.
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
    # V03: caverna no leito seco, sob o arco oeste da ponte (lado do comboio, antes do portão).
    # Só abre com o marco `ponte_bloqueada` (ver ACESSOS_CONDICIONAIS).
    ("V03", 544, None, "D01", 320, ("acima", -192)),
    ("D02", 960, None, "D03", 32, ("acima", -896)),  # topo do poço (y=192 em D03)
    ("D03", 288, None, "D04", 256, None),
    ("D06", 1024, None, "D07", 256, None),
    ("D07", 1024, None, "D08", 256, None),
]
# (A, xA, nivelA, B, xChegada): mão única, liberado pelo lado D08. Gatilho no alto, na borda.
# D08 → D01: corda de subida pendurada da boca do teto sobre a plataforma alta (revisão v1.0, R10).
# A passagem fica no alto da corda (("corda", y): área a partir de y), longe do alcance de um pulo.
ATALHOS = [("D08", 1120, ("corda", 232), "D01", 480)]
# Cordas (scripts/level/ladder.gd com corda.png): sala -> (x do centro, y do topo, y do pé).
# Só aparecem depois da vitória do chefe da sala (CHEFES, revealed_on_victory).
CORDAS = {"D08": (1152, 34, 512)}
# Chave de missão (scripts/level/chave_missao.gd): cai no chão da arena com a vitória.
# x 830: chão livre entre o candelabro (744) e os degraus (880), perto de onde o Vardan cai.
CHAVES = {"D08": dict(x=830, arena="Arena_B01", marco="chave_ponte", boss="prologo/D08/B01")}
# Rios: vão no piso com água; quem cai volta à margem. sala -> [(x0, x1, x_volta), ...]
# (cada trecho tem a sua margem de volta; o pilar da V03 divide o rio em dois).
RIOS = {"V03": [(640, 960, 448), (960, 1280, 1472)]}
# Portão da ponte (scripts/level/portao_ponte.gd): pé no tabuleiro, fecha a passagem leste.
# Evento de bloqueio (scripts/level/evento_ponte.gd): o porta-voz do comboio explica.
PORTOES = {"V03": {"x": 1446, "nivel": -128, "passagem": "PassagemLeste", "largura": 64}}
EVENTOS_PONTE = {"V03": {"falante": "Personagens/Guillaume"}}
# Comboio (revisão v1.0, seção 5). Porta-voz em P04: (sala, NPC) -> (destino da partida, marcador).
PORTA_VOZ = {("P04", "Guillaume"): ("V03", "ChegadaComboio")}
# Salas do reconhecimento: os inimigos delas são os encontros obrigatórios (encontros_estrada.gd,
# lista OBRIGATORIOS, conferida em main()).
ENCONTROS = ["V01", "V02"]
# Saídas fechadas até um marco (bloqueio_marco.gd): sala -> dict.
BLOQUEIOS = {
    "P04": dict(passagem="PassagemLeste", marco="comboio_instruido",
                aviso="O comboio espera instruções. Fala com Guillaume antes de sair."),
    "V02": dict(passagem="PassagemLeste", marco="comboio_partiu",
                aviso="A ponte fica adiante. Primeiro, limpar a estrada para o comboio.",
                marco_alt="estrada_limpa", aviso_alt="O caminho está livre. Preciso voltar ao comboio."),
}
# Nós que somem quando o comboio parte de P04 (visivel_por_marco.gd).
SOMEM_COM_COMBOIO = {"P04": ["Personagens", "Arte/Prop0_carroca"]}
# Passagens que dependem de um marco do Prólogo (scripts/core/prologo_marcos.gd):
# (sala, passagem) -> (marco, nós de arte visíveis só com o acesso aberto).
ACESSOS_CONDICIONAIS = {
    ("V03", "PassagemPoco_D01"): ("ponte_bloqueada", ["Arte/Caverna"]),
}
# Aberturas parciais na parede lateral: (sala, lado) -> (y0, y1). Padrão: parede aberta toda.
ABERTURAS = {("D03", "E"): (256, 352)}
# Marcadores de chegada que não ficam no piso: (sala, nome) -> (x, y, facing, y_relativo_ao_piso)
MARCADOR_OVERRIDE = {
    ("D03", "EntradaPoco_D02"): (80, 192, 1, False),
    ("D03", "EntradaLeste"): (576, 352, -1, False),
    ("D01", "EntradaPoco_V03"): (352, -192, 1, True),
    ("V03", "ChegadaComboio"): (560, -128, 1, True),   # no tabuleiro, junto do comboio
}

NOMES = {sid: nome for sid, nome, *_ in SALAS}
# Nome de exibição (com acento) e posição no mini mapa (coluna, linha).
# Superfície em linha (linha 0); catacumbas abaixo da V03 (coluna 6), de onde se entra nelas.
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
    "D01": (6, 1), "D02": (7, 1), "D08": (6, 2), "D03": (7, 2), "D05": (8, 2),
    "D07": (6, 3), "D04": (7, 3), "D06": (6, 4),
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
    buracos_piso = {sid: [] for sid in dim}       # (x, largura)
    for a, xa, na, b, xb, nb in POCOS:
        if na is None:
            buracos_piso[a].append((xa, POCO_LARGURA))
        if nb is None:
            buracos_piso[b].append((xb, POCO_LARGURA))
    for a, xa, na, b, xc in ATALHOS:
        if na is None:
            buracos_piso[a].append((xa, POCO_LARGURA))
    for sid, trechos in RIOS.items():
        x0, x1 = min(t[0] for t in trechos), max(t[1] for t in trechos)
        buracos_piso[sid].append((x0, x1 - x0))
    e_aberto = {a for a, _ in LIGACOES_H}
    w_aberto = {b for _, b in LIGACOES_H}

    salas = []
    for sid, nome, _, _, extras in SALAS:
        w, h = dim[sid]
        f = fl[sid]
        solidos = [sol(0, -32, w, 32)]
        x = 0
        for g, gl in sorted(buracos_piso[sid]):
            if g > x:
                solidos.append(sol(x, f, g - x, PISO))
            x = g + gl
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
                      if not any(g - 40 <= x <= g + gl + 8 for g, gl in furos)), 96)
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
    if isinstance(nivel, tuple) and nivel[0] == "corda":   # alto de uma corda
        return nivel[1], 24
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
        self.frente: list[str] = []        # nós escritos depois do Niketas (PROPS_FRONT)
        self._ids: dict[str, str] = {}

    def tex(self, path: str) -> str:
        if path not in self._ids:
            key = f"t{len(self._ids)}"
            self._ids[path] = key
            self.exts.append((key, "Texture2D", path))
        return self._ids[path]

    def node(self, nome, tipo, parent, *props):
        self.lines += ["", f'[node name="{nome}" type="{tipo}" parent="{parent}"]', *props]

    def sprite(self, nome, path, x, y, parent="Arte", region=None, extra=(), src=(0, 0)):
        """Sprite2D com o canto superior esquerdo em (x, y). `region` (w, h) repete a textura;
        `src` é o canto da região dentro da textura (para recortar um pedaço)."""
        props = [f'texture = ExtResource("{self.tex(path)}")', "centered = false",
                 f"position = Vector2({fmt(x)}, {fmt(y)})"]
        if region:
            props = ["texture_repeat = 2"] + props + ["region_enabled = true",
                                                      f"region_rect = Rect2({fmt(src[0])}, {fmt(src[1])}, "
                                                      f"{fmt(region[0])}, {fmt(region[1])})"]
        self.node(nome, "Sprite2D", parent, *props, *extra)

    def na_frente(self, nome, path, x, y):
        """Sprite na frente do jogador (nó Frente, escrito depois do Niketas)."""
        if not self.frente:
            self.frente += ["", '[node name="Frente" type="Node2D" parent="."]']
        self.frente += ["", f'[node name="{nome}" type="Sprite2D" parent="Frente"]',
                        f'texture = ExtResource("{self.tex(path)}")', "centered = false",
                        f"position = Vector2({fmt(x)}, {fmt(y)})"]

    def no_chao(self, nome, path, x, chao, parent="Arte"):
        """Prop apoiado no chão: base do PNG em y = chao."""
        self.sprite(nome, path, x, chao - png_size(path)[1], parent)


CJ = "res://assets/environment/cais_jogavel/"
BG = "res://assets/backgrounds/"   # fundos de parallax (pranchas do ChatGPT, fundos_chatgpt.py)
P1 = "res://assets/environment/cais_p01/"
V3 = "res://assets/environment/props/cais_v3/"
CGV = "res://assets/environment/chatgpt/V/"
CGH = "res://assets/environment/chatgpt/H/"
CGP = "res://assets/environment/chatgpt/P/"   # peças recortadas do atlas do ChatGPT (tools/sprites/atlas_chatgpt)
def p_v3(nome: str) -> str:
    return V3 + nome + ".png"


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
    a.sprite("CeuMar", BG + "porto/ceu_mar.png", 0, dy, "Fundo")
    a.node("Muralhas", "Parallax2D", ".", "scroll_scale = Vector2(0.45, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Trecho", BG + "porto/muralhas.png", 0, dy + 205 - 63, "Muralhas")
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
        a.no_chao(f"Prop{i}_{nome}", p_v3(nome), x, chao(x))
    a.sprite("Amarra", P1 + "amarra.png", 150, f - 32)
    return a


P2 = "res://assets/environment/cais_p02/"


def tablados(a: Arte, room: dict, plats: list, desenhar=None) -> None:
    """Tablados de tábua da P02 sobre esteios, para as plataformas `plats` (atravessáveis).

    Esteio na ponta oeste de cada tablado, na ponta leste quando nada continua dali e a
    cada ~128 px nos longos, com escoras nos do meio; cada esteio desce até a primeira
    superfície abaixo. `desenhar` (filtro) escolhe quais recebem tábua e esteio; as outras
    só servem de apoio.
    """
    f, w = room["piso"], room["w"]
    topos = [(s[1], s[0], s[0] + s[2]) for s in plats] + [(f, 0, w)]

    def apoio(x: float, y: float) -> float:
        return min(t for t, x0, x1 in topos if t > y and x0 <= x < x1)

    alvo = [s for s in plats if desenhar is None or desenhar(s)]
    n = 0
    for x, y, pw, _ph, *_ in alvo:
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
    for i, (x, y, pw, _ph, *_) in enumerate(alvo):
        a.sprite(f"Tablado{i}", P2 + "plataforma.png", x, y, region=(pw, 12))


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
        a.no_chao(f"Prop{i}_{nome}", p_v3(nome), x, f)
    no_alto = [("caixa_alta", 392, 576), ("sacos_empilhados", 420, 576), ("anfora_oliveira", 712, 576),
               ("barril", 736, 576), ("cesto_vazio", 1168, 480)]
    for i, (nome, x, chao) in enumerate(no_alto):
        a.no_chao(f"PropAlto{i}_{nome}", p_v3(nome), x, chao)
    a.sprite("Lanterna0", p_v3("lanterna_parede"), 806, 600)
    a.sprite("Lanterna1", p_v3("lanterna_parede"), 300, 520)
    a.sprite("Talha", P2 + "talha.png", 832 - 16, LINHA - 2)
    tablados(a, room, plats)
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
    a.sprite("CeuMar", BG + "porto/ceu_mar.png", 0, dy, "Fundo")
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Fachadas", BG + "porto/fachadas.png", 0, f - 144, "Casario")
    a.node("Arte", "Node2D", ".")
    # Chão: lajeado por cima, cantaria do cais no corpo.
    a.sprite("Lajes", P3 + "lajes_topo.png", 0, f, region=(w, 14))
    a.sprite("ChaoCorpo", CJ + "cantaria.png", 0, f + 14, region=(w, h - f - 14))
    # Muro do armazém com o portal da saída oeste; o muro sobe até o teto.
    a.sprite("MuroOeste", P3 + "muro_oeste.png", 0, f - 144 - 224, region=(120, 224))
    a.sprite("Portal", P3 + "portal_oeste.png", 0, f - 144)
    a.no_chao("LanternaPortal", p_v3("lanterna_parede"), 116, f - 84)
    # Descanso (20%): oratório e banco; sacos do armazém junto ao muro.
    a.no_chao("Oratorio", CJ + "oratorio.png", 232, f)
    a.no_chao("BancoOratorio", P3 + "banco.png", 296, f)
    a.no_chao("Sacos", p_v3("sacos_empilhados"), 140, f)
    # Patamar do graybox: sol(448, f - 32, 128, 32).
    a.sprite("Patamar", P3 + "patamar.png", 448, f - 32)
    # Arcada: vãos de 96 a partir de AX0 e o pilar que fecha a leste.
    for i in range(NV):
        a.sprite(f"Vao{i}", P3 + "arcada_vao.png", AX0 + i * 96, f - 152)
    a.sprite("ArcadaFim", P3 + "arcada_fim.png", AX1, f - 152)
    # Nichos no fundo do 2º e do 4º vão (no meio do vão: pilar de 14 + 41).
    for i in (1, 3):
        a.sprite(f"Nicho{i}", P3 + "nicho.png", AX0 + i * 96 + 55 - 21, f - 5 - 48)
    a.no_chao("BancoArcada0", P3 + "banco.png", AX0 + 36, f)
    a.no_chao("BancoArcada1", P3 + "banco.png", AX0 + 2 * 96 + 36, f)
    for i in (2, 4):
        a.no_chao(f"Lanterna{i}", p_v3("lanterna_parede"), AX0 + i * 96 - 6, f - 92)
    # Estandartes (8 quadros, 8 FPS) pendurados da cornija, sobre os pilares de dentro.
    a.node("Estandartes", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 8.0")
    for i in (1, 3, 5):
        a.sprite(f"Estandarte{i}", P3 + "estandarte.png", AX0 + i * 96, f - 152 + 16, "Arte/Estandartes",
                 extra=("hframes = 8", f"metadata/frame_offset = {i}"))
    # Bagagens das delegações (delegações em 55–75%: 704..960).
    a.no_chao("Bau0", P3 + "bau.png", 596, f)
    a.no_chao("Fardos0", P3 + "fardos.png", 1000, f)
    a.no_chao("Bau1", P3 + "bau.png", 1040, f)
    a.no_chao("CaixaPano", p_v3("caixa_pano"), 1072, f)
    a.no_chao("Carroca", p_v3("carroca_mao"), 1146, f)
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
    a.sprite("Ceu", BG + "porto/fundo_p04.png", 0, 0, "Fundo")
    a.node("Arte", "Node2D", ".")
    # Torre atrás do adarve; escada encostada na muralha; corte da muralha com o túnel.
    a.sprite("Torre", P4 + "torre.png", 392, f - 352)
    a.sprite("Escada", P4 + "escada.png", 96, f - 96)
    a.sprite("Muralha", P4 + "muralha_portao.png", 384, f - 160)
    a.sprite("FolhaPortao", P4 + "portao_aberto.png", 508, f - 92)
    a.sprite("Lanterna", p_v3("lanterna_parede"), 440, f - 90)
    # Chão: calçamento e cantaria dentro da cidade e no túnel; terra fora.
    a.sprite("RuaTopo", P4 + "calcada_topo.png", 0, f, region=(MX, 14))
    a.sprite("RuaCorpo", CJ + "cantaria.png", 0, f + 14, region=(MX, h - f - 14))
    a.sprite("TerraCorpo", P4 + "terra.png", MX, f + 14, region=(w - MX, h - f - 14))
    a.sprite("TerraTopo", P4 + "terra_topo.png", MX, f - 4, region=(w - MX, 18))
    # Comboio do EV03 (carroça) e carga; marco miliário da Via Egnatia fora do portão.
    for i, (path, x) in enumerate(((P4 + "carroca.png", 0), (p_v3("barril"), 300),
                                   (p_v3("saco_graos"), 322), (P4 + "marco.png", 598))):
        a.no_chao(f"Prop{i}_{Path(path).stem}", path, x, f)
    return a


VV = "res://assets/environment/vale_v/"


def fundos_vale(a: Arte, room: dict) -> None:
    """Céu, colinas e linha de copas do kit do Vale, feitos para o chão em y = 320; em salas
    mais altas descem f - 320 px, com a cor do topo do céu atrás de tudo."""
    w, h, f = room["w"], room["h"], room["piso"]
    dy = f - 320
    if dy:
        a.node("CeuTopo", "ColorRect", ".", f"offset_right = {fmt(w)}.0", f"offset_bottom = {fmt(h)}.0",
               "color = Color(0.203922, 0.196078, 0.329412, 1)")
    for nome, img, escala, y in (("Fundo", "fundo_vale", 0.3, dy), ("Colinas", "colinas", 0.5, 180 + dy),
                                 ("Bosque", "bosque", 0.75, f - 130)):
        a.node(nome, "Parallax2D", ".", f"scroll_scale = Vector2({escala}, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
        a.sprite("Faixa", BG + "vale/" + img + ".png", 0, y, nome)


def p_vv(nome: str) -> str:
    return VV + nome + ".png"


def arte_v01(room: dict) -> Arte:
    """Estrada florestal. Mesma montagem de tools/sprites/elenco_v3/previa_v01.py, no chão
    do graybox (f = 320). Continua a saída da P04: fim de tarde, estrada de terra, ciprestes.
    Três camadas de fundo em parallax (céu e serras, colinas, linha de copas); o outeiro do
    graybox (400..880, 24 px) e o tronco caído (1280..1472, 24 px) cobrem os sólidos; árvores
    e miúdos atrás do jogador; capim escuro na frente, preso à borda de baixo."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    fundos_vale(a, room)
    a.node("Arte", "Node2D", ".")
    arvores = [("carvalho", 96, f), ("cipreste", 300, f), ("arvore_b", 600, f - 24), ("cipreste", 930, f),
               ("carvalho", 1040, f), ("arvore_b", 1580, f), ("cipreste", 1736, f), ("cipreste", 1764, f)]
    for i, (nome, x, ch) in enumerate(arvores):
        a.no_chao(f"Arvore{i}_{nome}", p_vv(nome), x, ch)
    # Chão: estrada da P04 com sulcos (topo na linha 4) e a terra da P04 no corpo.
    a.sprite("TerraCorpo", P4 + "terra.png", 0, f + 14, region=(w, h - f - 14))
    a.sprite("EstradaTopo", VV + "estrada_topo.png", 0, f - 4, region=(w, 18))
    a.sprite("Outeiro", VV + "outeiro.png", 400, f - 28)
    a.sprite("Tronco", VV + "tronco.png", 1276, f - 30)
    miudos = [("arbusto_a", 20, f), ("pedra_b", 232, f), ("tufo_a", 360, f), ("samambaia", 384, f),
              ("flores", 640, f - 24), ("arbusto_b", 700, f - 24), ("pedra_a", 900, f), ("tufo_b", 960, f),
              ("cruz", 1160, f), ("flores", 1188, f), ("arbusto_a", 1236, f), ("pedra_c", 1490, f),
              ("tufo_a", 1610, f), ("arbusto_b", 1690, f), ("samambaia", 1840, f), ("pedra_a", 1880, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", p_vv(nome), x, ch)
    # Caixa de suprimento (80%): por enquanto só a caixa do cais V3, sem pickup.
    a.no_chao("CaixaSuprimento", p_v3("caixa_pequena"), round(w * 0.8), f)
    for i, x in enumerate((250, 1000, 1640)):
        a.na_frente(f"Moita{i}", VV + "moita_frente.png", x, h + 4 - png_size(VV + "moita_frente.png")[1])
    return a



# --- Povoado (H01–H03) ----------------------------------------------------------
# Uma peça própria: o casario rural (tools/sprites/elenco_v3/povoado_h.js), em parallax.
# O resto é reaproveitado: céu e lago do cais V3 (o lago de Ócrida, com a cidade do outro
# lado), madeira da P02 (tablados, esteios, guarda-corpo, prateleiras, parede de cascalho,
# tesouras), telhado da P03, terra, escada e carroça da P04, props do cais V3.

PH = "res://assets/environment/povoado_h/"
CGM = "res://assets/environment/chatgpt/M/"   # peças recortadas do atlas do ChatGPT (tools/sprites/atlas_chatgpt)
LAGO_H = "res://assets/backgrounds/ocrida/fundo_ocrida.png"   # céu e lago sem as cúpulas de Dirráquio

def fundo_lago(a: Arte, f: float, png: str = None) -> None:
    """Céu e lago em parallax, como na P01 (o ceu_mar foi feito para o chão em y = 288).
    png: outro fundo de 640x360 no mesmo formato (o povoado usa o lago de Ócrida, sem as cúpulas)."""
    dy = f - 288
    a.node("Fundo", "Parallax2D", ".", "scroll_scale = Vector2(0.4, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.node("CeuTopo", "ColorRect", "Fundo", "offset_right = 640.0", f"offset_bottom = {fmt(dy)}.0",
           "color = Color(0.203922, 0.196078, 0.329412, 1)")
    a.sprite("CeuMar", png or (BG + "porto/ceu_mar.png"), 0, dy, "Fundo")


def chao_terra(a: Arte, room: dict, x0: float, x1: float, nome="Terra") -> None:
    f, h = room["piso"], room["h"]
    a.sprite(f"{nome}Corpo", P4 + "terra.png", x0, f + 14, region=(x1 - x0, h - f - 14))
    a.sprite(f"{nome}Topo", P4 + "terra_topo.png", x0, f - 4, region=(x1 - x0, 18))


def telhado(a: Arte, nome: str, x0: float, x1: float, y: float) -> None:
    """Faixa de telhas e cornija do alto da arcada da P03 (16 px), repetida."""
    a.sprite(nome, P3 + "arcada_vao.png", x0, y, region=(x1 - x0, 16))


def cerca(a: Arte, nome: str, x0: float, x1: float, chao: float) -> None:
    """Cerca de ripas: o guarda-corpo da P02 no chão."""
    a.sprite(nome, P2 + "guarda_corpo.png", x0, chao - 20, region=(x1 - x0, 20))


def arte_v02(room: dict) -> Arte:
    """Ruínas da estrada. Mesma montagem de tools/sprites/elenco_v3/previa_v02.py, no chão do
    graybox (f = 704). Kit do Vale (vale_v.js) com as peças de ruína em calcário antigo: o bloco
    do graybox (320..416) é uma mureta; a plataforma U (416..928, f - 128) é o entablamento de um
    pórtico, com passagem por baixo entre as colunas; os degraus 448/496/544 e o recesso
    (592..784) são o topo de um muro em ruína com um arco; os degraus que descem (928..1216)
    são uma escadaria. Os fundos da V01 descem f - 320 px; acima deles, a cor do topo do céu."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    fundos_vale(a, room)
    a.node("Arte", "Node2D", ".")
    for i, (nome, x, ch) in enumerate([("carvalho", 120, f), ("cipreste", 270, f), ("arvore_b", 640, f - 128),
                                       ("cipreste", 830, f - 128), ("carvalho", 1150, f)]):
        a.no_chao(f"Arvore{i}_{nome}", p_vv(nome), x, ch)
    a.sprite("TerraCorpo", P4 + "terra.png", 0, f + 14, region=(w, h - f - 14))
    a.sprite("EstradaTopo", VV + "estrada_topo.png", 0, f - 4, region=(w, 18))
    a.sprite("MuroArco", VV + "muro_arco.png", 448, f - 224)
    a.sprite("Portico", VV + "portico.png", 416, f - 128)
    a.sprite("Escadaria", VV + "escadaria.png", 928, f - 96)
    a.sprite("Mureta", VV + "mureta.png", 320, f - 34)
    miudos = [("arbusto_a", 30, f), ("coluna_quebrada", 210, f), ("tambor", 250, f), ("samambaia", 300, f),
              ("capitel", 600, f), ("pedra_b", 760, f), ("tufo_a", 880, f), ("arbusto_b", 470, f - 128),
              ("flores", 820, f - 128), ("tufo_b", 700, f - 224), ("pedra_a", 1230, f), ("tambor", 1100, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", p_vv(nome), x, ch)
    for i, x in enumerate((140, 1010)):
        a.na_frente(f"Moita{i}", VV + "moita_frente.png", x, h + 4 - png_size(VV + "moita_frente.png")[1])
    return a


def arte_v03(room: dict) -> Arte:
    """Ponte do Genuso, estado da ida (V03_ANTES; os outros dois estados ainda não existem).
    Mesma montagem de tools/sprites/elenco_v3/previa_v03.py, no chão do graybox (f = 704).
    O piso é o leito seco do rio (camada L); a estrada sobe por aterros com degraus de pedra
    (128..512 e 1408..1792) ao tabuleiro (512..1408, f - 128) da ponte romana de dois arcos, com
    o pilar central (832..1088) sobre o sólido de estrutura. O rio corre sob os arcos, no vão
    do piso (640..1280), fundo demais para passar a pé: a ponte é a única travessia. No tabuleiro, as
    carroças do comboio da P04 (20–65%) e os NPCs de NPCS["V03"]."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    T = f - 128
    fundos_vale(a, room)
    a.node("Arte", "Node2D", ".")
    a.node("Rio", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 4.0")
    for i, x in enumerate(range(512, 1408, 64)):
        a.sprite(f"Faixa{i}", VV + "rio.png", x, f - 36, "Arte/Rio", extra=("hframes = 4",))
    for i, (nome, x, ch) in enumerate([("carvalho", 0, f), ("cipreste", 200, f), ("arvore_b", 300, f),
                                       ("cipreste", 1440, f), ("carvalho", 1560, f), ("cipreste", 1830, f)]):
        a.no_chao(f"Arvore{i}_{nome}", p_vv(nome), x, ch)
    a.sprite("TerraCorpo", P4 + "terra.png", 0, f + 14, region=(w, h - f - 14))
    a.sprite("EstradaOeste", VV + "estrada_topo.png", 0, f - 4, region=(512, 18))
    # Margens de cascalho (512..640 e 1280..1408) e o rio no vão do piso (640..1280, RIOS):
    # faixas animadas do rio.png sem a margem de grama (linhas 0..6), emendadas na água do fundo
    # (que acaba em f + 4) e descendo até o pé da sala: o rio é fundo.
    a.sprite("MargemOeste", VV + "cascalho_topo.png", 512, f - 4, region=(128, 18))
    a.sprite("MargemLeste", VV + "cascalho_topo.png", 1280, f - 4, region=(128, 18))
    a.node("Agua", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 4.0")
    for j, y in enumerate((f + 4, f + 37)):
        for i, x in enumerate(range(640, 1280, 64)):
            a.sprite(f"Faixa{j}_{i}", VV + "rio.png", x, y, "Arte/Agua", region=(256, 33), src=(0, 7),
                     extra=("hframes = 4", f"frame = {(i + j) % 4}"))
    a.sprite("EstradaLeste", VV + "estrada_topo.png", 1408, f - 4, region=(w - 1408, 18))
    a.sprite("Ponte", VV + "ponte.png", 512, T - 12)
    a.sprite("AterroOeste", VV + "aterro_oeste.png", 128, T)
    a.sprite("AterroLeste", VV + "aterro_leste.png", 1408, T)
    miudos = [("arbusto_a", 60, f), ("juncos", 616, f), ("juncos", 1284, f), ("juncos", 1350, f),
              ("arbusto_b", 1810, f), ("pedra_b", 1870, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", p_vv(nome), x, ch)
    # Os três estados da arte sobre a mesma colisão (documento, seção 5.6): carroças A/B e cargas
    # (peças do atlas do ChatGPT, tools/sprites/atlas_chatgpt), fumaça e poeira. Ver ponte_estados.gd.
    a.exts.append(("estados", "Script", "res://scripts/level/ponte_estados.gd"))
    a.node("Estados", "Node2D", "Arte", 'script = ExtResource("estados")')
    CGV = "res://assets/environment/chatgpt/V/"
    estados = {
        "Ida": [("carroca_intacta", 556, 0), ("barris", 676, 0), ("sacos", 700, 0),
                ("carroca_intacta", 926, 0), ("caixas", 1050, 0), ("caixa_p", 1150, 0)],
        "Emboscada": [("carroca_dano_a", 556, 0), ("barris", 686, 0), ("estilhacos", 640, 0),
                      ("carroca_dano_b", 922, 0), ("caixas", 1070, 0), ("caixa_p", 1010, 0),
                      ("fumaca_a", 940, -60), ("poeira_a", 600, -6), ("poeira_b", 1000, -6)],
        "Apos": [("carroca_dano_c", 556, 0), ("carroca_queimada_a", 922, 0), ("estilhacos", 700, 0),
                 ("caixa_p", 1010, 0), ("sacos", 1090, 0), ("fumaca_b", 950, -60)],
    }
    for estado, itens in estados.items():
        a.node(estado, "Node2D", "Arte/Estados")
        for i, (peca, x, dy) in enumerate(itens):
            a.no_chao(f"{estado}{i}_{peca}", CGV + peca + ".png", x, T + dy, f"Arte/Estados/{estado}")
    # Caverna das catacumbas sob o arco oeste (544..608): o poço de pedra da D01 aparece quando
    # os almanasianos fecham o portão (marco ponte_bloqueada, AcessoCondicional). Pedras soltas
    # em volta da boca. Placeholder: peças do kit A06 e do vale, sem arte própria ainda.
    a.node("Caverna", "Node2D", "Arte", "visible = false")
    a.sprite("Boca", "res://assets/environment/catacumbas_a06/buraco.png", 544, f - 4, "Arte/Caverna", region=(64, h - f + 4))
    for i, (peca, x) in enumerate([("pedra_m", 514), ("pedra_p", 612)]):
        a.no_chao(f"Pedra{i}_{peca}", f"res://assets/environment/chatgpt/V/{peca}.png", x, f, "Arte/Caverna")
    # Rastros dos almanasianos: descem do aterro oeste até a boca da caverna.
    for i, x in enumerate((416, 464)):
        a.sprite(f"Pegadas{i}", MM + "pegadas.png", x, f + 1, "Arte/Caverna")
    # Portão da ponte (PORTOES): na ponta leste do tabuleiro, sobre o primeiro degrau (x 1446, pé em T).
    # Placeholder: postes e folha do portão da P04 (portao_p04.js); falta a arte própria (ASSET_LIST).
    px = PORTOES["V03"]["x"]
    a.node("PortaoPonte", "Node2D", "Arte")
    for estado in ("Fechado", "Aberto"):
        a.node(estado, "Node2D", "Arte/PortaoPonte", *(["visible = false"] if estado == "Aberto" else []))
        a.no_chao("PosteOeste", P4 + "portao_fechado.png", px - 46, T, f"Arte/PortaoPonte/{estado}")
        a.no_chao("PosteLeste", P4 + "portao_fechado.png", px + 28, T, f"Arte/PortaoPonte/{estado}")
    a.no_chao("Folha", P4 + "portao_aberto.png", px - 28, T, "Arte/PortaoPonte/Fechado")
    a.no_chao("FolhaAberta", CGP + "folha_portao.png", px - 66, T, "Arte/PortaoPonte/Aberto")
    for i, x in enumerate((60, 1660)):
        a.na_frente(f"Moita{i}", VV + "moita_frente.png", x, h + 4 - png_size(VV + "moita_frente.png")[1])
    return a


def arte_v04(room: dict) -> Arte:
    """Ruínas da encosta. Mesma montagem de tools/sprites/elenco_v3/previa_v04.py, no chão do
    graybox (f = 704): posto de vigia em ruína do kit do Vale. Os degraus (64..352) são uma
    escada maciça; a plataforma 352..672 (f - 128) é o topo de um muro com dois arcos no pé; o
    degrau 672..768 é um arco de ligação; a plataforma 768..992 (f - 192) é o topo da torre, o
    mirante (78%), com um capitel caído que lê como braseiro."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    fundos_vale(a, room)
    a.node("Arte", "Node2D", ".")
    for i, (nome, x, ch) in enumerate([("cipreste", 20, f), ("carvalho", 300, f - 128), ("arvore_b", 690, f),
                                       ("cipreste", 1010, f), ("carvalho", 1090, f), ("cipreste", 1230, f)]):
        a.no_chao(f"Arvore{i}_{nome}", p_vv(nome), x, ch)
    a.sprite("TerraCorpo", P4 + "terra.png", 0, f + 14, region=(w, h - f - 14))
    a.sprite("EstradaTopo", VV + "estrada_topo.png", 0, f - 4, region=(w, 18))
    a.sprite("Torre", VV + "torre_vigia.png", 768, f - 234)
    a.sprite("Muro", VV + "muro_passagem.png", 352, f - 128)
    a.sprite("ArcoLigacao", VV + "arco_ligacao.png", 672, f - 160)
    a.sprite("Escada", VV + "escada_sobe.png", 64, f - 96)
    miudos = [("arbusto_a", 0, f), ("pedra_b", 40, f), ("tambor", 380, f), ("samambaia", 560, f),
              ("flores", 420, f - 128), ("tufo_a", 600, f - 128), ("capitel", 800, f - 192), ("tufo_b", 870, f - 192),
              ("pedra_c", 940, f - 192), ("coluna_quebrada", 1040, f), ("arbusto_b", 1150, f), ("pedra_a", 1200, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", p_vv(nome), x, ch)
    for i, x in enumerate((200, 1120)):
        a.na_frente(f"Moita{i}", VV + "moita_frente.png", x, h + 4 - png_size(VV + "moita_frente.png")[1])
    return a


# --- Montanhas da Candávia (M01–M02) ---------------------------------------------
# Kit próprio (tools/sprites/elenco_v3/montanha_m.js): hora azul, rocha fria na rampa ferro.

MM = "res://assets/environment/montanha_m/"

def fundos_montanha(a: Arte, room: dict, pinhal: bool = True) -> None:
    """Céu da hora azul e serras (0.3), encosta com pinheiros (0.5), névoa translúcida (0.6) e,
    se `pinhal`, a linha de pinheiros atrás da trilha (0.8). Feitos para o chão em y = 320; em
    salas mais altas descem f - 320 px, com a cor do topo do céu atrás de tudo."""
    w, h, f = room["w"], room["h"], room["piso"]
    a.node("CeuTopo", "ColorRect", ".", f"offset_right = {fmt(w)}.0", f"offset_bottom = {fmt(h)}.0",
           "color = Color(0.203922, 0.196078, 0.329412, 1)")
    camadas = [("Fundo", BG + "montanha/fundo_montanha", 0.3, f - 320, ()), ("Serras", BG + "montanha/serras", 0.5, f - 250, ()),
               ("Nevoa", MM + "nevoa", 0.6, f - 160, ("modulate = Color(1, 1, 1, 0.35)",))]
    if pinhal:
        camadas.append(("Pinhal", BG + "montanha/pinhal", 0.8, f - 150, ()))
    for nome, img, escala, y, extra in camadas:
        a.node(nome, "Parallax2D", ".", f"scroll_scale = Vector2({escala}, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
        a.sprite("Faixa", img + ".png", 0, y, nome, extra=extra)


def chao_trilha(a: Arte, room: dict) -> None:
    w, h, f = room["w"], room["h"], room["piso"]
    a.sprite("RochaCorpo", MM + "rocha_corpo.png", 0, f + 14, region=(w, h - f - 14))
    a.sprite("TrilhaTopo", MM + "trilha_topo.png", 0, f - 4, region=(w, 18))


def arte_m01(room: dict) -> Arte:
    """Subida. Mesma montagem de tools/sprites/elenco_v3/previa_m.py, no chão do graybox
    (f = 704). Os degraus 128..416 são terraços de rocha natural; os degraus de 32 (512..672)
    são blocos empilhados que sobem à laje saliente do platô (672..928, f - 160), com a rota de
    baixo passando sob ela. Rastros do EV08 a leste: pegadas na trilha e um farrapo de pano
    vermelho num galho da árvore seca junto à saída."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    fundos_montanha(a, room)
    a.node("Arte", "Node2D", ".")
    for i, (nome, x, ch) in enumerate([("pinheiro", 30, f), ("arvore_seca", 440, f), ("pinheiro_b", 700, f - 160),
                                       ("pinheiro", 1000, f), ("pinheiro_b", 1140, f), ("arvore_seca", 1200, f)]):
        a.no_chao(f"Arvore{i}_{nome}", MM + nome + ".png", x, ch)
    chao_trilha(a, room)
    a.node("Rastros", "Node2D", "Arte")
    for i, x in enumerate((900, 964, 1028, 1092, 1156)):
        a.sprite(f"Pegadas{i}", MM + "pegadas.png", x, f + 1, "Arte/Rastros")
    a.sprite("Terracos", MM + "terracos.png", 128, f - 93)   # atlas do ChatGPT (286x95, casa com os 3 degraus do graybox)
    a.sprite("Rochedo", MM + "rochedo.png", 512, f - 160)
    miudos = [("zimbro", 20, f), ("pedra_fria_b", 420, f), ("capim_ralo", 480, f), ("zimbro", 760, f - 160),
              ("capim_ralo", 860, f - 160), ("pedra_fria_a", 960, f), ("capim_ralo", 1080, f), ("zimbro", 1180, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", MM + nome + ".png", x, ch)
    a.sprite("Farrapo", MM + "farrapo.png", 1214, f - 78, "Arte/Rastros")
    return a


def arte_m02(room: dict) -> Arte:
    """Desfiladeiro. Mesma montagem de tools/sprites/elenco_v3/previa_m.py, no chão do graybox
    (f = 704). A parede do outro lado da garganta (parallax 0.7) cobre o céu; os degraus de 48
    (768..960) e a plataforma (960..1056, f - 128) são uma escadaria talhada na rocha que leva ao
    portal antigo na face do penhasco (1056..1120), desmoronado: a entrada das catacumbas
    passou para a V03 (sob a ponte), e os pedregulhos fecham o portal. Ponto de
    investigação a 70%: as pegadas terminam junto a uma lanterna caída. Pedregulhos ao lado da
    saída leste, sem bloqueá-la (o desmoronamento fica para depois)."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    fundos_montanha(a, room, pinhal=False)
    a.node("Paredao", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(1280, 0)", "repeat_times = 3")
    a.sprite("Faixa", BG + "montanha/paredao.png", 0, f - 300, "Paredao")   # faixa do ChatGPT (fundo_paredao.py)
    a.node("Arte", "Node2D", ".")
    for i, (nome, x, ch) in enumerate([("pinheiro_b", 60, f), ("arvore_seca", 300, f), ("pinheiro", 560, f),
                                       ("pinheiro_b", 1190, f)]):
        a.no_chao(f"Arvore{i}_{nome}", MM + nome + ".png", x, ch)
    chao_trilha(a, room)
    a.node("Rastros", "Node2D", "Arte")
    for i, x in enumerate((640, 704, 768)):
        a.sprite(f"Pegadas{i}", MM + "pegadas.png", x, f + 1, "Arte/Rastros")
    a.sprite("Portal", MM + "portal.png", 940, f - 128 - 137)   # atlas do ChatGPT, sobre a plataforma
    a.no_chao("PosteLanterna", CGM + "poste_lanterna.png", 640, f)
    a.sprite("Escadaria", MM + "escadaria_rocha.png", 768, f - 128)
    # Portal desmoronado: duas pilhas de pedregulhos fecham a boca inteira (a entrada mudou para a V03).
    a.no_chao("PortalDesmoronado", MM + "pedregulhos.png", 937, f - 128)
    a.no_chao("PortalDesmoronado2", MM + "pedregulhos.png", 932, f - 128 - 34)
    miudos = [("pedra_fria_a", 200, f), ("zimbro", 400, f), ("capim_ralo", 650, f), ("lanterna_caida", 880, f),
              ("capim_ralo", 1240, f)]
    for i, (nome, x, ch) in enumerate(miudos):
        a.no_chao(f"Miudo{i}_{nome}", MM + nome + ".png", x, ch)
    a.no_chao("PedregulhosCG", MM + "pedregulhos.png", 1120, f)
    return a


def arte_h01(room: dict) -> Arte:
    """Entrada rural. Estrada de terra vinda das montanhas, cercas de ripas, o barranco do
    graybox (384..640, 24 px) e, a leste, as primeiras casas do povoado em parallax."""
    a = Arte()
    w, f = room["w"], room["piso"]
    fundo_lago(a, f, LAGO_H)
    # Casas ao longe só no fim leste (três casas e a torre das fachadas da P03).
    a.node("Casas", "Parallax2D", ".", "scroll_scale = Vector2(0.8, 1)")
    a.sprite("Casario", BG + "povoado/casario_rural.png", 810, f - 140, "Casas", region=(340, 144), src=(300, 0))
    a.node("Arte", "Node2D", ".")
    chao_terra(a, room, 0, w)
    # Barranco do graybox: sol(384, f - 24, 256, 24).
    a.sprite("BarrancoCorpo", P4 + "terra.png", 384, f - 10, region=(256, 10))
    a.sprite("BarrancoTopo", P4 + "terra_topo.png", 384, f - 28, region=(256, 18))
    cerca(a, "Cerca0", 120, 352, f)
    cerca(a, "Cerca1", 672, 928, f)
    cerca(a, "Cerca2", 1040, 1216, f)
    props = [(P4 + "marco.png", 24, f), (p_v3("poste_corda"), 92, f), (PH + "trigal.png", 108, f), (PH + "trigal.png", 150, f),
             (p_v3("saco"), 380, f), (p_v3("cesto_vazio"), 420, f - 24), (V3 + "sacos_empilhados", 590, f - 24),
             (P4 + "carroca.png", 720, f), (p_v3("cesto_peixes"), 840, f), (p_v3("barril"), 868, f),
             (PH + "horta.png", 930, f), (PH + "palheiro.png", 1030, f), (V3 + "anfora.png", 1110, f),
             (CGH + "cesto.png", 1160, f), (CGH + "laranjeira.png", 300, f), (VV + "cipreste.png", 56, f), (VV + "cipreste.png", 1238, f)]
    for i, (path, x, chao) in enumerate(props):
        path = path if path.endswith(".png") else path + ".png"
        a.no_chao(f"Prop{i}_{Path(path).stem}", path, x, chao)
    return a


def arte_h02(room: dict) -> Arte:
    """Praça do povoado. Escada de pedra (64..352), escadinha de madeira (352..480) e a
    varanda (480..960, f - 128) de uma casa rural (térreo de pedra seca, sobrado de taipa
    com enxaimel, beiral de telha canal); sob a varanda, a porta,
    o nicho com a imagem que o pregador quer quebrar e cacos no chão; mercado a leste."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    HX0, HX1, HY = 464, 976, f - 272          # casa da varanda
    fundo_lago(a, f, LAGO_H)
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Casas", BG + "povoado/casario_rural.png", 0, f - 144, "Casario")
    a.node("Arte", "Node2D", ".")
    # Chão: calçada da P04 por cima, cantaria no corpo.
    a.sprite("Calcada", P4 + "calcada_topo.png", 0, f, region=(w, 14))
    a.sprite("ChaoCorpo", CJ + "cantaria.png", 0, f + 14, region=(w, h - f - 14))
    # Casa rural (povoado_h.js): térreo de pedra seca sob a varanda, sobrado de taipa com
    # enxaimel (esteios a cada 64 a partir de HX0, mais o último em HX1 - 6), beiral de telha.
    a.sprite("CasaTerreo", PH + "pedra_seca.png", HX0, f - 128, region=(HX1 - HX0, 128))
    a.sprite("CasaSobrado", PH + "sobrado.png", HX0, HY, region=(HX1 - HX0, f - 128 - HY))
    a.sprite("CasaEsteioFim", PH + "sobrado.png", HX1 - 6, HY, region=(6, f - 128 - HY))
    a.sprite("CasaBeiral", PH + "beiral.png", HX0 - 16, HY - 22, region=(HX1 - HX0 + 32, 28))
    for i, cx in enumerate((560, 752, 880)):               # no meio dos vãos, longe dos esteios
        a.sprite(f"Janela{i}", PH + "janela_rural.png", cx - 18, HY + 44)
    a.no_chao("Porta", PH + "porta_rural.png", 600, f)
    a.no_chao("LanternaPorta", p_v3("lanterna_parede"), 652, f - 70)
    a.sprite("Nicho", P3 + "nicho.png", 833, f - 5 - 48)
    a.no_chao("Cacos0", p_v3("anfora_quebrada"), 806, f)
    a.no_chao("Cacos1", p_v3("caixa_quebrada"), 872, f)
    # Escada de pedra da P04 (mesma geometria: 3 degraus de 96 x 32).
    a.sprite("Escada", P4 + "escada.png", 64, f - 96)
    # Varanda e escadinha: tablados da P02; guarda-corpo no fundo da varanda.
    plats = [s for s in room["solidos"] if s[4]]
    a.sprite("GuardaVaranda", P2 + "guarda_corpo.png", 480, f - 128 - 20, region=(480, 20))
    tablados(a, room, plats, desenhar=lambda s: s[0] >= 352)
    # Mercado a leste: duas barracas, bancos e cestos.
    a.no_chao("Barraca0", V3 + "barraca.png", 1000, f)
    a.no_chao("Barraca1", V3 + "barraca.png", 1176, f)
    props = [(P3 + "banco.png", 12), (p_v3("saco_graos"), 1090), (p_v3("cesto_peixes"), 1112),
             (p_v3("anfora_oliveira"), 1140), (p_v3("caixa_pano"), 1262 - 26), (P3 + "banco.png", 400)]
    for i, (path, x) in enumerate(props):
        a.no_chao(f"Prop{i}_{Path(path).stem}", path, x, f)
    return a


def casa_aberta(a: Arte, nome: str, x0: float, x1: float, f: float) -> None:
    """Casa em corte (reentrância explorável): parede de cascalho da P02, forro e tesouras
    no alto, telhado da P03, esteios nos cantos e uma janela no andar de cima."""
    L = f - 128 - 120                         # linha do teto (acima do andar de cima)
    a.sprite(f"{nome}Forro", P2 + "forro.png", x0, L - 112, region=(x1 - x0, 112))
    a.sprite(f"{nome}Tesouras", P2 + "tesoura.png", x0, L - 112, region=(x1 - x0, 112))
    telhado(a, f"{nome}Telhado", x0 - 8, x1 + 8, L - 128)
    a.sprite(f"{nome}Parede", P2 + "parede.png", x0, L, region=(x1 - x0, f - L))
    a.sprite(f"{nome}ParedeBase", P2 + "parede_base.png", x0, f - 24, region=(x1 - x0, 24))
    a.sprite(f"{nome}Janela", P2 + "janela.png", (x0 + x1) / 2 + 40, f - 128 - 84)
    for lado, x in (("O", x0), ("L", x1 - 10)):
        a.sprite(f"{nome}Canto{lado}", P2 + "esteio.png", x, L - 112, region=(10, f - L + 112))


def arte_h03(room: dict) -> Arte:
    """Casas e saída. Duas casas em corte: a oeste (0..400, escadinha interna e sobrado
    128..384) e a leste (632..1168, escadinha 640..768 e sobrado 768..1152, o item
    opcional a 80%U fica livre). Entre elas a barraca do comerciante; a leste, a estrada
    para Ócrida."""
    a = Arte()
    w, h, f = room["w"], room["h"], room["piso"]
    CASAS = (("CasaOeste", 0, 400), ("CasaLeste", 632, 1168))
    fundo_lago(a, f, LAGO_H)
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Casas", BG + "povoado/casario_rural.png", 0, f - 144, "Casario")
    a.node("Arte", "Node2D", ".")
    for nome, x0, x1 in CASAS:
        casa_aberta(a, nome, x0, x1, f)
    # Chão: terra fora, tábuas da P02 dentro das casas.
    chao_terra(a, room, 0, w)
    for nome, x0, x1 in CASAS:
        a.sprite(f"{nome}Piso", P2 + "piso.png", x0, f, region=(x1 - x0, h - f))
    # Dentro: prateleiras, mantimentos, lanternas.
    a.no_chao("Estante0", P2 + "prateleira_a.png", 200, f)
    a.no_chao("Estante1", P2 + "prateleira_b.png", 790, f)
    a.no_chao("Estante2", P2 + "prateleira_a.png", 1060, f)
    a.no_chao("EstanteAlta", P2 + "prateleira_b.png", 280, f - 128)
    a.sprite("Lanterna0", p_v3("lanterna_parede"), 150, f - 96)
    a.sprite("Lanterna1", p_v3("lanterna_parede"), 960, f - 96)
    dentro = [("sacos_empilhados", 290, f), ("barril", 340, f), ("caixa_alta", 366, f),
              ("anfora_tampada", 880, f), ("saco_graos", 904, f), ("barril_deitado", 1000, f),
              ("cesto_vazio", 160, f - 128), ("caixas_empilhadas", 800, f - 128), ("saco", 840, f - 128),
              ("anfora_oliveira", 1110, f - 128)]
    for i, (nome, x, chao) in enumerate(dentro):
        a.no_chao(f"Prop{i}_{nome}", p_v3(nome), x, chao)
    plats = [s for s in room["solidos"] if s[4]]
    tablados(a, room, plats)
    # Fora: barraca do comerciante (38%) e a estrada para Ócrida.
    a.no_chao("Barraca", p_v3("barraca"), 450, f)
    a.no_chao("BarracaCesto", p_v3("cesto_peixes"), 540, f)
    a.no_chao("BarracaSacos", p_v3("sacos_empilhados"), 566, f)
    cerca(a, "Cerca", 1180, 1232, f)
    a.no_chao("Marco", P4 + "marco.png", 1246, f)
    return a


ARTE = {"P01": arte_p01, "P02": arte_p02, "P03": arte_p03, "P04": arte_p04, "V01": arte_v01, "V02": arte_v02, "V03": arte_v03, "V04": arte_v04, "M01": arte_m01, "M02": arte_m02,
        "H01": arte_h01, "H02": arte_h02, "H03": arte_h03}
# Catacumbas D01–D07 (kit A06): tools/levels/arte_catacumbas.py.
import arte_catacumbas  # noqa: E402
ARTE.update(arte_catacumbas.instala(globals()))
# Ócrida O01–O03: tools/levels/arte_ocrida.py.
import arte_ocrida  # noqa: E402
ARTE.update(arte_ocrida.instala(globals()))


# --- Personagens ---------------------------------------------------------------
# NPCs do elenco V3 nas posições da tabela da seção 5 do documento (X% da largura,
# no piso B). As falas são rascunhos a partir do roteiro da seção 6 (EV01, EV02);
# nomes e papéis dos acompanhantes ainda dependem de aprovação do dono.
# (cena, nome do nó, X%, olha para a direita, falas[, chão]); sem chão, usa chao_em().
NPCS = {
    "P01": [
        ("eirene", "Eirene", 0.35, False, (
            "Bem-vindo a Dirráquio, soldado. Os navios de Constantinopla chegam cansados, e os homens também.",
            "Os enviados de Roma desembarcaram ontem. O comboio deles se forma no portão, depois da praça.",
            "Andam sumindo viajantes na Via Egnatia. Que Deus guarde o teu caminho.")),
        ("rurik", "Rurik", 0.78, False, (
            "Alto. Ah, és da escolta. Passa.",
            "Servi a guarda do imperador em Constantinopla. Aqui me pagam para vigiar caixas de azeite.",
            "O portão fica a leste, depois dos armazéns e da praça. O comboio já te espera.")),
    ],
    # P04 (revisão v1.0): o comboio se forma no portão. Guillaume é o porta-voz (PORTA_VOZ): as
    # falas dele saem de scripts/level/porta_voz_comboio.gd conforme os marcos; as daqui não valem.
    "P04": [
        ("anselmo", "Anselmo", 0.18, True, (
            "Agradecemos a escolta. Há notícias inquietantes sobre a estrada.",
            "Anoto cada passo desta viagem. Que fique escrito que viemos para ouvir.")),
        ("theodoros", "Theodoros", 0.27, True, (
            "O caminho para Ócrida exige cautela. Seguiremos juntos.",
            "Rezemos antes de partir. As montanhas de Candávia não perdoam o descuido.")),
        ("guillaume", "Guillaume", 0.70, False, ("",)),
    ],
    # EV17: o pregador devotano (sprite do Devotano) e o companheiro de Niketas. O morador
    # (22%) e o civil que reage (74%) ainda não têm sprite: a fala do morador vai na conversa.
    # V03, estado da ida (EV04): o comboio parado no tabuleiro da ponte (y = 576).
    "V03": [
        ("anselmo", "Anselmo", 0.36, False, (
            "Os animais precisavam de água. E nós, de silêncio.",
            "Anoto o nome desta ponte. Os antigos a fizeram para durar mais que as nossas querelas."), 576),
        ("theodoros", "Theodoros", 0.56, False, (
            "Nós permaneceremos aqui. Vai com Deus, e volta antes do escuro.",), 576),
        ("guillaume", "Guillaume", 0.65, False, (
            "Vamos dar descanso aos animais junto à ponte.",
            "Há uma construção na encosta, a leste. Confere se a estrada adiante está livre.",
            "Se vires alguma coisa, não te demores. Volta e avisa."), 576),
    ],
    "H02": [
        ("enemies/devotano", "Pregador", 0.58, False, (
            "Dizem que estas imagens conduzem os homens à piedade. Eu digo que devem ser quebradas.",
            "Um morador, da porta: \"Minhas crianças cresceram olhando para elas. Não vejo pecado nisso.\"",
            "Pedra pintada não salva ninguém. Quem se curva diante dela já se perdeu.")),
        ("guillaume", "Guillaume", 0.45, True, (
            "Esse homem fala como os que vimos na estrada. Já não parecem ser casos isolados.",
            "Ouvi dizer que há um grupo nas montanhas que reza de um jeito que ninguém conhece. Talvez não seja nada.",
            "Ócrida fica a leste, depois das casas. A delegação não deve esperar.")),
    ],
}


def npc_cena(cena: str) -> str:
    """"eirene" -> scenes/characters/eirene.tscn; "enemies/devotano" -> scenes/enemies/devotano.tscn."""
    return f"res://scenes/{cena if '/' in cena else 'characters/' + cena}.tscn"


def npc_id(cena: str) -> str:
    return "npc_" + cena.split("/")[-1]


def chao_em(room: dict, x: float) -> float:
    """Topo da superfície sólida mais alta sob x, perto do piso (degraus, blocos)."""
    f = room["piso"]
    tops = [s[1] for s in room["solidos"]
            if not s[4] and not s[5] and s[0] <= x < s[0] + s[2] and f - 100 <= s[1] <= f]
    return min(tops, default=f)


# --- Inimigos ------------------------------------------------------------------
# Posições da seção 4.3 do documento de level design (X% da largura, piso B ou U = a
# plataforma mais alta sob o ponto). Todos usam a IA do Reanimado (reanimado_ia.tscn);
# E01–E04 só trocam o visual (manifesto de animação) e os números. Sem animação própria
# de perseguição/dor/morte, o SpriteAnimator cai nas poses que existem.
# V03 (emboscada) fica de fora: depende do estado do evento.
# id -> (manifesto de animação, vida, dano, alcance de visão)
TIPOS_INIMIGO = {
    "E01": ("devotano", 40, 12, 140),       # saqueador da estrada
    "E02": ("devotano", 40, 12, 150),       # vigia das ruínas
    "E03": ("kenosiano", 40, 12, 150),      # assaltante do comboio
    "E04": ("almanasiano", 50, 14, 140),    # devoto almanasiano
    "E05": ("reanimado", 40, 15, 150),      # morto reanimado
    "E06": ("reanimado", 60, 18, 150),      # vigia do ossuário
    "B01": ("vardan", 200, 24, 170),        # guardião do ritual: Vardan (IA própria, vardan_ia.tscn)
}
# Chefes: IA e cena próprias; a sala ganha um nó BossArena (scripts/level/boss_arena.gd).
# id -> (cena, passagens fechadas durante a luta, passagens fechadas até a vitória,
#        nós que só aparecem com a vitória)
CHEFES = {
    "B01": ("res://scenes/enemies/boss/vardan_ia.tscn", ["PassagemPoco_D07"], [], ["PassagemPoco_D01", "Corda"]),
}
# sala -> [(id do tipo, X%, "B" ou "U")]
INIMIGOS = {
    # Revisão v1.0 (R06): de V01 a M02, só almanasianos (E04) e reanimados (E05).
    # V01 e V02 são o reconhecimento pedido pelo comboio: todos obrigatórios (ENCONTROS).
    "V01": [("E04", 0.43, "B")],
    "V02": [("E05", 0.35, "B"), ("E04", 0.72, "U")],
    "V04": [("E04", 0.40, "B"), ("E05", 0.68, "U")],
    "M01": [("E05", 0.25, "B"), ("E04", 0.60, "B"), ("E05", 0.82, "B")],   # tabela diz U, mas a M01 não tem plataforma ali
    "M02": [("E04", 0.42, "B"), ("E04", 0.75, "B")],
    "D02": [("E05", 0.50, "B")],
    "D04": [("E05", 0.25, "B"), ("E05", 0.64, "B"), ("E06", 0.82, "U")],
    "D06": [("E05", 0.45, "B"), ("E04", 0.76, "B")],
    "D07": [("E05", 0.30, "B"), ("E04", 0.70, "B")],
    "D08": [("B01", 0.60, "B")],
}
PATRULHA = 64


def nomes_inimigos(sid: str) -> list[str]:
    """Nomes dos nós de inimigo de uma sala, na ordem da tabela (E04_01, E05_01, E04_02...)."""
    contagem: dict[str, int] = {}
    out = []
    for tid, *_ in INIMIGOS.get(sid, []):
        contagem[tid] = contagem.get(tid, 0) + 1
        out.append(f"{tid}_{contagem[tid]:02d}")
    return out


def sup_em(room: dict, x: float, nivel: str):
    """(y, x_min, x_max) da superfície onde o inimigo pisa. B: o chão perto do piso;
    U: a plataforma mais alta que cobre x."""
    f = room["piso"]
    if nivel == "U":
        cand = [s for s in room["solidos"] if not s[5] and s[3] <= 48 and 0 <= s[1] < f - 64 and s[0] <= x < s[0] + s[2]]
        if cand:
            s = min(cand, key=lambda t: t[1])
            return s[1], s[0], s[0] + s[2]
        print(f"AVISO {room['id']}: sem plataforma em x={x:g}; inimigo foi para o piso")
    return chao_em(room, x), 0.0, room["w"]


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
        ("roominst", "PackedScene", "res://addons/MetroidvaniaSystem/Nodes/RoomInstance.tscn"),
    ]
    if arte:
        exts += [("ciclo", "Script", "res://scripts/level/frame_cycler.gd")] + arte.exts
    npcs = NPCS.get(room["id"], [])
    if npcs:
        exts.append(("int", "Script", "res://scripts/level/interactable.gd"))
        for cena in dict.fromkeys(c for c, *_ in npcs):
            exts.append((npc_id(cena), "PackedScene", npc_cena(cena)))
    inims = INIMIGOS.get(room["id"], [])
    if any(t not in CHEFES for t, *_ in inims):
        exts.append(("ini", "PackedScene", "res://scenes/enemies/reanimado_ia.tscn"))
    chefes = [t for t in dict.fromkeys(t for t, *_ in inims) if t in CHEFES]
    for t in chefes:
        exts.append((f"chefe_{t}", "PackedScene", CHEFES[t][0]))
    if chefes:
        exts.append(("arena", "Script", "res://scripts/level/boss_arena.gd"))
    if room["id"] in CORDAS:
        exts += [("ladder", "Script", "res://scripts/level/ladder.gd"),
                 ("corda_tex", "Texture2D", "res://assets/environment/catacumbas_a06/corda.png")]
    if room["id"] in CHAVES:
        exts += [("chave", "Script", "res://scripts/level/chave_missao.gd"),
                 ("chave_tex", "Texture2D", "res://assets/environment/catacumbas_a06/chave_ponte.png"),
                 ("chave_luz", "Texture2D", "res://assets/environment/catacumbas_a06/luz_vela.png")]
    for i, (x0, x1, _) in enumerate(RIOS.get(room["id"], [])):
        subs.append(f'[sub_resource type="RectangleShape2D" id="ShapeRio{i}"]\nsize = Vector2({fmt(x1 - x0)}, 48)')
    if any((room["id"], n) in PORTA_VOZ for _, n, *_ in npcs):
        exts.append(("portavoz", "Script", "res://scripts/level/porta_voz_comboio.gd"))
    if room["id"] in ENCONTROS and inims:
        exts.append(("encontros", "Script", "res://scripts/level/encontros_estrada.gd"))
    if room["id"] in BLOQUEIOS:
        exts.append(("bloqueio", "Script", "res://scripts/level/bloqueio_marco.gd"))
    if room["id"] in SOMEM_COM_COMBOIO:
        exts.append(("vispm", "Script", "res://scripts/level/visivel_por_marco.gd"))
    if room["id"] in PORTOES:
        exts.append(("portao", "Script", "res://scripts/level/portao_ponte.gd"))
    if room["id"] in EVENTOS_PONTE:
        exts.append(("evento", "Script", "res://scripts/level/evento_ponte.gd"))
    if RIOS.get(room["id"]):
        exts.append(("kz", "Script", "res://scripts/level/kill_zone.gd"))
    if any((room["id"], p["nome"]) in ACESSOS_CONDICIONAIS for p in room["passagens"]):
        exts.append(("acesso", "Script", "res://scripts/level/acesso_condicional.gd"))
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
    # Integração com o MetSys: marca a sala no mapa (ver gen_prologo_metsys.py).
    lines.append("")
    lines.append('[node name="RoomInstance" parent="." instance=ExtResource("roominst")]')

    for i, s in enumerate(solidos):
        x, y, w, h = s[:4]
        one_way, rampa = s[4], s[5]
        cx, cy = x + w / 2, y + h / 2
        half_w, half_h = w / 2, h / 2
        lines.append("")
        lines.append(f'[node name="Solido_{i}" type="StaticBody2D" parent="."]')
        lines.append(f"position = Vector2({fmt(cx)}, {fmt(cy)})")
        if one_way and not rampa:
            # Plataforma fina na camada 2 ("plataforma fina"), como o StoneBlock.
            # Na camada 1 o Player.fits_at() a lê como teto (agacha ao fim da
            # esquiva) e on_one_way_floor() não a reconhece (↓ + pulo não desce).
            lines.append("collision_layer = 2")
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

    for i, (x0, x1, volta) in enumerate(RIOS.get(room["id"], [])):
        lines.append("")
        lines.append(f'[node name="VoltaRio{i}" type="Marker2D" parent="."]')
        lines.append(f"position = Vector2({fmt(volta)}, {fmt(room['piso'])})")
        lines.append("")
        lines.append(f'[node name="Rio{i}" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt((x0 + x1) / 2)}, {fmt(room['piso'] + 40)})")
        lines.append('script = ExtResource("kz")')
        lines.append(f'respawn_point = NodePath("../VoltaRio{i}")')
        lines.append("")
        lines.append(f'[node name="Forma" type="CollisionShape2D" parent="Rio{i}"]')
        lines.append(f'shape = SubResource("ShapeRio{i}")')

    portao = PORTOES.get(room["id"])
    if portao:
        base = "../Arte/PortaoPonte/" if arte else ""
        lines.append("")
        lines.append('[node name="PortaoPonte" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt(portao['x'])}, {fmt(room['piso'] + portao['nivel'])})")
        lines.append('script = ExtResource("portao")')
        lines.append(f'passagem = NodePath("../{portao["passagem"]}")')
        lines.append(f"largura = {fmt(portao['largura'])}")
        if base:
            lines.append(f'nodo_fechado = NodePath("{base}Fechado")')
            lines.append(f'nodo_aberto = NodePath("{base}Aberto")')
    evento = EVENTOS_PONTE.get(room["id"])
    if evento:
        lines.append("")
        lines.append('[node name="EventoPonte" type="Node2D" parent="."]')
        lines.append('script = ExtResource("evento")')
        lines.append(f'falante = NodePath("../{evento["falante"]}")')

    for p in room["passagens"]:
        cond = ACESSOS_CONDICIONAIS.get((room["id"], p["nome"]))
        if not cond:
            continue
        marco, abertos = cond
        npath = "Array[NodePath]([" + ", ".join(f'NodePath("../{n}")' for n in abertos) + "])"
        lines.append("")
        lines.append(f'[node name="Acesso_{p["alvo"]}" type="Node2D" parent="."]')
        lines.append(f"position = Vector2({fmt(p['x'])}, {fmt(room['piso'])})")
        lines.append('script = ExtResource("acesso")')
        lines.append(f'passagem = NodePath("../{p["nome"]}")')
        lines.append(f'marco = &"{marco}"')
        lines.append(f"tamanho_tampa = Vector2({fmt(p['w'])}, {fmt(PISO)})")
        lines.append(f"visivel_aberto = {npath}")

    if npcs:
        lines.append("")
        lines.append('[node name="Personagens" type="Node2D" parent="."]')
    for cena, nome, frac, direita, falas, *chao in npcs:
        x = round(room["w"] * frac)
        y = chao[0] if chao else chao_em(room, x)
        lines.append("")
        lines.append(f'[node name="{nome}" parent="Personagens" instance=ExtResource("{npc_id(cena)}")]')
        lines.append(f"position = Vector2({fmt(x)}, {fmt(y)})")
        lines.append(f"facing_right = {'true' if direita else 'false'}")
        lines.append("")
        # Propriedades do script depois da linha script = (antes, o Godot as descarta).
        lines.append(f'[node name="Conversa" type="Area2D" parent="Personagens/{nome}"]')
        pv = PORTA_VOZ.get((room["id"], nome))
        lines.append(f'script = ExtResource("{"portavoz" if pv else "int"}")')
        lines.append(f"speaker = {tscn_str(nome)}")
        if pv:
            lines.append(f'destino = "{caminho(pv[0])}"')
            lines.append(f'entrada = &"{pv[1]}"')
        else:
            lines.append("lines = PackedStringArray(" + ", ".join(tscn_str(t) for t in falas) + ")")

    if inims:
        lines.append("")
        lines.append('[node name="Inimigos" type="Node2D" parent="."]')
    contagem: dict[str, int] = {}
    for tid, frac, nivel in inims:
        contagem[tid] = contagem.get(tid, 0) + 1
        nome = f"{tid}_{contagem[tid]:02d}"
        manifesto, vida, dano, visao = TIPOS_INIMIGO[tid]
        x = round(room["w"] * frac)
        y, x0, x1 = sup_em(room, x, nivel)
        if tid in CHEFES:
            # O chefe traz os próprios números (vardan_ia.tscn / VardanAI).
            lines.append("")
            lines.append(f'[node name="{nome}" parent="Inimigos" instance=ExtResource("chefe_{tid}")]')
            lines.append(f"position = Vector2({fmt(x)}, {fmt(y)})")
            continue
        lines.append("")
        lines.append(f'[node name="{nome}" parent="Inimigos" instance=ExtResource("ini")]')
        lines.append(f"position = Vector2({fmt(x)}, {fmt(y)})")
        lines.append(f"patrol_left = {fmt(max(x0 + 24, x - PATRULHA))}")
        lines.append(f"patrol_right = {fmt(min(x1 - 24, x + PATRULHA))}")
        lines.append(f"max_health = {vida}.0")
        lines.append(f"attack_damage = {dano}.0")
        lines.append(f"sight_range = {visao}.0")
        if manifesto != "reanimado":
            lines.append("")
            lines.append(f'[node name="Sprite" parent="Inimigos/{nome}" index="0"]')
            lines.append(f'manifest_path = "res://data/animations/{manifesto}.json"')

    for t in chefes:
        _, durante, ate_vitoria, revela = CHEFES[t]
        npath = lambda ns: "Array[NodePath]([" + ", ".join(f'NodePath("../{n}")' for n in ns) + "])"
        lines.append("")
        lines.append(f'[node name="Arena_{t}" type="Node2D" parent="."]')
        lines.append('script = ExtResource("arena")')
        lines.append(f'boss_path = NodePath("../Inimigos/{t}_01")')
        lines.append(f"seal_during_fight = {npath(durante)}")
        lines.append(f"locked_until_victory = {npath(ate_vitoria)}")
        lines.append(f"revealed_on_victory = {npath(revela)}")
        lines.append(f'object_id = &"prologo/{room["id"]}/{t}"')

    corda = CORDAS.get(room["id"])
    if corda:
        cx, ytop, ype = corda
        lines.append("")
        lines.append('[node name="Corda" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt(cx)}, {fmt(ytop)})")
        lines.append('script = ExtResource("ladder")')
        lines.append(f"height = {fmt(ype - ytop)}")
        lines.append('segment = ExtResource("corda_tex")')
        lines.append("segment_width = 8")
    chave = CHAVES.get(room["id"])
    if chave:
        lines.append("")
        lines.append('[node name="ChaveDaPonte" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt(chave['x'])}, {fmt(chao_em(room, chave['x']))})")
        lines.append('script = ExtResource("chave")')
        lines.append(f'marco = &"{chave["marco"]}"')
        lines.append(f'boss_object_id = &"{chave["boss"]}"')
        lines.append(f'arena = NodePath("../{chave["arena"]}")')
        lines.append('textura = ExtResource("chave_tex")')
        lines.append('luz = ExtResource("chave_luz")')

    if room["id"] in ENCONTROS and inims:
        nomes = [n for n in nomes_inimigos(room["id"]) if not n.startswith("B")]
        lines.append("")
        lines.append('[node name="EncontrosEstrada" type="Node" parent="."]')
        lines.append('script = ExtResource("encontros")')
        lines.append(f'sala = "{room["id"]}"')
        lines.append("inimigos = Array[NodePath]([" + ", ".join(f'NodePath("../Inimigos/{n}")' for n in nomes) + "])")
    bl = BLOQUEIOS.get(room["id"])
    if bl:
        lines.append("")
        lines.append('[node name="Bloqueio" type="Node2D" parent="."]')
        lines.append(f"position = Vector2({fmt(room['w'] - 24)}, 0)")
        lines.append('script = ExtResource("bloqueio")')
        lines.append(f'marco = &"{bl["marco"]}"')
        lines.append(f'passagem = NodePath("../{bl["passagem"]}")')
        lines.append(f"tamanho = Vector2(8, {fmt(room['h'])})")
        lines.append(f"aviso = {tscn_str(bl['aviso'])}")
        if "marco_alt" in bl:
            lines.append(f'marco_alt = &"{bl["marco_alt"]}"')
            lines.append(f"aviso_alt = {tscn_str(bl['aviso_alt'])}")
    somem = SOMEM_COM_COMBOIO.get(room["id"])
    if somem:
        lines.append("")
        lines.append('[node name="ComboioParte" type="Node" parent="."]')
        lines.append('script = ExtResource("vispm")')
        lines.append('marco = &"comboio_partiu"')
        lines.append("alvos = Array[NodePath]([" + ", ".join(f'NodePath("../{n}")' for n in somem) + "])")

    lines.append("")
    lines.append('[node name="SalaHUD" type="CanvasLayer" parent="."]')
    lines.append('script = ExtResource("sala")')
    lines.append(f'room_id = "{room["id"]}"')
    lines.append("")
    lines.append('[node name="Niketas" parent="." instance=ExtResource("nik")]')
    lines.append(f"position = Vector2({fmt(room['spawn_x'])}, {fmt(room['piso'])})")
    if arte and arte.frente:
        lines.extend(arte.frente)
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
    obrig = sorted(f"{sid}/{n}" for sid in ENCONTROS for n in nomes_inimigos(sid))
    gd = (ROOT / "scripts/level/encontros_estrada.gd").read_text(encoding="utf-8")
    import re
    lista = sorted(re.findall(r'"(V\d\d/E\d\d_\d\d)"', gd.split("const OBRIGATORIOS", 1)[1].split("\n", 1)[0]))
    if obrig != lista:
        raise SystemExit(f"encontros_estrada.gd OBRIGATORIOS {lista} não bate com INIMIGOS {obrig}")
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
