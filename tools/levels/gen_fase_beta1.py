#!/usr/bin/env python3
"""Gera scenes/environments/fase_beta1.tscn (Fase Beta 1: O Cais e a Muralha).

Fonte editável da cena. O mapa está em contexto/level_design/LEVEL_DESIGN_BETA1.md.
Coordenadas em pixels do mundo: chão do cais y = 288; muralha y = -72;
cisterna y = 648. Cada tela tem 640 px de largura.

    python3 tools/levels/gen_fase_beta1.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "scenes/environments/fase_beta1.tscn"

# id -> (tipo, caminho)
EXT = [
    ("sb", "Script", "res://scripts/level/stone_block.gd"),
    ("lad", "Script", "res://scripts/level/ladder.gd"),
    ("kz", "Script", "res://scripts/level/kill_zone.gd"),
    ("int", "Script", "res://scripts/level/interactable.gd"),
    ("cam", "Script", "res://scripts/camera/follow_camera.gd"),
    ("freecam", "Script", "res://scripts/camera/showcase_camera.gd"),
    ("hud", "Script", "res://scripts/ui/game_hud.gd"),
    ("dbg", "Script", "res://scripts/debug/debug_tools.gd"),
    ("ovl", "Script", "res://scripts/debug/collision_overlay.gd"),
    ("touch", "Script", "res://scripts/ui/touch_controls.gd"),
    ("gate", "Script", "res://scripts/level/locked_gate.gd"),
    ("pick", "Script", "res://scripts/level/item_pickup.gd"),
    ("back", "Script", "res://scripts/level/backdrop_rect.gd"),
    ("fase", "Script", "res://scripts/level/fase_beta1.gd"),
    ("inv", "Script", "res://scripts/items/inventory.gd"),
    ("rea", "PackedScene", "res://scenes/enemies/reanimado_ia.tscn"),
    ("eir", "PackedScene", "res://scenes/characters/eirene.tscn"),
    ("ans", "PackedScene", "res://scenes/characters/anselmo.tscn"),
    ("the", "PackedScene", "res://scenes/characters/theodoros.tscn"),
    ("nik", "PackedScene", "res://scenes/player/niketas_jogador.tscn"),
    ("ceu", "Texture2D", "res://assets/environment/cais_jogavel/ceu_mar.png"),
    ("ora", "Texture2D", "res://assets/environment/cais_jogavel/oratorio.png"),
    ("pilar", "Texture2D", "res://assets/environment/cais_jogavel/pilar.png"),
    ("chave", "Resource", "res://data/items/chave_poterna.tres"),
    ("ramo", "Resource", "res://data/items/ramo_arruda.tres"),
    ("pao", "Resource", "res://data/items/pao_cevada.tres"),
    ("lasca", "Resource", "res://data/items/lasca_gargano.tres"),
]

NAMES = {}  # id -> ext_resource id string usado no tscn


def ext_id(key: str) -> str:
    return NAMES[key]


def v2(x: float, y: float) -> str:
    return f"Vector2({x:g}, {y:g})"


def v2i(x: int, y: int) -> str:
    return f"Vector2i({x}, {y})"


def build() -> str:
    lines: list[str] = []
    sub_shapes: list[str] = []

    # Ids numerados para as ext_resource.
    for i, (key, typ, path) in enumerate(EXT, start=1):
        NAMES[key] = f"{i}_{key}"

    def node(name: str, typ: str, parent: str | None = None, instance: str | None = None) -> None:
        head = f'[node name="{name}"'
        if instance:
            head += f' parent="{parent}" instance=ExtResource("{instance}")]'
        elif parent is None:
            head += f' type="{typ}"]'
        else:
            head += f' type="{typ}" parent="{parent}"]'
        lines.append("")
        lines.append(head)

    def prop(k: str, v: str) -> None:
        lines.append(f"{k} = {v}")

    def ref(key: str) -> str:
        return f'ExtResource("{ext_id(key)}")'

    # ---- raiz -------------------------------------------------------------
    node("FaseBeta1", "Node2D")
    prop("script", ref("fase"))
    prop("player_path", 'NodePath("Niketas")')

    # ---- fundo (parallax igual ao cais jogável, repetido até 3840 px) -----
    node("Fundo", "Parallax2D", ".")
    prop("scroll_scale", "Vector2(0.4, 1)")
    prop("repeat_size", "Vector2(640, 0)")
    prop("repeat_times", "6")
    node("CeuMar", "Sprite2D", "Fundo")
    prop("texture", ref("ceu"))
    prop("centered", "false")

    # céu alto: continua a cor do topo do céu do cais acima da altura dele
    node("CeuAlto", "Node2D", ".")
    prop("script", ref("back"))
    prop("rect", "Rect2(0, -200, 3840, 200)")
    prop("color", "Color(0.2039, 0.1961, 0.3294, 1)")

    node("FundoCisterna", "Node2D", ".")
    prop("script", ref("back"))
    prop("rect", "Rect2(0, 408, 2560, 312)")
    prop("color", "Color(0.1098, 0.0902, 0.1569, 1)")
    # pilares ao fundo da cisterna, escurecidos
    node("PilaresCisterna", "Node2D", ".")
    prop("modulate", "Color(0.55, 0.5, 0.65, 1)")
    for i, px in enumerate(range(160, 2560, 320)):
        node(f"Pilar{i}", "Sprite2D", "PilaresCisterna")
        prop("position", v2(px, 358))
        prop("texture", ref("pilar"))
        prop("centered", "false")

    # ---- cenário: blocos de cantaria ---------------------------------------
    # (nome, x, y, w, h, opções)
    blocks = [
        ("ParedeOeste", -32, -200, 32, 1000, {}),
        ("ParedeLeste", 3840, -200, 32, 1000, {}),
        ("FundoMundo", -32, 720, 3904, 40, {}),
        # superfície
        ("ChaoOeste", 0, 288, 1000, 72, {}),
        ("ChaoBaseDegraus", 1060, 288, 340, 72, {}),
        ("ChaoLeste", 1600, 288, 320, 72, {}),
        ("ChaoH", 1920, 288, 520, 72, {}),
        ("ChaoHBorda", 2510, 288, 50, 72, {}),
        ("Degrau1", 720, 272, 80, 88, {}),
        ("Degrau2", 800, 256, 60, 104, {}),
        ("Degrau3", 860, 240, 80, 120, {}),
        ("PlataformaSuspensa", 1440, 248, 60, 14, {"one_way": "true"}),
        # muralha
        ("PasarelaEscada", 1990, -72, 120, 14, {"one_way": "true"}),
        ("Passarela", 2110, -72, 1730, 14, {}),
        ("MuralhaCastrum", 2560, -58, 1280, 778, {"top_row": "false"}),
        # teto da cisterna (rocha entre o cais e a cisterna)
        ("TetoCisternaA", 0, 360, 1000, 48, {"top_row": "false"}),
        ("TetoCisternaB", 1060, 360, 1390, 48, {"top_row": "false"}),
        ("TetoCisternaC", 2500, 360, 60, 48, {"top_row": "false"}),
        ("TetoPassagemBaixa", 1280, 360, 640, 244, {"top_row": "false", "in_front": "true"}),
        # cisterna
        ("PisoCisternaOeste", 620, 648, 1300, 72, {}),
        ("PisoCisternaLeste", 1920, 648, 640, 72, {}),
        ("BlocoAltoRelicario", 0, 576, 620, 144, {}),
        ("PedestalChave", 692, 632, 24, 16, {}),
    ]
    node("Cenario", "Node2D", ".")
    for name, x, y, w, h, opts in blocks:
        node(name, "StaticBody2D", "Cenario")
        prop("position", v2(x, y))
        prop("script", ref("sb"))
        prop("size", v2i(w, h))
        for k, v in opts.items():
            prop(k, v)

    # ---- escadas ------------------------------------------------------------
    node("Escadas", "Node2D", ".")
    for name, x, y, h in [
        ("EscadaMuralha", 2040, -72, 360),   # H -> passarela
        ("EscadaCisterna", 2475, 288, 360),  # H -> entrada da cisterna
        ("EscadaPoco", 1030, 288, 360),      # sala da chave -> superfície (atalho)
    ]:
        node(name, "Area2D", "Escadas")
        prop("position", v2(x, y))
        prop("script", ref("lad"))
        prop("height", str(h))

    # ---- oratórios (pontos de descanso) -------------------------------------
    node("Oratorios", "Node2D", ".")
    for name, x, floor_y in [
        ("OratorioH", 2330, 288),
        ("OratorioMuralha", 2700, -72),
        ("OratorioCisterna", 1160, 648),
    ]:
        node(name, "Sprite2D", "Oratorios")
        prop("position", v2(x, floor_y - 96))
        prop("texture", ref("ora"))
        prop("centered", "false")
        node("Descanso", "Area2D", f"Oratorios/{name}")
        prop("position", v2(28, 96))
        prop("script", ref("int"))
        prop("kind", "1")
        prop("prompt", '"Ajoelhar e rezar"')
        prop("reach", "Vector2(48, 64)")

    # ---- abismo no vão de S3 ---------------------------------------------------
    sub_shapes.append('[sub_resource type="RectangleShape2D" id="Shape_abismo"]\nsize = Vector2(200, 100)')
    node("Abismo", "Area2D", ".")
    prop("position", v2(1500, 330))
    prop("script", ref("kz"))
    prop("respawn_point", 'NodePath("../RetornoAbismo")')
    node("Forma", "CollisionShape2D", "Abismo")
    prop("shape", 'SubResource("Shape_abismo")')
    node("RetornoAbismo", "Marker2D", ".")
    prop("position", v2(1340, 288))

    # ---- portão da poterna --------------------------------------------------
    node("PortaoPoterna", "StaticBody2D", ".")
    prop("position", v2(3200, -72))
    prop("script", ref("gate"))
    prop("required_item", ref("chave"))
    prop("size", v2(20, 120))
    prop("locked_text", '"Trancado. A chave da poterna ficou na cisterna."')
    prop("open_text", '"A poterna da muralha se abre."')

    # ---- itens -----------------------------------------------------------------
    node("Itens", "Node2D", ".")
    for name, x, y, key, amt in [
        ("PaoDeCevada", 900, 228, "pao", 1),
        ("RamoMuralha", 2060, -84, "ramo", 1),
        ("RamoCisterna", 2150, 630, "ramo", 1),
        ("ChaveDaPoterna", 704, 616, "chave", 1),
        ("LascaGargano", 60, 560, "lasca", 1),
    ]:
        node(name, "Area2D", "Itens")
        prop("position", v2(x, y))
        prop("script", ref("pick"))
        prop("item", ref(key))
        prop("amount", str(amt))

    # ---- personagens ---------------------------------------------------------
    node("Aliados", "Node2D", ".")
    node("Eirene", "Node2D", "Aliados", instance=NAMES.get("eir", "eir"))
    prop("position", v2(170, 288))
    node("Conversa", "Area2D", "Aliados/Eirene")
    prop("script", ref("int"))
    prop("speaker", '"Eirene"')
    prop("lines", 'PackedStringArray("Os sinos de São Miguel calaram ontem à noite.", "Dizem que os mortos do naufrágio voltaram a andar pelo cais, ainda de armadura.", "O oratório do cais guarda a luz. Ajoelha-te quando precisares.")')
    node("Anselmo", "Node2D", "Aliados", instance=NAMES.get("ans", "ans"))
    prop("position", v2(500, 288))
    prop("facing_right", "false")
    node("Conversa", "Area2D", "Aliados/Anselmo")
    prop("script", ref("int"))
    prop("speaker", '"Anselmo"')
    prop("lines", 'PackedStringArray("Anoto tudo neste códice: o dia, a maré, os nomes dos que caíram.", "A poterna da muralha só abre com a chave de ferro. Alguém a levou para a cisterna.")')
    node("Theodoros", "Node2D", "Aliados", instance=NAMES.get("the", "the"))
    prop("position", v2(2220, 288))
    node("Conversa", "Area2D", "Aliados/Theodoros")
    prop("script", ref("int"))
    prop("speaker", '"Theodoros"')
    prop("lines", 'PackedStringArray("A poterna do castrum está trancada.", "A chave desceu com os mortos à cisterna. Vai, mas volta antes que a noite te alcance.")')
    prop("reach", "Vector2(28, 64)")

    # ---- inimigos (Devotanos usam o Reanimado com IA até o Devotano ter a sua) --
    node("Inimigos", "Node2D", ".")
    enemies = [
        # nome, x, y, patrulha esq, patrulha dir, vida, dano
        ("ReanimadoDegraus", 1120, 288, 1080, 1260, None, None),
        ("DevotanoPasseio1", 2200, -72, 2130, 2470, None, None),
        ("DevotanoPasseio2", 2380, -72, 2130, 2470, None, None),
        ("ReanimadoPasseio1", 2900, -72, 2830, 2990, None, None),
        ("ReanimadoPasseio2", 3100, -72, 3040, 3200, None, None),
        ("ReanimadoCisterna", 2000, 648, 1940, 2140, None, None),
        ("DevotanoCorredor", 1850, 648, 1700, 1900, None, None),
        ("DevotanoAltar", 800, 648, 740, 840, None, None),
        ("DevotanoPoco", 940, 648, 900, 990, None, None),
        ("GuardiaoPortao", 3620, -72, 3300, 3780, 120.0, 22.0),
    ]
    for name, x, y, pl, pr, hp, dmg in enemies:
        node(name, "CharacterBody2D", "Inimigos", instance=NAMES["rea"])
        prop("position", v2(x, y))
        prop("patrol_left", f"{pl:g}")
        prop("patrol_right", f"{pr:g}")
        if hp is not None:
            prop("max_health", f"{hp:g}")
            prop("attack_damage", f"{dmg:g}")

    # ---- jogador ------------------------------------------------------------
    node("Niketas", "CharacterBody2D", ".", instance=NAMES["nik"])
    prop("position", v2(80, 288))
    node("Inventory", "Node", "Niketas")
    prop("script", ref("inv"))

    # ---- câmeras, HUD, depuração e toque ----------------------------------------
    node("Camera", "Camera2D", ".")
    prop("script", ref("cam"))
    prop("target_path", 'NodePath("../Niketas")')
    prop("world_rect", "Rect2(0, -200, 3840, 920)")
    node("CameraLivre", "Camera2D", ".")
    prop("script", ref("freecam"))
    prop("world_size", "Vector2i(3840, 920)")
    prop("start_position", "Vector2(320, 180)")
    node("Colisoes", "Node2D", ".")
    prop("script", ref("ovl"))
    node("HUD", "CanvasLayer", ".")
    prop("script", ref("hud"))
    prop("player_path", 'NodePath("../Niketas")')
    node("Debug", "CanvasLayer", ".")
    prop("script", ref("dbg"))
    prop("player_path", 'NodePath("../Niketas")')
    prop("overlay_path", 'NodePath("../Colisoes")')
    prop("follow_camera_path", 'NodePath("../Camera")')
    prop("free_camera_path", 'NodePath("../CameraLivre")')
    node("TouchControls", "CanvasLayer", ".")
    prop("script", ref("touch"))
    prop("layout", "2")

    # ---- cabeçalho ------------------------------------------------------------
    ext_lines = []
    for key, typ, path in EXT:
        ext_lines.append(f'[ext_resource type="{typ}" path="{path}" id="{ext_id(key)}"]')
    n_sub = len(sub_shapes)
    load_steps = len(EXT) + n_sub + 1
    head = [
        f"[gd_scene load_steps={load_steps} format=3]",
        "",
        *ext_lines,
        "",
        *sub_shapes,
    ]
    return "\n".join(head) + "\n" + "\n".join(lines).lstrip("\n") + "\n"


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"gerado: {OUT}")
