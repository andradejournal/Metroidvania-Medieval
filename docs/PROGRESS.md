# IMAGO DEI — Progresso

## Etapas

| # | Etapa | Modelo | Status |
|---|---|---|---|
| 1 | Estrutura do projeto, resolução, paleta, proporções e câmera | Opus | **feito** |
| 2 | Sprites principais: Niketas, Guillaume, Devotano, Reanimado | ChatGPT (V3) | **substituído pelo elenco V3** |
| 3 | Cais Imperial com todas as camadas e iluminação | Opus | **v1 posto de lado (escala antiga)** |
| 4 | Caminho das Oliveiras + Portão da Fortaleza | Opus (estrutura) → Sonnet (props) | — |
| 5 | Personagens restantes | ChatGPT (V3) | **feito (estático)** |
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

### 2026-12-21: Etapa 2 (refino v2)
- Textura `lamellar` compartilhada (`tools/lib/sprite.py`): fileiras de placas
  de 3 px com cordão, brilho e corpo, escalonadas. Resolve o xadrez de Niketas e do Reanimado.
- Manto de Niketas: borda suavizada (máximo 1 px de recuo por linha), dobras em faixas
  que seguem a onda, bordô profundo junto ao corpo e barra subindo na ponta solta.
- Guillaume: escudo dois degraus mais escuro que a malha e contorno `outline_part`
  separando escudo e corpo.
- Devotano: flagelo com cabo de madeira e cordas escuras com nós, fora da silhueta.
- Reanimado: túnica com dobras verticais em vez de xadrez.
- `mail` e `lamellar` agora são texturas da lib, reutilizáveis na etapa 5.

**Ainda pendente:** rostos mínimos e a qualidade geral abaixo da referência premium
(limite do pipeline). A fonte do F1 tem kerning irregular, então precisa de uma fonte bitmap própria.

### 2026-12-21: Laboratório `arte_experimental/`
- Pasta para testes de arte de personagem mais trabalhada, **não oficial**, usada também
  com o Codex. Uma subpasta por personagem, versões numeradas e `NOTAS.md` por personagem.
- Protegida: nenhuma sessão mexe nela sem permissão do usuário (`CLAUDE.md`, `AGENTS.md`
  na raiz e regra `ask` em `.claude/settings.json`). `.gdignore` mantém a pasta fora do Godot.
- Regras internas em `arte_experimental/AGENTS.md`. Promover uma versão para `assets/` é decisão do usuário.

### 2026-12-21: Etapa 3 (Cais Imperial v1)
- `tools/lib/draw.py`: faixas com dither de Bayer, polígonos, elipses, cordas.
- `tools/environment/backgrounds.py`: L1 (céu, nuvens com base dourada, sol meio
  afundado e o reflexo dele no mar), L2 (cordilheira costeira, ilhas, barcos latinos),
  L3 (promontório com fortim e farol, cidade na colina com cúpulas, aqueduto, colinas
  com torre) e névoa marítima em degraus de alfa.
- `tools/environment/cais.py`: tileset de cantaria (8 tiles), água animada (4 frames),
  navio mercante com vela latina recolhida, guindaste com rede de ânforas, ânforas,
  caixas e barril, varal de redes, cabeço, poste com lanterna, estandarte em travessa
  (8 frames), armazém portuário, torre e molhe (L4), primeiro plano (L6) e textura de
  luz em anéis.
- Componentes: `AnimatedProp` e `TileLayout` (TileMapLayer preenchido por texto, editável no inspetor).
- O zoom 0.5x foi removido (mostrava fora do mundo). Níveis: 1x, 2x e 3x.
- A captura agora usa `--display-driver x11`, porque no Wayland a janela em segundo plano não renderiza.

**Notas de revisão:**
- Os anéis das luzes ficam visíveis demais à noite; é preciso suavizar o anel externo.
- A parede do armazém (L4) está clara demais para uma camada de fundo.
- A repetição do tileset aparece na face do cais; faltam variações (blocos maiores, desgaste).
- A popa do navio fica cortada na borda esquerda.
- Faltam no setor A: Rurik e soldados secundários (etapa 5); gaivotas e folhas (etapa 6).

## Exportação web (para iPhone)

- Preset `Web` em `export_presets.cfg`, sem threads (compatível com Safari iOS), saída em `builds/web/` (ignorada pelo git).
- `scripts/ui/touch_controls.gd`: botões na tela que disparam as mesmas ações do teclado; só aparecem com tela de toque.
- `ShowcaseCamera`: arrastar (mouse ou dedo) move a câmera; pinça com dois dedos troca o nível de zoom.
- Testado no navegador do app com emulação de toque em 740x360: carrega, botões e arrastar funcionam. **Pinça e Safari real do iPhone ainda não testados.**
- Limitação: a escala inteira deixa bordas pretas; em telas sem HiDPI pequenas o jogo pode aparecer em 1x.

### 2026-12-21: Promoção do elenco V3 e tela 640x360
- Os sprites em ASCII ficaram abaixo do padrão (limite do pipeline). O dono trouxe pacotes do
  ChatGPT: V2 (pixel art desenhada por código) e V3 (ilustrações em alta resolução reduzidas e
  retocadas na grade). Os dois estão guardados em `arte_experimental/referencias/`; promoveu-se o V3.
- **Tela interna 640x360** (era 480x270), janela 1920x1080 (3x). Escala inspirada no Blasphemous 2.
- 10 personagens em `assets/characters/` e `assets/enemies/`, 4 variantes cada (`equipado`/`livre`
  × `d`/`e`), células 96x80, pés na linha 79, paleta própria. Fonte em `tools/sprites/elenco_v3/`.
- Removidos (ficam no histórico do git): os sprites `*_idle` antigos, `tools/sprites/*.py` e as prévias
  em `docs/reference/sprites/`. O `shield_fallen.png` continua, mas sem fonte ativa.
- `PixelCharacter` ganhou variantes (`sheet_free`, `sheet_left`, `sheet_free_left`, `equipped`,
  `facing_right`). As 10 cenas de personagem estão em `scenes/characters/` e `scenes/enemies/`.
- Cena principal provisória: `scenes/environments/cais_provisorio.tscn`, com o fundo estático do pacote
  e o visualizador `CastViewer`: ←/→ foca um personagem em 3x, Esc volta ao grupo, Espaço alterna
  equipado/livre e V vira todos. Ações registradas em `VisualSettings`.
- O Cais Imperial v1 (`castrum_sancti_michaelis.tscn`) foi posto de lado: foi desenhado para 480x270 e
  personagens de 44 px. A cena ainda abre, mas não está na escala nova.
- Captura (`capture_sectors.gd`) refeita para a cena nova; saída `*_x3.png`. As capturas antigas estão em
  `docs/screenshots/cais_v1_480x270/`.
- Validado no Godot 4.8: importa e captura sem erros.
- Versão web: a cena nova ganhou botões de toque (`TouchControls` com `layout = CAST`):
  Nomes, <, >, Grupo, Equip. e Virar. Testados no PC com `force_visible`; a exportação
  web compila. Não foi testada num iPhone de verdade.

**Pendências:**
- [ ] Refazer o cenário (Cais Imperial) na escala nova, com camadas, luzes e a paleta mestre.
- [ ] Animar o elenco (idle no mínimo). O ChatGPT não gera quadros consistentes; precisa de outro caminho.
- [ ] Fonte bitmap para os rótulos F1, que se sobrepõem na fila com nomes longos.
- [ ] Definir a grade de tiles e a linha de chão do cenário novo.

### 2026-12-21: HP básico (primeiro sistema de jogo, a pedido do dono)
- Sai do escopo "só arte" do protótipo: primeiro passo de combate, ainda sem movimento nem IA.
- `scripts/combat/health.gd` (`Health`): HP inteiro, `take_damage`, `heal`, `revive`,
  invulnerabilidade opcional depois do golpe e sinais `changed`, `damaged`, `healed`, `died`, `revived`.
- `scripts/combat/health_bar.gd` (`HealthBar`): barra em pixel com moldura e rastro âmbar
  do dano que desce depois de um instante. Serve sobre a cabeça e no HUD; `hide_when_full` opcional.
- `scripts/combat/hit_reaction.gd` (`HitReaction`) + `assets/shaders/hit_flash.gdshader`:
  pisca em marfim, treme 2 px, número de dano subindo; na morte o corpo some aos poucos.
- Cena de teste `scenes/test/teste_hp.tscn` (fundo do cais provisório): Niketas (100 HP, HUD no
  canto) contra o Soldado Reanimado (80 HP, barra sobre a cabeça). J golpeia (20), K recebe
  golpe (15), H cura (25), R revive os dois. Ações `hp_*` em `VisualSettings`.
  Rodar: `godot --path . res://scenes/test/teste_hp.tscn`.
- Captura: `scripts/debug/capture_hp.gd` → `docs/screenshots/hp_{inicio,golpe,ferido,derrota}_x3.png`.
- Validado no Godot 4.8 sem erros.

**Pendências:**
- [ ] Sem botões de toque para a cena de HP (versão web).
- [ ] A cena principal continua sendo o cais provisório; o teste de HP abre à parte.
- [ ] Sem animação de golpe ou de morte: o elenco é estático, então o retorno é só piscar e sumir.

### 2026-12-21: Inventário (só lógica, a pedido do dono)
- Fora do escopo "só arte", como o HP. **Sem tela**: só componentes, no padrão do `Health`.
- `scripts/items/item_data.gd` (`ItemData`, Resource): `id`, nome, descrição, ícone, categoria
  (`CONSUMABLE`, `RELIC`, `KEY`, `WEAPON`, `ARMOR`), `max_stack` (só consumíveis empilham),
  `heal_amount` e `modifiers` (atributo → bônus). `ItemData.find(id)` carrega `data/items/<id>.tres`.
- `scripts/items/inventory.gd` (`Inventory`, Node): `add`/`remove`/`count`/`has`/`items(categoria)`;
  `use` (consumível cura o `Health` de `health_path` e não é gasto com HP cheio); `equip`/`unequip`
  nos encaixes `weapon`, `armor` e `relic_0..N` (`relic_slots`, padrão 3); `modifier(stat)` soma os
  bônus equipados; `to_dict`/`from_dict` para save (ids; ignora itens que sumiram).
  Sinais `item_added`, `item_removed`, `item_used`, `equipment_changed`. Opcional: `character_path`
  liga o visual equipado/livre do `PixelCharacter` à arma ou armadura.
- Itens de exemplo em `data/items/`: Ramo de arruda (cura 25, pilha 9), Pão de cevada (cura 10),
  Lasca da gruta do Gargano (relíquia, +10 max_hp), Chave da poterna, Spathion (+12 attack),
  Klibanion (+6 defense).
- Teste: `godot --headless --path . -s res://scripts/debug/inventory_test.gd`, com 23 verificações, todas passando.

**Pendências:**
- [ ] Os `modifiers` só valem na cena de teste (`hp_test.gd`); falta um sistema de atributos do jogador.
- [ ] Sem tela de inventário, ícones nem coleta no mundo (esperando a fase de jogo).

### 2026-12-21: Inventário ligado ao Niketas (teste de HP)
- `teste_hp.tscn`: Niketas ganhou um nó `Inventory` com 3 arrudas, Spathion, Klibanion e a Lasca do
  Gargano, que começam equipados. O `character_path` liga o visual equipado/livre.
- `hp_test.gd`: **H** agora gasta um Ramo de arruda (não é gasto com HP cheio). A tecla **E** (ação nova
  `inv_toggle_gear`) veste e tira arma e armadura. O golpe dado soma `attack` (20 → 32), o recebido desconta
  `defense` (15 → 9, mínimo 1) e a relíquia dá +10 de HP máximo (110). **R** também repõe 3 arrudas.
  O HUD mostra HP, arrudas, equipado/livre e os bônus.
- Corrigido: o `Inventory` adia a troca de visual no `_ready` (o pai ainda montava os filhos).
- **Validado numa cópia do projeto**: o `visual_settings.gd` do commit 517daa3 não compila (usa
  `ACTION_JOY_BUTTONS`, `ACTION_JOY_AXES` e `JOY_DEADZONE` sem declarar; trabalho de controle em andamento
  em outra sessão). Com as três constantes vazias, a cena roda sem erros e todos os números batem.
