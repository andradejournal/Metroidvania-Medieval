# IMAGO DEI — Progresso

## Etapas

| # | Etapa | Modelo | Status |
|---|---|---|---|
| 1 | Estrutura do projeto, resolução, paleta, proporções e câmera | Opus | **feito** |
| 2 | Sprites principais: Niketas, Guillaume, Devotano, Reanimado | Opus | — |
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
