#!/usr/bin/env python3
"""Gera o graybox do Prólogo (Via Egnatia): P01–P04 e V01–V04.

Fonte editável das cenas em scenes/environments/prologo/ e do mapa
docs/level_design/prologo_graybox_mapa.svg. Geometria descartável: só
retângulos cinza, sem arte. Ver docs/Metroidvania_Medieval_Prologo_Level_Design.md
(seção 3). Coordenadas locais: origem no canto superior esquerdo, Y para baixo.

Regras desta versão:
- Tamanho de cada sala em módulos do documento (módulo = 640 x 384 px).
- Piso comum: o chão principal fica sempre a 64 px da base da sala, então as
  saídas W/E de salas vizinhas se encontram na mesma altura (alinhar pela base).
- Todo degrau e plataforma é validado contra o salto medido no M0
  (scripts/debug/m0_medicao_saltos.gd): desnível <= 0,7 A e vão <= 0,7 J.

    python3 tools/levels/gen_prologo_graybox.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "scenes/environments/prologo"
MAP_OUT = ROOT / "docs/level_design/prologo_graybox_mapa.svg"
GRAY = "Color(0.5, 0.5, 0.52, 1)"
GRAY_ONE_WAY = "Color(0.65, 0.65, 0.68, 1)"

MOD_W, MOD_H = 640, 384
PISO = 64          # distância do piso principal até a base da sala
# Medidas do M0 (docs/PROGRESS.md). Atualizar se a física mudar.
A_MEDIDO = 51.3
J_MEDIDO = 89.4
MAX_DESNIVEL = 0.7 * A_MEDIDO   # salto intermediário
MAX_VAO = 0.7 * J_MEDIDO


def sol(x, y, w, h, atravessavel=False):
    """Sólido ou plataforma atravessável por baixo (x, y, largura, altura)."""
    return (x, y, w, h, atravessavel)


def sala(sid, nome, mod_l, mod_a, extras, w_lado=True, e_lado=True, e_fechada=False):
    """Monta uma sala: teto, piso principal e peças extras, com saídas no piso.

    `e_fechada`: a saída leste existe no desenho, mas a sala vizinha ainda não
    foi construída, então uma parede fecha a borda (sem Passage).
    """
    w, h = mod_l * MOD_W, mod_a * MOD_H
    f = h - PISO
    solidos = [sol(0, -32, w, 32), sol(0, f, w, PISO)]  # teto e piso principal
    solidos += extras(w, h, f)
    if not w_lado:
        solidos.append(sol(-32, 0, 32, h))  # parede oeste fechada
    if e_fechada:
        solidos.append(sol(w, 0, 32, h))  # parede leste (M01 ainda não existe)
    saidas = []
    if w_lado:
        saidas.append(("W", 0, f - 32, "west"))
    if e_lado:
        saidas.append(("E", w, f - 32, "east"))
    return {"id": sid, "nome": nome, "w": w, "h": h, "piso": f,
            "solidos": solidos, "saidas": saidas, "e_fechada": e_fechada}


def degraus_sobe(x0, f, n, largura=96, passo=32):
    """n degraus atravessáveis subindo para a direita, cada um `passo` acima."""
    return [sol(x0 + i * largura, f - (i + 1) * passo, largura, 32, True) for i in range(n)]


def degraus_desce(x0, f, n, largura=96, passo=32):
    """n degraus atravessáveis descendo para a direita (n, n-1, ... 1)."""
    return [sol(x0 + i * largura, f - (n - i) * passo, largura, 32, True) for i in range(n)]


ROOMS = [
    # P01 Cais 2x1: início fechado a oeste; pequeno desnível (dock elevado).
    sala("P01", "Cais", 2, 1,
         lambda w, h, f: [sol(384, f - 24, 256, 24)], w_lado=False),
    # P02 Armazéns 2x2: piso B, degraus e mezanino U atravessável.
    sala("P02", "Armazens", 2, 2,
         lambda w, h, f: degraus_sobe(64, f, 3) + [sol(352, f - 128, 416, 32, True)]),
    # P03 Praça 2x1: espaço amplo e um patamar baixo.
    sala("P03", "Praca", 2, 1,
         lambda w, h, f: [sol(448, f - 32, 128, 32)]),
    # P04 Portão 1x2: subida curta até plataforma elevada opcional (sem o muro ainda).
    sala("P04", "Portao", 1, 2,
         lambda w, h, f: degraus_sobe(96, f, 3) + [sol(384, f - 128, 192, 32, True)]),
    # V01 Estrada 3x1: dois obstáculos baixos e trechos abertos (sem rampas ainda).
    sala("V01", "Estrada", 3, 1,
         lambda w, h, f: [sol(480, f - 24, 160, 24), sol(1280, f - 24, 192, 24)]),
    # V02 Ruínas baixas 2x2: corredor B e plataforma U com degraus na ponta leste.
    sala("V02", "Ruinas_baixas", 2, 2,
         lambda w, h, f: [sol(320, f - 32, 96, 32), sol(416, f - 128, 512, 32, True)]
         + degraus_desce(928, f, 3)),
    # V03 Ponte 3x2: tabuleiro B plano sobre o vale; camada L embaixo (piso) com pedras.
    sala("V03", "Ponte", 3, 2,
         lambda w, h, f: degraus_sobe(32, f, 3) + [sol(320, f - 128, 1280, 32)]
         + degraus_desce(1600, f, 3) + [sol(800, f - 32, 128, 32), sol(1056, f - 32, 128, 32)]),
    # V04 Ruínas da encosta 2x2: subida B/U e mirante interno.
    sala("V04", "Ruinas_elevadas", 2, 2,
         lambda w, h, f: degraus_sobe(64, f, 3)
         + [sol(352, f - 128, 320, 32, True), sol(672, f - 160, 96, 32, True),
            sol(768, f - 192, 224, 32, True)], e_fechada=True),
]


def caminho(room) -> str:
    return f"res://scenes/environments/prologo/{room['id']}_{room['nome'].lower()}.tscn"


def vizinhos(room):
    """(oeste, leste) na ordem do percurso; None onde não há sala ligada."""
    i = ROOMS.index(room)
    oeste = ROOMS[i - 1] if i > 0 else None
    leste = ROOMS[i + 1] if i + 1 < len(ROOMS) and not room["e_fechada"] else None
    return oeste, leste


# --- Validação de alcance -----------------------------------------------------

def superficies(room):
    """Topos caminháveis: (topo, x0, x1). Ignora teto e paredes fora da sala."""
    out = []
    for s in room["solidos"]:
        x, y, w, h = s[:4]
        if y + h <= 0 or x + w <= 0 or x >= room["w"]:
            continue
        out.append((y, x, x + w))
    return out


def valida(room) -> list[str]:
    """BFS entre superfícies a partir do piso. Devolve as inalcançáveis."""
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


# --- Cena ----------------------------------------------------------------------

def fmt(x: float) -> str:
    return f"{x:g}"


def build_room(room: dict) -> str:
    lines: list[str] = []
    subs: list[str] = []
    solids = room["solidos"]

    for i, s in enumerate(solids):
        _, _, w, h = s[:4]
        subs.append(
            f'[sub_resource type="RectangleShape2D" id="Shape_{i}"]\n'
            f"size = Vector2({fmt(w)}, {fmt(h)})"
        )

    exts = [
        ("nik", "PackedScene", "res://scenes/player/niketas_jogador.tscn"),
        ("cam", "Script", "res://scripts/camera/follow_camera.gd"),
        ("hud", "Script", "res://scripts/ui/game_hud.gd"),
        ("pass", "Script", "res://scripts/level/passage.gd"),
    ]
    lines.append(f"[gd_scene load_steps={1 + len(exts) + len(subs)} format=3]")
    lines.append("")
    for key, typ, path in exts:
        lines.append(f'[ext_resource type="{typ}" path="{path}" id="{key}"]')
    lines.append("")
    lines.extend(subs)
    lines.append("")
    lines.append(f'[node name="{room["id"]}_{room["nome"]}" type="Node2D"]')
    lines.append(f'metadata/room_id = "{room["id"]}"')
    lines.append(
        f"metadata/camera_bounds = Rect2(0, 0, {fmt(room['w'])}, {fmt(room['h'])})"
    )

    for i, s in enumerate(solids):
        x, y, w, h = s[:4]
        one_way = len(s) == 5 and s[4]
        cx, cy = x + w / 2, y + h / 2
        half_w, half_h = w / 2, h / 2
        lines.append("")
        lines.append(f'[node name="Solido_{i}" type="StaticBody2D" parent="."]')
        lines.append(f"position = Vector2({fmt(cx)}, {fmt(cy)})")
        lines.append("")
        lines.append(f'[node name="Forma" type="CollisionShape2D" parent="Solido_{i}"]')
        lines.append(f'shape = SubResource("Shape_{i}")')
        if one_way:
            lines.append("one_way_collision = true")
        lines.append("")
        lines.append(f'[node name="Visual" type="Polygon2D" parent="Solido_{i}"]')
        lines.append(f"color = {GRAY_ONE_WAY if one_way else GRAY}")
        pts = [(-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h)]
        # PackedVector2Array em .tscn usa floats planos: x1, y1, x2, y2, ...
        lines.append(
            "polygon = PackedVector2Array(" + ", ".join(fmt(v) for p in pts for v in p) + ")"
        )

    for lado, x, y, facing in room["saidas"]:
        # ID da porta no padrão do documento (2.3): V03_W / V03_E.
        lines.append("")
        lines.append(f'[node name="{room["id"]}_{lado}" type="Marker2D" parent="."]')
        lines.append(f"position = Vector2({fmt(x)}, {fmt(y)})")
        lines.append(f'metadata/facing = "{facing}"')

    # Pontos de chegada vindos da sala vizinha (SceneTransition procura o nome).
    f, w, h = room["piso"], room["w"], room["h"]
    lines.append("")
    lines.append('[node name="EntradaOeste" type="Marker2D" parent="."]')
    lines.append(f"position = Vector2(64, {fmt(f)})")
    lines.append("metadata/facing = 1")
    lines.append("")
    lines.append('[node name="EntradaLeste" type="Marker2D" parent="."]')
    lines.append(f"position = Vector2({fmt(w - 64)}, {fmt(f)})")
    lines.append("metadata/facing = -1")

    # Passagens para as salas vizinhas, só onde há uma sala ligada.
    oeste, leste = vizinhos(room)
    if oeste is not None and any(s[0] == "W" for s in room["saidas"]):
        lines.append("")
        lines.append('[node name="PassagemOeste" type="Area2D" parent="."]')
        lines.append('script = ExtResource("pass")')
        lines.append(f'target_scene = "{caminho(oeste)}"')
        lines.append('entry = &"EntradaLeste"')
        lines.append(f"size = Vector2i(16, {fmt(h)})")
    if leste is not None:
        lines.append("")
        lines.append('[node name="PassagemLeste" type="Area2D" parent="."]')
        lines.append(f"position = Vector2({fmt(w - 16)}, 0)")
        lines.append('script = ExtResource("pass")')
        lines.append(f'target_scene = "{caminho(leste)}"')
        lines.append('entry = &"EntradaOeste"')
        lines.append(f"size = Vector2i(16, {fmt(h)})")

    # Jogador, câmera e HUD para poder andar pelas salas.
    lines.append("")
    lines.append('[node name="Niketas" parent="." instance=ExtResource("nik")]')
    lines.append(f"position = Vector2(96, {fmt(f)})")
    lines.append("")
    lines.append('[node name="Camera" type="Camera2D" parent="."]')
    lines.append('script = ExtResource("cam")')
    lines.append('target_path = NodePath("../Niketas")')
    lines.append(f"world_rect = Rect2(0, 0, {fmt(w)}, {fmt(h)})")
    lines.append("")
    lines.append('[node name="HUD" type="CanvasLayer" parent="."]')
    lines.append('script = ExtResource("hud")')
    lines.append('player_path = NodePath("../Niketas")')

    return "\n".join(lines) + "\n"


# --- Mapa em SVG, alinhado pelo piso ------------------------------------------

def build_map() -> str:
    escala, folga, base_y, x = 0.25, 24, 0, 40
    altura_max = max(r["h"] for r in ROOMS) * escala
    top = 70
    base_y = top + altura_max  # linha da base comum a todas as salas
    parts = []
    for r in ROOMS:
        w, h = r["w"] * escala, r["h"] * escala
        y0 = base_y - h
        parts.append(f'<rect x="{x}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#1b1d24" stroke="#6b7080"/>')
        parts.append(f'<text x="{x+4}" y="{y0-8:.1f}" font-size="13" fill="#e8e8f0" font-family="sans-serif">{r["id"]} {r["nome"]} ({r["w"]//MOD_W}x{r["h"]//MOD_H})</text>')
        for s in r["solidos"]:
            sx, sy, sw, sh = s[:4]
            fill = "#9a9ca6" if (len(s) == 5 and s[4]) else "#55585f"
            parts.append(f'<rect x="{x+sx*escala:.1f}" y="{y0+sy*escala:.1f}" width="{sw*escala:.1f}" height="{sh*escala:.1f}" fill="{fill}"/>')
        for lado, ex, ey, _ in r["saidas"]:
            parts.append(f'<circle cx="{x+ex*escala:.1f}" cy="{y0+ey*escala:.1f}" r="4" fill="#e0a030"/>')
        x += w + folga
    parts.append(f'<line x1="40" y1="{base_y-PISO*escala:.1f}" x2="{x-folga:.1f}" y2="{base_y-PISO*escala:.1f}" stroke="#e0a030" stroke-dasharray="4 4" stroke-width="1"/>')
    w_svg, h_svg = x + 20, base_y + 30
    titulo = ("Prólogo: graybox P01–V04, alinhado pelo piso (escala 1:4). "
              "Cinza escuro = sólido, claro = atravessável, laranja = saída; "
              "linha tracejada = piso comum.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_svg:.0f}" height="{h_svg:.0f}" '
            f'viewBox="0 0 {w_svg:.0f} {h_svg:.0f}"><rect width="100%" height="100%" fill="#101216"/>'
            f'<text x="40" y="34" font-size="16" fill="#e8e8f0" font-family="sans-serif">{titulo}</text>'
            + "".join(parts) + "</svg>")


def main() -> None:
    problemas = [p for r in ROOMS for p in valida(r)]
    if problemas:
        print("SALAS COM PEÇAS INALCANÇÁVEIS:")
        for p in problemas:
            print("  ", p)
        raise SystemExit(1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.tscn"):
        old.unlink()
    for room in ROOMS:
        path = OUT_DIR / f"{room['id']}_{room['nome'].lower()}.tscn"
        path.write_text(build_room(room), encoding="utf-8")
        print(path.relative_to(ROOT))
    MAP_OUT.parent.mkdir(parents=True, exist_ok=True)
    MAP_OUT.write_text(build_map(), encoding="utf-8")
    print(MAP_OUT.relative_to(ROOT))
    print("Validação de alcance: tudo alcançável (desnível <= %.1f px, vão <= %.1f px)."
          % (MAX_DESNIVEL, MAX_VAO))


if __name__ == "__main__":
    main()
