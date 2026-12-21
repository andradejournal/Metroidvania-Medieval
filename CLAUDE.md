# IMAGO DEI: guia para sessões do Claude

Metroidvania medieval 2D em Godot 4.4+ / GDScript. Fase atual: **Protótipo
Visual 01: Castrum Sancti Michaelis** (Apúlia, 1064). O objetivo é **apenas
validar a arte**: sem combate, IA, movimento do jogador ou HUD.

Antes de trabalhar, leia: `docs/PROGRESS.md` (onde estamos),
`docs/ART_DIRECTION.md` (regras de arte) e `docs/ASSET_LIST.md` (o que falta).
Ao terminar, atualize `PROGRESS.md` e o status em `ASSET_LIST.md`.

## Pasta protegida: `arte_experimental/`

Laboratório de arte de personagem, mais trabalhada e **não oficial** (usado também
com o Codex). **Não crie, edite, mova nem apague nada nela sem permissão explícita
do usuário nesta conversa**, nem mesmo para "consertar" ou "promover" arte. Pode lê-la
quando for pedido. Nada do projeto referencia a pasta (`.gdignore`). Promover uma
versão para `assets/` só por pedido do usuário. As regras internas estão em
`arte_experimental/AGENTS.md`.

## Divisão de modelos (economia)

| Use **Opus** para | Use **Sonnet** para |
|---|---|
| O **primeiro** asset de cada tipo, que define o estilo | Variações e assets seguindo um padrão já aprovado |
| Arquitetura de código nova e bugs difíceis | Scripts que repetem um padrão existente |
| Composição de cenário e camadas de parallax | Props repetitivos: barris, ânforas, caixas, ervas |
| Revisão visual (etapa 7) e julgamento estético | Animações ambientais simples, ajuste de valores |
| Planejar uma etapa grande | Docs, commits, push, organizar arquivos |

Fluxo: o Opus planeja e cria a referência, e o Sonnet replica a partir do padrão.
Uma sessão por etapa ou asset; não arraste conversas longas.

## Pipeline de arte

- **Toda cor vem de `tools/lib/palette.py`.** Nunca escreva hex soltos em
  sprites. Mudou a paleta? Rode `python3 tools/build_palette.py`.
- Sprites são **mapas de pixel em ASCII** dentro de scripts Python em
  `tools/sprites/` (personagens/inimigos) e `tools/environment/` (cenário).
  Cada caractere é uma cor de rampa. O script gera PNGs em `assets/...`.
  O PNG é a saída e o `.py` é a fonte editável.
- Rode o gerador e **olhe o PNG ampliado** (Read na imagem) antes de dar por feito.
- Depois de mudar a cena, rode a captura de screenshots e olhe `docs/screenshots/*_x4.png`.
- Godot instalado em `~/.local/bin/godot` (4.8).
- Origem dos personagens: centro dos pés. Chão padrão: y = 224.
- Animação de personagem: 6–10 FPS, por `SpriteFrames`, independente dos 60 FPS.

## Convenções de código

- GDScript com tipos estáticos, tabs, `class_name` em componentes reutilizáveis.
- Input só via ações registradas em `scripts/core/visual_settings.gd`.
  Toggles F1–F4 chegam por sinais do autoload `VisualSettings`.
- Luzes que reagem a F3 vão no grupo `dynamic_lights`; fogo vai também em `night_lights`.
- Nomes de nós e pastas de cena em português; código e API em inglês.
- Cenas `.tscn` podem ser escritas à mão, mas valide abrindo no Godot.

## Rodar

```bash
godot --path .                              # abre o jogo
godot --path . --editor                     # abre o editor
python3 tools/build_palette.py              # regenera a paleta
godot --display-driver x11 --path . -s res://scripts/debug/capture_sectors.gd   # screenshots p/ revisão
```
