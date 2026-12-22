"""Arte das catacumbas (salas D01–D08 do Prólogo), kit A06.

Peças de tools/environment/catacumbas_a06.py (cores de tools/lib/palette.py). Uma função
genérica veste qualquer sala D a partir da colisão do graybox (piso, blocos, degraus,
patamares, buracos, saídas, paredes fechadas); cada sala só acrescenta faixas de parede e
props. D01 e D02 definem o kit; D03–D08 repetem o padrão. A D08 (arena) tem só a casca de
arte; o guardião B01 continua provisório.

Ligado ao gen_prologo_graybox.py por `instala(globals())`, que devolve as funções para o
dicionário ARTE. Fica num arquivo à parte para não disputar o gerador com as outras salas.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.palette import RAMPS, hex_to_rgb  # noqa: E402


def instala(g: dict) -> dict:
    """Recebe os globais do gerador (lidos na hora do uso: Arte, chao_em, ABERTURAS,
    POCO_PASSAGEM_Y; alguns são definidos depois do gancho)."""
    global _G_ref
    _G_ref = g
    return {"D01": arte_d01, "D02": arte_d02, "D03": arte_d03, "D04": arte_d04,
            "D05": arte_d05, "D06": arte_d06, "D07": arte_d07, "D08": arte_d08}


_G_ref: dict = {}


def Arte():
    return _G_ref["Arte"]()


def chao_em(room, x):
    return _G_ref["chao_em"](room, x)


def _cfg(nome):
    return _G_ref[nome]


CG = "res://assets/environment/chatgpt/D/"   # peças recortadas dos atlas do ChatGPT (tools/sprites/atlas_chatgpt)
A6 = "res://assets/environment/catacumbas_a06/"


def cor(h: str) -> str:
    """Color(...) do Godot a partir de uma cor da paleta."""
    r, g, b = hex_to_rgb(h)
    return f"Color({r / 255:.4f}, {g / 255:.4f}, {b / 255:.4f}, 1)"


# "Breu e vela" (escolha do dono): o CanvasModulate quase apaga a sala; as velas abrem poças
# âmbar; uma luz fraca e fria acompanha o Niketas para ele não sumir no escuro.
BREU = cor(RAMPS["cripta"][1])
COR_VELA = cor(RAMPS["fogo"][2])
COR_FRIA = cor(RAMPS["mar"][5])
COR_AURA = cor(RAMPS["cripta_fria"][6])
LUZ_VELA = dict(energia=1.5, escala=1.5)
LUZ_CANDELA = dict(energia=1.3, escala=1.25)
ALFA_FEIXE = "modulate = Color(1, 1, 1, 0.18)"
LUZ = 'material = ExtResource("luz")'      # mistura aditiva (luz_aditiva.tres)


def _degraus(plats: list) -> set:
    """Índices das plataformas que são degraus: estreitas (≤ 96) e encostadas numa vizinha
    32 px acima ou abaixo."""
    out = set()
    for i, (x, y, w, *_r) in enumerate(plats):
        if w > 96:
            continue
        for j, (x2, y2, w2, *_s) in enumerate(plats):
            if i != j and abs(y2 - y) == 32 and (abs(x2 - (x + w)) < 1 or abs(x - (x2 + w2)) < 1):
                out.add(i)
    return out


def arte_catacumba(room: dict, faixas=(), arcadas=(), colunas=(), props=(), velas=(), candelas=(),
                   correntes=(), feixes=(), extra=None, lajes=False, frias=(), luzes=()) -> Arte:
    """Veste uma sala D.
    faixas:   (peça, x0, x1, y0, y1) por cima da parede (nichos, ossos)
    arcadas:  (x, y_base) arcos cegos do fundo
    colunas:  (x, y_topo) colunas do chão até y_topo (D07)
    props:    (peça, x, y_base ou None = chão em x)
    velas:    (x, y_base ou None) três velas no chão, animadas, com luz
    candelas: (x, y) candela de parede (canto superior esquerdo), animada, com luz
    correntes:(x, y0, y1) corrente pendurada
    feixes:   (x, y0, y1) feixe de luz vindo de cima
    extra:    função (a, room) para peças próprias da sala, chamada antes dos props.
    frias:    (x, y, escala, energia) luz fria (superfície, fissura)
    luzes:    (x, y) luz de vela sem sprite (peças com a chama já desenhada)
    lajes:    True = todas as plataformas são lajes salientes (nada de escada de blocos; D03)."""
    a = Arte()
    sid, w, h, f = room["id"], room["w"], room["h"], room["piso"]
    sol_ = [s for s in room["solidos"] if s[1] >= 0 and 0 <= s[0] < w]
    plats = [s for s in sol_ if s[4]]
    blocos = [s for s in sol_ if not s[4] and s[1] < f]
    pisos = [s for s in sol_ if not s[4] and s[1] == f]
    furos = [p for p in room["passagens"] if p["nome"].startswith("PassagemPoco") and p["y"] == f + _cfg("POCO_PASSAGEM_Y")]
    subidas = [p for p in room["passagens"] if p["nome"].startswith("PassagemPoco") and p["y"] < f]
    abre_w = any(p["nome"] == "PassagemOeste" for p in room["passagens"])
    abre_e = any(p["nome"] == "PassagemLeste" for p in room["passagens"])
    rnd = random.Random(sid)

    a.exts += [("luz", "Material", A6 + "luz_aditiva.tres"),
               ("tremula", "Script", "res://scripts/level/flicker_light.gd"),
               ("seguir", "Script", "res://scripts/level/follow_node.gd")]
    tex_luz = a.tex(A6 + "luz_vela.png")
    a.node("Arte", "Node2D", ".")
    # Fundo: pedra úmida até o piso; faixas e arcos cegos por cima.
    a.sprite("Parede", A6 + "parede.png", 0, 0, region=(w, f))
    for i, (peca, x0, x1, y0, y1) in enumerate(faixas):
        a.sprite(f"Faixa{i}", A6 + peca, x0, y0, region=(x1 - x0, y1 - y0))
    for i, (x, yb) in enumerate(arcadas):
        a.sprite(f"Arcada{i}", A6 + "arcada_fundo.png", x, yb - 144)
    for i, (x, yt) in enumerate(colunas):
        a.sprite(f"Fuste{i}", A6 + "pilar.png", x, yt + 14, region=(24, f - 10 - yt - 14))
        a.sprite(f"Capitel{i}", A6 + "capitel.png", x - 6, yt)
        a.sprite(f"BaseColuna{i}", A6 + "base_coluna.png", x - 4, f - 10)
    # Teto de rocha, com as bocas das subidas (escura; com luz se vier da superfície).
    a.sprite("Teto", A6 + "teto.png", -rnd.randrange(128), 0, region=(w + 128, 40))
    for i, p in enumerate(subidas):
        luz = p["alvo"] == "M02"
        a.sprite(f"Boca{i}", A6 + ("abertura_luz.png" if luz else "abertura.png"), p["x"], 0)
    # Luzes: o breu (CanvasModulate), uma PointLight2D âmbar tremendo em cada vela e
    # candela, luzes frias fixas e a luz fraca que segue o Niketas.
    a.node("Breu", "CanvasModulate", ".", f"color = {BREU}")
    a.node("Luzes", "Node2D", ".")
    fontes = [(x + 8, (yb if yb is not None else chao_em(room, x)) - 12, LUZ_VELA) for x, yb in velas]
    fontes += [(x + 6, y + 4, LUZ_CANDELA) for x, y in candelas]
    fontes += [(x, y, LUZ_VELA) for x, y in luzes]
    for i, (cx, cy, cfg) in enumerate(fontes):
        a.lines += ["", f'[node name="Vela{i}" type="PointLight2D" parent="Luzes" groups=["dynamic_lights", "night_lights"]]',
                    f"position = Vector2({cx}, {cy})", f"color = {COR_VELA}", f"energy = {cfg['energia']}",
                    f'texture = ExtResource("{tex_luz}")', f"texture_scale = {cfg['escala']}",
                    'script = ExtResource("tremula")', f"base_energy = {cfg['energia']}"]
    for i, (x, y, esc, en) in enumerate(frias):
        a.lines += ["", f'[node name="Fria{i}" type="PointLight2D" parent="Luzes" groups=["dynamic_lights"]]',
                    f"position = Vector2({x}, {y})", f"color = {COR_FRIA}", f"energy = {en}",
                    f'texture = ExtResource("{tex_luz}")', f"texture_scale = {esc}"]
    a.node("LuzNiketas", "Node2D", "Luzes", 'script = ExtResource("seguir")',
           'target_path = NodePath("../../Niketas")', "offset = Vector2(0, -30)")
    a.node("Aura", "PointLight2D", "Luzes/LuzNiketas", f"color = {COR_AURA}", "energy = 0.55",
           f'texture = ExtResource("{tex_luz}")', "texture_scale = 2.5")
    for i, (x, y0, y1) in enumerate(feixes):
        a.sprite(f"Feixe{i}", A6 + "feixe.png", x, y0, region=(48, y1 - y0), extra=(ALFA_FEIXE, LUZ))
    if extra:
        extra(a, room)
    # Saídas: meio arco na borda aberta; pilastra nas paredes fechadas (e em volta das aberturas).
    for lado, aberto, xa, xp in (("W", abre_w, -48, 0), ("E", abre_e, w - 48, w - 24)):
        ab = _cfg('ABERTURAS').get((sid, lado))
        if aberto:
            base = ab[1] if ab else f
            a.sprite(f"Arco{lado}", A6 + "arco.png", xa, base - 120)
            if ab:
                a.sprite(f"Pilastra{lado}0", A6 + "pilastra.png", xp, 0, region=(24, base - 120))
                a.sprite(f"Pilastra{lado}1", A6 + "pilastra.png", xp, base, region=(24, h - base))
        else:
            a.sprite(f"Pilastra{lado}", A6 + "pilastra.png", xp, 0, region=(24, f))
    for i, (x, y0, y1) in enumerate(correntes):
        a.sprite(f"Corrente{i}", A6 + "corrente.png", x, y0, region=(6, y1 - y0))
    # Patamares (lajes com pilares quando apoiam no chão) e escadas de alvenaria.
    deg = set() if lajes else _degraus(plats)
    topos_solidos = [(s[1], s[0], s[0] + s[2]) for s in pisos + blocos]

    def apoio_solido(x: float, y: float):
        cand = [t for t, x0, x1 in topos_solidos if t > y and x0 <= x < x1]
        return min(cand) if cand else None

    for i, (x, y, pw, _ph, *_r) in enumerate(plats):
        if i in deg:
            fundo = apoio_solido(x + pw / 2, y)
            alt = min(72, fundo - y) if fundo is not None else 72
            a.sprite(f"Degrau{i}", A6 + "degrau.png", x, y, region=(pw, alt))
            continue
        if pw >= 112:
            for k, px in enumerate((x + 10, x + pw - 26)):
                pe = apoio_solido(px + 8, y)
                if pe is not None and pe - y <= 320:
                    a.sprite(f"Pilar{i}_{k}", A6 + "pilar_baixo.png", px, y + 10, region=(16, pe - y - 10))
        viz_e = x <= 0 or any(abs(o[0] + o[2] - x) < 1 and o[1] == y for o in plats)
        viz_d = x + pw >= w or any(abs(o[0] - (x + pw)) < 1 and o[1] == y for o in plats)
        x0 = x if viz_e else x + 6
        x1 = x + pw if viz_d else x + pw - 6
        a.sprite(f"Laje{i}", A6 + "plataforma.png", x0, y, region=(x1 - x0, 16))
        if not viz_e:
            a.sprite(f"LajeE{i}", A6 + "plataforma_e.png", x, y)
        if not viz_d:
            a.sprite(f"LajeD{i}", A6 + "plataforma_d.png", x + pw - 6, y)
    # Blocos sólidos acima do piso (D06) e o piso, com os buracos.
    for i, (x, y, bw, bh, *_r) in enumerate(blocos):
        a.sprite(f"BlocoCorpo{i}", A6 + "piso.png", x, y + 12, region=(bw, bh - 12))
        a.sprite(f"BlocoTopo{i}", A6 + "piso_topo.png", x, y, region=(bw, 12))
    for i, (x, y, pw, ph, *_r) in enumerate(pisos):
        a.sprite(f"PisoCorpo{i}", A6 + "piso.png", x, y + 12, region=(pw, h - y - 12))
        a.sprite(f"PisoTopo{i}", A6 + "piso_topo.png", x, y, region=(pw, 12))
    for i, p in enumerate(furos):
        a.sprite(f"Buraco{i}", A6 + "buraco.png", p["x"], f, region=(64, h - f))
    # Props, velas e candelas.
    for i, (peca, x, yb) in enumerate(props):
        a.no_chao(f"Prop{i}_{peca.removesuffix('.png')}", A6 + peca, x, yb if yb is not None else chao_em(room, x))
    a.node("Chamas", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 8.0")
    for i, (x, yb) in enumerate(velas):
        y = (yb if yb is not None else chao_em(room, x)) - 14
        a.sprite(f"Vela{i}", A6 + "vela.png", x, y, "Arte/Chamas",
                 extra=("hframes = 4", f"metadata/frame_offset = {rnd.randrange(4)}"))
    for i, (x, y) in enumerate(candelas):
        a.sprite(f"Candela{i}", A6 + "candela.png", x, y, "Arte/Chamas",
                 extra=("hframes = 4", f"metadata/frame_offset = {rnd.randrange(4)}"))
    return a


def arte_d01(room: dict) -> Arte:
    """Vestíbulo. Entrada pelo alto (boca com a luz da superfície e o feixe até o patamar),
    escada de alvenaria até o patamar, portão do atalho fechado junto à chegada de D08 (x 480),
    descanso com nicho e velas a 32%, arco da saída leste para a D02."""
    f = room["piso"]

    def extra(a, r):
        a.sprite("PortaoAtalho", A6 + "portao_atalho.png", 504, f - 96)
        a.sprite("NichoDescanso", A6 + "nicho.png", 186, f - 48)
    return arte_catacumba(
        room, extra=extra,
        faixas=[("nichos.png", 24, 616, 152, 264)],
        arcadas=[(392, f - 200)],
        feixes=[(328, 34, f - 192)],
        frias=[(352, 40, 2.5, 1.1), (352, f - 230, 2.0, 0.7)],
        correntes=[(368, 34, f - 196)],
        props=[("cranios.png", 432, f - 192), ("ossario.png", 40, None)],
        velas=[(198, f - 6), (590, None), (300, f - 192)],
        candelas=[(60, f - 120), (470, f - 70)],
    )


def arte_d02(room: dict) -> Arte:
    """Cripta. Parede de lóculos de ponta a ponta, dois patamares de laje, ossário e velas;
    o buraco para a D03 a 75% (ponto de revelação) com velas de aviso dos dois lados."""
    f, w = room["piso"], room["w"]

    def extra(a, r):
        # Lóculos recortados do atlas do ChatGPT (sarcófago, laje rachada, duplo), um a cada 128 px.
        ciclo = ("nicho_sarcofago", "nicho_sarcofago_duplo", "nicho_laje_rachada", "nicho_sarcofago_duplo")
        for i, x in enumerate(range(8, w - 24 - 114, 128)):
            a.sprite(f"NichoCG{i}", CG + ciclo[i % 4] + ".png", x, f - 88 - 121)
    return arte_catacumba(
        room, extra=extra,
        props=[("cranios.png", 520, f - 64), ("ossario.png", 720, None), ("cranios.png", 1150, None)],
        velas=[(60, None), (580, f - 64), (900, None), (1060, None), (1220, None)],
        candelas=[(300, f - 150), (680, f - 150), (1120, f - 150)],
        correntes=[(820, 34, 120), (1000, 34, 90)],
    )


def arte_d03(room: dict) -> Arte:
    """Poço. Escada de alvenaria em ziguezague descendo o poço, boca escura no alto (de onde se
    cai da D02, com a corrente até o 1º patamar), arco lateral para a D05 no 1º giro, candelas
    espaçadas pela altura. Pouca distração: só pedra, velas e alguns crânios."""
    f = room["piso"]
    # Velas em uma a cada quatro lajes do ziguezague (as poças de luz marcam a descida).
    lajes = sorted((s for s in room["solidos"] if s[4] and s[2] == 96), key=lambda s: s[1])
    nas_lajes = [(x + 40, y) for x, y, *_r in lajes[2::4]]
    return arte_catacumba(
        room, lajes=True,
        correntes=[(60, 34, 188)],
        props=[("cranios.png", 560, 352), ("ossario.png", 470, None)],
        velas=[(40, None), (560, 352)] + nas_lajes,
        candelas=[(24 + 12, 300), (590, 520), (30, 700), (590, 900)],
    )


def arte_d04(room: dict) -> Arte:
    """Ossuário. Parede de ossos na faixa de baixo e arcos cegos com galerias recuadas em cima;
    montes de ossos no chão e nos patamares; arco da saída oeste para a D06."""
    f, w = room["piso"], room["w"]
    return arte_catacumba(
        room,
        faixas=[("ossos.png", 0, w - 24, f - 112, f)],
        arcadas=[(x, f - 120) for x in (120, 376, 632, 888, 1144 - 24)],
        props=[("ossario.png", 520, None), ("ossario.png", 820, None), ("cranios.png", 1100, f - 128),
               ("cranios.png", 480, f - 128), ("ossario.png", 1180, None)],
        velas=[(150, None), (700, None), (1060, f - 128), (1230, None)],
        candelas=[(250, f - 180), (760, f - 200), (1240, f - 180)],
        correntes=[(600, 34, 220), (980, 34, 170)],
    )


def arte_d05(room: dict) -> Arte:
    """Fosso lateral (ramal opcional). Racha na parede com luz fria, o esconderijo a 78% e uma
    vela de indício na entrada; o resto no escuro."""
    f = room["piso"]

    def extra(a, r):
        a.sprite("Fissura", A6 + "fissura.png", 520, f - 150)
        a.sprite("Nicho", A6 + "nicho.png", 300, f - 128 - 60)
    return arte_catacumba(
        room, extra=extra,
        faixas=[("nichos.png", 0, 616, 200, 312)],
        props=[("deposito.png", 480, None), ("cranios.png", 304, f - 128 - 12)],
        frias=[(530, f - 110, 0.9, 0.6)],
        velas=[(60, None), (312, f - 128 - 12)],
    )


def arte_d06(room: dict) -> Arte:
    """Celas. Vãos de cela (grade ou porta chapeada) ao longo do fundo, argolas e correntes,
    trapos e palha; os dois blocos do graybox viram blocos de alvenaria."""
    f = room["piso"]

    def extra(a, r):
        for i, (x, porta) in enumerate(((80, False), (208, True), (336, False), (560, True),
                                         (832, False), (1136, True))):
            a.sprite(f"Cela{i}", CG + ("porta_cela.png" if porta else "grade_cela.png"), x, f - 105)
        for i, x in enumerate((176, 300, 650, 940, 1110)):
            a.sprite(f"Argola{i}", A6 + "argola.png", x, f - 60)
        for i, x in enumerate((150, 760, 960)):
            a.sprite(f"Trapo{i}", A6 + "trapo.png", x, f - 96)
    return arte_catacumba(
        room, extra=extra,
        props=[("palha.png", 88, None), ("palha.png", 840, None), ("ossario.png", 620, None)],
        velas=[(530, f - 32), (1100, None)],
        candelas=[(420, f - 150), (720, f - 150), (1000, f - 150)],
        correntes=[(270, 34, 140), (480, 34, 110), (900, 34, 160)],
    )


def arte_d07(room: dict) -> Arte:
    """Câmara ritual. Salão alto com colunas, panos rituais (símbolo fictício dos almanasianos)
    entre elas, a mesa ritual com manuscritos e velas a 62% (sob o patamar de observação)."""
    f = room["piso"]
    return arte_catacumba(
        room,
        colunas=[(x, 120) for x in (112, 432, 944, 1168)],
        arcadas=[(208, f - 40), (1040, f - 40)],
        faixas=[],
        props=[("ossario.png", 180, None)],
        luzes=[(750, f - 80), (844, f - 80)],
        velas=[(700, None), (900, None), (40, None),
               (600, f - 192), (870, f - 192), (1150, None)],
        candelas=[(140, 300), (460, 300), (972, 300), (1196, 300), (420, f - 130)],
        correntes=[(640, 34, 230), (800, 34, 260)],
        extra=lambda a, r: ([a.sprite(f"Estandarte{i}", A6 + "estandarte.png", x, 160)
                             for i, x in enumerate((240, 620, 1060))]
                            + [a.sprite("AltarCG", CG + "altar_ritual.png", 730, f - 94)]),
    )


def arte_d08(room: dict) -> Arte:
    """Arena. Referência e peças: atlas do ChatGPT (referencias/chatgpt/D/D01-D08_atlas.png, recortado por
    tools/sprites/atlas_chatgpt). Salão largo de pé-direito alto, quatro colunas e arcos cegos do kit, portal
    grande na ponta oeste, estandartes rituais entre as colunas e candelabros de chão que acendem a arena.
    A subida de D07 chega por baixo à esquerda; a plataforma alta à direita leva ao atalho D01."""
    f = room["piso"]
    cand = (296, 520, 744)

    def extra(a, r):
        a.sprite("PortalCG", CG + "portal_grande.png", 8, f - 116)
        for i, x in enumerate((240, 464, 688)):
            a.sprite(f"EstandarteCG{i}", CG + "estandarte.png", x, f - 330)
        for i, x in enumerate(cand):
            a.sprite(f"CandelabroCG{i}", CG + "candelabro.png", x, f - 122)
    return arte_catacumba(
        room, extra=extra,
        colunas=[(x, f - 300) for x in (176, 400, 624, 848)],
        arcadas=[(1136, f - 40)],
        luzes=[(x + 22, f - 100) for x in cand] + [(x, f - 70) for x in (150, 380)],
        velas=[(1210, f - 192), (1232, f - 192)],
        candelas=[(x, f - 190) for x in (146, 370, 594, 818, 1000)],
        correntes=[(300, 34, 200), (950, 34, 160)],
    )
