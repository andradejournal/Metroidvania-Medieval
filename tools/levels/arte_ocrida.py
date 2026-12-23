"""Arte de Ócrida (salas O01–O03 do Prólogo). Pesquisa e lista de peças: contexto/arte/ARTE_OCRIDA.md.

Peças novas em tools/sprites/elenco_v3/ocrida_o01.js (cores do cais V3), mais reuso da P03,
da P04, do cais V3 e do céu/lago da H03. A colisão continua a do graybox.

Ligado ao gen_prologo_graybox.py por `instala(globals())`, como arte_catacumbas.py: fica num
arquivo à parte para não disputar o gerador com as outras salas.
"""

_G: dict = {}


def _tam(png: str) -> tuple:
    return _G["png_size"](png)


def instala(g: dict) -> dict:
    global _G
    _G = g
    return {"O01": arte_o01, "O02": arte_o02, "O03": arte_o03}


O1 = "res://assets/environment/ocrida_o01/"
O2 = "res://assets/environment/ocrida_o02/"
O3 = "res://assets/environment/ocrida_o03/"
BG = "res://assets/backgrounds/"   # fundos de parallax
VV = "res://assets/environment/vale_v/"
CGO = "res://assets/environment/chatgpt/O/"   # peças do atlas do ChatGPT (tools/sprites/atlas_chatgpt)


def fundo_ocrida(a, f: float) -> None:
    """Céu e lago de Ócrida (fundo_ocrida.png, sem as cúpulas de Dirráquio do ceu_mar), na mesma
    montagem do fundo_lago da H03: parallax 0.4, descido f - 288, faixa de cima na cor do topo."""
    dy = f - 288
    a.node("Fundo", "Parallax2D", ".", "scroll_scale = Vector2(0.4, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.node("CeuTopo", "ColorRect", "Fundo", "offset_right = 640.0", f"offset_bottom = {_G['fmt'](dy)}.0",
           "color = Color(0.203922, 0.196078, 0.329412, 1)")
    a.sprite("CeuLago", BG + "ocrida/fundo_ocrida.png", 0, dy, "Fundo")


def arte_o01(room: dict):
    """Portão urbano. A oeste, a face de dentro da muralha com a torre do portão (o jogador
    chega pelo arco, vindo da H03) e a escadaria pública dos degraus do graybox (64..448),
    que sobe até a porta da escada da muralha. A guarita fica ao pé da escadaria (guarda a
    32%B). A leste, a rua em nível com o casario de Ócrida na colina e o lago; no fim, o
    pórtico do pátio (O02) começa com dois vãos da arcada de Ócrida (ocrida_o02.js)."""
    g = _G
    a = g["Arte"]()
    P3, P4, V3, CJ, fmt = g["P3"], g["P4"], g["V3"], g["CJ"], g["fmt"]
    w, h, f = room["w"], room["h"], room["piso"]
    fundo_ocrida(a, f)
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Cidade", BG + "ocrida/casario_o01.png", 0, f - 220, "Casario")
    a.node("Arte", "Node2D", ".")
    # Muralha (x 0..480, 300 de altura) e a escadaria encostada nela.
    a.sprite("Muralha", O1 + "muralha_o01.png", 0, f - 300)
    a.sprite("Escadaria", O1 + "escadaria_o01.png", 64, f - 128)
    a.sprite("LanternaPortao", V3 + "lanterna_parede.png", 66, f - 96)
    a.sprite("LanternaPorta", V3 + "lanterna_parede.png", 424, f - 128 - 58)
    # Estandarte na torre do portão (8 quadros, 8 FPS).
    a.node("Estandartes", "Node2D", "Arte", 'script = ExtResource("ciclo")', "fps = 8.0")
    a.sprite("EstandarteTorre", P3 + "estandarte.png", 100, f - 300 + 92, "Arte/Estandartes",
             extra=("hframes = 8",))
    # Chão: calçamento e cantaria.
    a.sprite("RuaTopo", P4 + "calcada_topo.png", 0, f, region=(w, 14))
    a.sprite("RuaCorpo", CJ + "cantaria.png", 0, f + 14, region=(w, h - f - 14))
    # Guarita ao pé da escadaria; a rua com o movimento da cidade.
    a.no_chao("Guarita", O1 + "guarita.png", 470, f)
    props = [(V3 + "barril.png", 548), (V3 + "saco_graos.png", 572), (P3 + "banco.png", 700),
             (V3 + "anfora_tampada.png", 744), (V3 + "carroca_mao.png", 880), (V3 + "cesto_vazio.png", 940),
             (P3 + "fardos.png", 1030)]
    for i, (path, x) in enumerate(props):
        a.no_chao(f"Prop{i}_{path.rsplit('/', 1)[1][:-4]}", path, x, f)
    # Começo do pórtico do pátio (O02) junto à saída leste.
    AX0 = w - 2 * 96 - 14
    for i in range(2):
        a.sprite(f"Vao{i}", O2 + "arcada_vao_o02.png", AX0 + i * 96, f - 152)
    a.sprite("ArcadaFim", O2 + "arcada_fim_o02.png", AX0 + 192, f - 152)
    a.sprite("LanternaArcada", V3 + "lanterna_parede.png", AX0 + 96 - 6, f - 92)
    return a


def arte_o02(room: dict):
    """Pátio de Santa Sofia. A oeste, o pórtico (arcada da P03) continua o da O01, com um
    nicho e bancos. No meio, a fiale (fonte de ablução) sobre o bloco do graybox (448..576):
    o jogador pisa na borda da bacia. Ciprestes no pátio. A leste, o flanco sul da catedral
    com o portal aberto (luz de velas) junto à saída para a O03: o "acesso claro à igreja"."""
    g = _G
    a = g["Arte"]()
    P3, V3, CJ = g["P3"], g["V3"], g["CJ"]
    w, h, f = room["w"], room["h"], room["piso"]
    fundo_ocrida(a, f)
    a.node("Casario", "Parallax2D", ".", "scroll_scale = Vector2(0.7, 1)", "repeat_size = Vector2(640, 0)", "repeat_times = 3")
    a.sprite("Cidade", BG + "ocrida/casario_o01.png", 0, f - 220, "Casario")
    a.node("Arte", "Node2D", ".")
    # Pórtico: quatro vãos a partir da borda oeste e o pilar que fecha.
    NV = 4
    a.no_chao("Arcada", CGO + "arcada_4vaos.png", 0, f)
    a.sprite("ArcadaFim", O2 + "arcada_fim_o02.png", NV * 96, f - 152)
    a.sprite("Nicho", P3 + "nicho.png", 2 * 96 + 55 - 21, f - 5 - 48)
    a.no_chao("Banco0", P3 + "banco.png", 36, f)
    a.no_chao("Banco1", P3 + "banco.png", 3 * 96 + 36, f)
    for i in (1, 3):
        a.sprite(f"LanternaPortico{i}", V3 + "lanterna_parede.png", i * 96 - 6, f - 92)
    # Catedral (x 880..1280) e a lanterna junto ao portal.
    a.sprite("Catedral", O2 + "fachada_o02.png", w - 400, f - 280)
    a.sprite("LanternaPortal", V3 + "lanterna_parede.png", w - 400 + 296, f - 96)
    # Chão: lajeado e cantaria.
    a.sprite("Lajes", P3 + "lajes_topo.png", 0, f, region=(w, 14))
    a.sprite("ChaoCorpo", CJ + "cantaria.png", 0, f + 14, region=(w, h - f - 14))
    # Fonte sobre o bloco do graybox: sol(448, f - 32, 128, 32).
    a.sprite("FialeBase", g["CJ"] + "cantaria.png", 448, f - 32, region=(128, 32))
    a.no_chao("Fiale", O2 + "fiale_o02.png", 448 + 64 - round(_tam(O2 + "fiale_o02.png")[0] / 2), f - 32)
    # Ciprestes e canteiros; banco junto à igreja.
    for i, x in enumerate((640, 730, 812)):
        a.no_chao(f"Cipreste{i}", CGO + "cipreste.png", x, f)
        a.no_chao(f"Flores{i}", VV + "flores.png", x + 22, f)
    a.no_chao("BancoIgreja", P3 + "banco.png", 1000, f)
    return a


def arte_o03(room: dict):
    """Santa Sofia por dentro, com a nave e o piso alinhados à geometria jogável.

    Os candelabros próximos à câmera têm parallax próprio. A sombra de contato
    acompanha o piso e as plataformas debaixo do jogador.
    """
    g = _G
    a = g["Arte"]()
    P3, CJ = g["P3"], g["CJ"]
    w, h, f = room["w"], room["h"], room["piso"]
    a.node("Arte", "Node2D", ".")
    a.sprite("Nave", BG + "ocrida/nave_o03.png", 0, 0)
    # Feixes da cúpula, descendo para leste (alfa baixo).
    for i, x in enumerate((470, 590, 700)):
        a.sprite(f"Feixe{i}", O3 + "feixe_o03.png", x, 250, extra=("modulate = Color(1, 1, 1, 0.1)",))
    # Templon, passadeira, candelabros, lustres e ícones já vêm pintados na nave do ChatGPT.
    # Descanso (16%B) sob a galeria oeste; ícones para veneração.
    a.no_chao("Oratorio", CJ + "oratorio.png", 196, f)
    a.no_chao("Banco", P3 + "banco.png", 250, f)
    a.exts.append(("sombra_chao", "Script", "res://scripts/level/sombra_chao.gd"))
    a.node("SombraJogador", "Polygon2D", ".",
           "visible = false",
           "polygon = PackedVector2Array(-14, 0, -11, -2, -5, -3, 5, -3, 11, -2, 14, 0, 11, 2, 5, 3, -5, 3, -11, 2)",
           'script = ExtResource("sombra_chao")')
    a.node("PrimeiroPlano", "Parallax2D", ".", "z_index = 1", "scroll_scale = Vector2(1.12, 1)")
    for nome, x in (("CandelabroOeste", 312), ("CandelabroLeste", 940)):
        a.no_chao(nome, O3 + "candelabro_frente.png", x, f + 28, "PrimeiroPlano")
    return a
