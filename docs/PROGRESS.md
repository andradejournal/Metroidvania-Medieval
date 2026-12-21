# IMAGO DEI — Progresso

## Etapas

| # | Etapa | Modelo | Status |
|---|---|---|---|
| 1 | Estrutura do projeto, resolução, paleta, proporções e câmera | Opus | **feito** |
| 2 | Sprites principais: Niketas, Guillaume, Devotano, Reanimado | Opus | **rascunho v1** |
| 3 | Cais Imperial com todas as camadas e iluminação | Opus | — |
| 4 | Caminho das Oliveiras + Portão da Fortaleza | Opus (estrutura) → Sonnet (props) | — |
| 5 | Personagens restantes | Sonnet, seguindo o padrão da etapa 2 | — |
| 6 | Animações ambientais e de idle | Sonnet | — |
| 7 | Revisão visual com screenshots | Opus | — |

## Registro

### 2026-12-21: Etapa 1
- `project.godot`: interno 480x270, janela 1920x1080, stretch `viewport` com
  escala inteira, filtro nearest, snap de transformações e vértices a pixel,
  60 FPS, renderer Compatibility.
- Paleta mestre com 17 cores-base e 11 rampas (45 cores), gerada por
  `tools/build_palette.py`.
- Autoload `VisualSettings`: input map, F1–F4 e F11.
- `ShowcaseCamera`: pan, zoom discreto, reset, setores 1/2/3 e posição em pixel inteiro.
- `TimeOfDayModulate`: dia, entardecer e noite, energia das luzes de fogo e toggle de luzes.
- Painel de debug (F2).
- Cena principal com as 6 camadas de parallax e os 3 setores vazios.
- Direção de arte e proporções documentadas.

**Pendências da etapa 1:**
- [x] Validado no Godot 4.8: importa e roda sem erros nem avisos.
- [x] Captura automática de screenshots: `scripts/debug/capture_sectors.gd`
  (3 setores × 3 períodos, 480x270 e 1920x1080 em `docs/screenshots/`).
- [ ] Fonte bitmap em pixel art para os rótulos F1 e o painel F2. Hoje é a fonte padrão em tamanho 8.

### 2026-12-21: Etapa 2 (rascunho v1)
- `tools/lib/sprite.py`: composição de partes ASCII, texturas por função
  (malha, faixas), contraluz automática do lado oeste e contorno colorido automático.
- Sprites com idle: Niketas (44 px, 8 frames a 8 FPS, manto com ciclo próprio),
  Guillaume (46 px, 6 frames a 6 FPS, espada no ombro), Devotano (38 px curvado,
  8 frames a 8 FPS, tique de cabeça), Reanimado (~40 px inclinado, 8 frames a 6 FPS,
  espasmos), mais o escudo caído.
- `PixelCharacter` (`scripts/characters/pixel_character.gd`): idle em FPS próprio,
  frame inicial aleatório, origem nos pés e rótulo F1.
- Cenas em `scenes/characters` e `scenes/enemies`. A fila de avaliação está em
  `scenes/characters/lineup.tscn`. Os personagens já estão posicionados nos setores (chão y = 224).
- Screenshots: `docs/screenshots/lineup_zoom1_x4.png` e `lineup_zoom3_x4.png`.

**Autoavaliação (a resolver na etapa 7):**
- Lamelas de Niketas e do Reanimado parecem xadrez; falta a leitura de
  fileiras de placas sobrepostas.
- Os rostos são mínimos: aceitável pela direção (rosto escondido), mas sem expressão.
- O manto de Niketas forma um triângulo em degraus; precisa de dobras desenhadas à mão.
- Na malha de Guillaume, o escudo se confunde com o corpo; falta separar por valor.
- O Devotano está bom de silhueta, mas o flagelo não se lê.
- Todos estão abaixo do nível Blasphemous. É o teto do pipeline ASCII
  (ver ART_DIRECTION §8); candidatos a refinamento humano no Aseprite.
