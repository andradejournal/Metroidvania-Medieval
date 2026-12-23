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
| 8 | Beta 0.1 (movimento e combate) e Beta 1 (fase jogável) | Opus | **feito, em revisão** |

> As etapas 1–7 são do plano de arte original. O foco atual é gameplay (linha 8); o log abaixo é cronológico
> e as menções a 480x270 e a sprites ASCII são históricas (hoje: 640x360 e elenco V3).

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

### 2026-12-22: Remoção de `arte_experimental/`
- Pasta apagada a pedido do dono (continua no histórico do git). Regras de proteção retiradas de `CLAUDE.md`, `AGENTS.md`, índice e prompts.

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

- Preset `Web` em `export_presets.cfg`, sem threads (compatível com Safari iOS), saída em `web/` (versionada no git desde 2026-12-21).
- `scripts/ui/touch_controls.gd`: botões na tela que disparam as mesmas ações do teclado; só aparecem com tela de toque.
- `ShowcaseCamera`: arrastar (mouse ou dedo) move a câmera; pinça com dois dedos troca o nível de zoom.
- Testado no navegador do app com emulação de toque em 740x360: carrega, botões e arrastar funcionam. **Pinça e Safari real do iPhone ainda não testados.**
- Limitação: a escala inteira deixa bordas pretas; em telas sem HiDPI pequenas o jogo pode aparecer em 1x.

### 2026-12-21: Promoção do elenco V3 e tela 640x360
- Os sprites em ASCII ficaram abaixo do padrão (limite do pipeline). O dono trouxe pacotes do
  ChatGPT: V2 (pixel art desenhada por código) e V3 (ilustrações em alta resolução reduzidas e
  retocadas na grade). Promoveu-se o V3 (os pacotes ficavam em `arte_experimental/`, removida em 2026-12-22).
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

### 2026-12-21: Beta 0.1, movimentação e combate (a pedido do dono)
Especificação do dono: "CASTRUM — BETA 0.1, Player Movement & Combat Prototype". As cinco fases
foram feitas e testadas em ordem.

**Cena principal nova:** `scenes/environments/cais_jogavel.tscn`, um mundo de 1920x360 com chão em y = 288.
- Gerador `tools/sprites/elenco_v3/cais_jogavel.js` (Node). Usa as mesmas cores e o mesmo traço do cais
  provisório, separados em camadas: céu e mar repetíveis (parallax 0,4), pilar, cantaria de topo e de corpo,
  escada, oratório com ícone e velas, e boneco de palha. Saída em `assets/environment/cais_jogavel/`.
- `StoneBlock` (bloco com colisão que desenha a cantaria, opcionalmente plataforma fina ou na frente do
  jogador), `Ladder`, `KillZone`, `Interactable` (conversa e descanso) e `TrainingDummy`, em `scripts/level/`.
- Percurso: trecho plano com Eirene e Anselmo, obstáculo, boneco de treino, três degraus de alturas
  diferentes, abismo com plataforma suspensa e retorno, passagem baixa (o teto cobre o elmo), Theodoros
  e o oratório, escada até a passarela, bloco alto para agarrar a borda e o Reanimado patrulhando.

**Jogador:** `scenes/player/niketas_jogador.tscn`.
- `Player` (CharacterBody2D) com 25 estados, um script por estado em `scripts/player/states/`. Os 22
  estados obrigatórios mais CLIMB, LEDGE_HANG e LEDGE_CLIMB. Cada estado declara para onde pode ir; a
  máquina recusa transições fora da lista (HURT e DEATH entram à força). Cada estado também define corpo,
  hurtbox e invulnerabilidade.
- Física em px/s a 60 Hz. Todos os valores da especificação ficam em `data/player/niketas_config.tres`
  (`PlayerConfig`), inclusive os golpes (`AttackData`). Medido no teste: andar 70, correr 145, pulo de
  51–54 px (20 quadros subindo e 17 descendo), pulo curto de 21 px, parada em 5 quadros e esquiva de 73 px.
- Controle com buffer por evento (pulo 120 ms, golpe 180 ms), coyote de 100 ms e corte do pulo 0,45.
  Aterrissagem leve (0,06 s) ou pesada (0,16 s, meia velocidade e tremor de 1 px).
- Combate: `Hitbox`, `Hurtbox` e `HitInfo` (`scripts/combat/`). Combo 10/12/18 com preparação, ativo e
  recuperação em segundos, buffer, janela de continuidade de 0,25 s, um acerto por alvo, hitstop de
  45/55/80 ms (`GameTime`), empurrão proporcional, faísca em pixel (`ImpactSpark`) e número de dano.
  Golpe aéreo, um por salto.
- Defesa e parry no mesmo botão: janela de 120 ms. O parry dá hitstop de 70 ms e faísca metálica,
  desequilibra o inimigo por 1 s e abre uma janela de contra-ataque de 0,6 s (dano x1,5). Fora da janela,
  a defesa reduz o dano frontal a 20%; golpes pelas costas passam inteiros.
- Esquiva rasteira com corpo baixo, colisão com paredes, 100 ms invulnerável e recarga de 450 ms.
- Interações: conversa com NPC (caixa de diálogo), ajoelhar e rezar no oratório (cura e vira ponto de
  retorno), escada, agarrar e subir bordas, descer de plataforma fina (↓ + pulo).
- Morte: some aos poucos e volta no oratório com a vida cheia. Abismo: perde 15 de vida e volta ao ponto seguro.

**Reanimado com IA** (`scripts/enemies/reanimado_ai.gd`, `scenes/enemies/reanimado_ia.tscn`): parado,
patrulha (não cai em vãos), perseguição, ataque (preparação legível de 0,55 s com brilho na lâmina),
dano, desequilíbrio depois do parry e morte. Tem 40 de vida, então o combo completo o mata.

**Animação:** `SpriteAnimator` lê o manifesto `data/animations/{niketas,reanimado}.json` e usa a folha da
animação quando ela existe. Sem a folha, mostra a pose estática (equipado ou livre) marcada como PROVISÓRIA,
sem deformação. Documentação completa em `contexto/arte/ANIMATION_MANIFEST.md`.

**Câmera** (`FollowCamera`): zona morta horizontal e vertical, antecipação de 26 px, suavização exponencial,
a vertical só acompanha no chão (sem tremor em pulos curtos), limites do mundo, arredondamento para pixel e
tremor discreto. A câmera livre de vitrine continua no F9.

**Debug:** F1 painel, F2 colisões, F3 invencível, F4 câmera lenta, F5 reiniciar, F6 congelar, F7 avançar um
quadro, F8 editor de parâmetros (salva o `.tres`), F9 câmera livre. Na cena jogável, `VisualSettings.showcase_hotkeys`
fica desligado, então os F1–F4 da vitrine não disparam junto.

**Entrada:** ações novas em `VisualSettings` para teclado (dois esquemas), gamepad (botões e eixos com zona
morta) e toque. `TouchControls` ganhou o layout `PLAYER`, com `TouchScreenButton` multitoque que segura a ação.

**Testes:**
- `scripts/debug/movement_test.gd` (headless): 38 verificações, todas passando. Cobrem andar, correr, parada,
  virar, pulo cheio e curto, fases do pulo, buffer, coyote, esquiva, combo de 40 no boneco, golpe aéreo,
  passagem baixa, teto, escada, borda, abismo, oratório, NPC, parry e morte do inimigo.
- Screenshots reais em `docs/screenshots/beta01_*_x3.png` (`scripts/debug/capture_gameplay.gd`).
- Exportação web refeita e conferida no navegador do app com toque emulado: os botões de toque movem o
  jogador e abrem o painel. **Não foi testada num iPhone de verdade.** O navegador do app estava em segundo
  plano (FPS baixo), então a sensação de resposta na web não foi medida.

**Conflito com outra sessão:** o commit 517daa3 (HP básico) gravou o `visual_settings.gd` por cima da edição
desta sessão e deixou de fora as constantes `ACTION_JOY_*`, o que impedia o arquivo de compilar. As
constantes foram restauradas, mantendo as ações `hp_*` e `inv_*`.

**Limitações e pendências:**
- [x] Niketas: 26 animações entregues (`assets/characters/niketas/anim/`, pacote Niketas_Beta01, 2026-12-21). Os PNGs batem com o manifesto (quadros, 96x80, pés na linha 79) e o teste de movimento passa (38/38). A versão `_e` é espelho por quadro, inclusive monograma e gesto do `pray`; precisa de retoque. `turn`, `death` e `ledge_climb` pedem revisão no cenário. Falta ainda ver tudo rodando em jogo.
- [ ] Reanimado: 7 animações ainda provisórias
  (`contexto/arte/ANIMATION_MANIFEST.md`). Agachado, pendurado e rezando mostram a pose em pé.
- [x] Sem áudio: o parry ainda não tem som metálico. (resolvido: SFX do jogador, 2026-12-21)
- [ ] O `Player` tem vida própria e ainda não usa o `Health` nem o `Inventory` da cena de teste de HP. Falta unificar.
- [ ] O boneco, o oratório, a escada e a cantaria jogável são funcionais, mas não passaram por revisão de arte (etapa 7).
- [ ] O céu repete a cada 640 px (o sol aparece duas vezes ao atravessar o mundo).
- [ ] Mundo com uma tela de altura: a zona morta vertical existe, mas a câmera ainda não sobe.
- [ ] Fonte padrão em tamanho 8 no HUD, no diálogo e no painel. Falta a fonte bitmap.

### 2026-12-21: Level design da Fase Beta 1 (análise e rascunhos, sem código)
- `contexto/level_design/LEVEL_DESIGN_BETA1.md`: análise de princípios de metroidvania (hub, chave-fechadura,
  descanso espaçado, atalho de volta, ensinar-testar-virar) e descrição da **Fase Beta 1: O Cais e
  a Muralha**. 6 salas na superfície, 4 na cisterna, 1 arena. Loop central: a Chave da poterna
  fica na cisterna e abre o Portão da muralha, com atalho de volta pelo poço.
- Rascunhos em `docs/level_design/`: `beta1_mapa_salas.svg` (grade de salas) e
  `beta1_corte_lateral.svg` (corte lateral alinhado com o mapa).
- Falta para jogar a fase: câmera vertical, formato do mundo (um mundo ou salas), gatilho do
  Portão ligado ao `Inventory`, IA do Devotano, parâmetros do Guardião e arte da cisterna e da muralha.
- Perguntas de teste na seção 3 do documento.

### 2026-12-21: Props do cais V3 a partir das pranchas do dono
- As duas pranchas de props que o dono mandou para a primeira fase (16 + 20 props, arte de IA em
  alta resolução imitando pixel art) foram copiadas para `assets/source/props_cais/` (com `.gdignore`).
- `tools/environment/props_cais_v3.py` (Python + Pillow, reproduzível): acha cada prop pelos vãos da
  grade, usa o alfa da prancha cortando a borda semitransparente (sem halo), reduz bloco a bloco pela
  **moda** das cores já na paleta (sem média borrada; o traço escuro pesa mais), puxa o tom para a luz
  do cais (contraste, madeira mais quente, sombras roxas) e contorna a silhueta com o tom escuro da
  própria cor. Paleta: as cores de `tools/sprites/elenco_v3/cais*.js` mais as das poses do elenco V3
  (94 cores), mesma exceção do elenco fora de `palette.py`.
- 36 PNGs em `assets/environment/props/cais_v3/` (barril 24 px, caixa 16–20, barco 104x41, guindaste 96).
  Barraca: a águia bicéfala do toldo virou uma cruz vermelha (escolha do dono).
- `cais_jogavel.tscn`: 23 props decorativos sem colisão (nó `Props`): barraca junto da Eirene, caixas,
  barril e ânfora antes do boneco, carroça e sacos sob os degraus, guindaste na beira do abismo, barco
  naufragado dentro do abismo, âncora e tábuas antes da passagem baixa, rede, lanterna e roldana sob a
  passarela, cacos na área do Reanimado.
- **Escadaria jogável** (escolha do dono): a escadaria de pedra substitui o Degrau 1. Colisão em declive
  `ConvexPolygonShape2D` de ~43° (x 544→618, y 288→220) com topo emendado no Degrau 2. O F2 desenha
  polígonos. `movement_test.gd` ganhou 4 verificações (sobe e desce andando e correndo sem cair): 42/42.
- Screenshots refeitos (`beta01_*`, novo `beta01_escadaria`) e folha `props_cais_v3_folha_x3.png`.

**Pendências:**
- [ ] Revisão de arte (etapa 7): os props menores (cordas, redes, cestos com 12–16 px) ficam ruidosos.
- [ ] A lanterna não acende (sem `PointLight2D`); a escadaria é um declive liso sob degraus desenhados.
- [ ] Não usados ainda: escada de mão, rampa, barco inteiro, cestos, caixa alta, ânfora tampada e com oliveira.

### 2026-12-21: Fase Beta 1 montada (O Cais e a Muralha)
- `scenes/environments/fase_beta1.tscn`, gerada por `tools/levels/gen_fase_beta1.py` a partir do desenho em
  `contexto/level_design/LEVEL_DESIGN_BETA1.md`. Mundo de 3840x920 com câmera vertical: superfície, muralha e cisterna.
- Novos scripts: `locked_gate.gd` (portão que abre com o item no inventário), `item_pickup.gd` (item no mundo
  que vai para o `Inventory`), `backdrop_rect.gd` (fundo chapado) e `fase_beta1.gd` (H usa um consumível).
- `Player.heal(amount)` adicionado. O `Niketas` da fase tem um nó `Inventory`.
- Testes: `scripts/debug/fase_beta1_test.gd`, 16 verificações passando (rota pela cisterna, chave, portão,
  abismo, oratório, consumível). `movement_test.gd` continua 42/42.
- Capturas em `docs/screenshots/beta1_*` (`scripts/debug/capture_fase_beta1.gd`).
- Pendências: arena sem fechamento, céu só na altura do cais, arte provisória, sem teste com jogador de verdade.


### 2026-12-21: Revisão da Beta 1 e unificação da vida
- Fase Beta 1 commitada (f1230c1).
- **Player agora usa `Health`**: `player.vitals` (nó criado em `_ready`), `player.health` virou atalho em float
  (arredondado para inteiro), `heal` e dano passam pelo componente, e o `Inventory` do jogador usa esse `Health`
  (`FaseBeta1.use_consumable` chama `Inventory.use`). Testes: 42/42 e 16/16.
- Revisão pelas capturas `beta1_*` (não foi jogada com teclado por mim; o teste de sensação é do dono):
  - [ ] Cisterna e muralha são só pedra sobre preto, sem fundo, tocha, água ou identidade; o portão é um retângulo liso.
  - [ ] O céu do cais aparece no canto da passarela, na altura errada (sol abaixo da muralha).
  - [ ] O aviso de interação ("Ajoelhar e rezar") sai com letras quebradas na fonte padrão: precisa da fonte bitmap.
  - [ ] O Reanimado da passarela fica colado no oratório, sem espaço de leitura antes do combate.
  - [ ] `HitReaction` e os `modifiers` de itens ainda não afetam o jogador (relíquia +10 HP não vale).
  - [ ] Devotano sem IA e arena do Guardião sem fechamento.

### 2026-12-21: Correções da revisão da Beta 1
- Céu alto: faixa na cor do topo do céu acima da altura do cais (acabou o preto atrás da passarela).
- Cisterna: fundo mais legível e pilares escurecidos a cada 320 px. Portão virou grade de ferro com fechadura.
- Reanimados da passarela afastados do oratório (patrulhas em 2830–2990 e 3040–3200).
- Aviso de interação ("E: ...") e diálogo usam `assets/fonts/DejaVuSansMono.ttf` (livre, provisória até haver fonte bitmap).
- Itens: `Player.refresh_stats` aplica `max_hp` (relíquia +10, cura o ganho) e `defense` (desconta de cada golpe, mínimo 1);
  `ItemPickup` equipa sozinho o que é equipável. **`attack` ainda não afeta o golpe do jogador.**
- Testes: 42/42 e 16/16. Capturas `beta1_*` refeitas. Falta: tochas e luz na cisterna, água, `attack`, HitReaction no jogador.

## Passagem entre fases (2026-12-21)

- Autoload `SceneTransition` e área `Passage`: ao encostar na borda leste do cais jogável, a tela escurece e a Fase Beta 1 abre com o Niketas em `EntradaOeste`; a borda oeste da fase volta ao cais em `EntradaLeste`.
- A vida passa de uma fase para a outra; o inventário ainda não.
- `scripts/debug/passage_test.gd` anda até as bordas e confere ida, volta, posição, lado e vida (10 verificações).
- As falas dos três NPCs do cais tinham sumido num salvamento do editor e foram restauradas; o teste de movimento voltou a 42/42.
- Pendente: o Reanimado patrulha a borda leste do cais (1790–1905), então quem volta da Fase Beta 1 chega ao lado dele.


## Música ambiente beta (2026-12-21)
- `tools/audio/gen_music.py` (só stdlib + ffmpeg) gera 3 trilhas em `assets/audio/music/`, com loop sem emenda:
  `cais_kyrie_ison` (Kyrie ortodoxo, ison e semantron), `cisterna_dies_irae` (Dies irae com organum em quinta),
  `muralha_phos_hilaron` (procissão inspirada no Phos Hilaron, com pulso lento). Tratamento vaporwave: coro de serra
  desafinado, sinos FM, chorus, reverb, fita ondulando, lo-fi.
- Autoload `Music` (`scripts/core/music_player.gd`): troca por cena com crossfade; na Beta 1, y > 440 toca a cisterna. **M** liga/desliga.
- As melodias são de domínio público, escritas de memória e aproximadas (não transcrições fiéis). Não ouvi as faixas; só conferi níveis (≈ -20 dB médio).
- Pendente: ouvir e ajustar, faixas mais longas, música de combate/chefe, efeitos sonoros.

## Graybox do Prólogo: Via Egnatia (2026-12-21)

- Gerador `tools/levels/gen_prologo_graybox.py` cria 8 cenas cinza em `scenes/environments/prologo/`: P01–P04 e V01–V04.
- Geometria descartável (retângulos e plataformas atravessáveis), sem arte. Saídas W/E como `Marker2D`, `camera_bounds` em metadata.
- Validado: as 8 cenas carregam no Godot headless sem erro.
- Correção (mesmo dia): tamanhos agora seguem o documento (V01 3x1, V02 2x2, V03 3x2, V04 2x2), piso comum a 64 px da base (saídas se encontram), portas com ID `V03_W`/`V03_E`, e o gerador valida o alcance de cada plataforma com A e J do M0 (desnível ≤ 35,9 px, vão ≤ 62,6 px). Mapa alinhado pelo piso em `docs/level_design/prologo_graybox_mapa.svg`.
- Pendente: nada testado em jogo com o Niketas (o alcance é checado só por cálculo); faltam as rampas da V01, o muro da P04, a água da P01, o recesso da V02 e os três estados da V03; as salas ainda não estão ligadas por `Passage`.
- Os tons cinza estão direto em `Color(...)` dentro do gerador. É exceção de graybox, não arte: trocar pela paleta quando entrar arte.

### M0: medição do controlador (2026-12-21)

- Cena `scenes/test/m0_saltos.tscn` (chão plano em y=288) e script `scripts/debug/m0_medicao_saltos.gd`, headless: `godot --headless --path . -s res://scripts/debug/m0_medicao_saltos.gd`.
- Medidas com a física atual de Niketas:
  - H (colisão do corpo): 58 px
  - corrida: 140 px/s
  - A (altura máxima, parado e em corrida): 51,3 px
  - J (distância horizontal, salto em corrida no chão plano): 89,4 px
- Limiares derivados (seção 2.1 do documento): iniciante vão ≤ 49 px e desnível ≤ 28 px; intermediário vão ≤ 63 px e desnível ≤ 36 px; difícil vão ≤ 76 px; corredor e plataforma ≥ 87 px.
- Limitação: J foi medido só em chão plano e com o botão segurado até o pouso. Não mede o pulo solto cedo nem o pulo da borda.

### Graybox ligado por Passage (2026-12-21)

- Cada sala P01–V04 agora tem Niketas, câmera de seguimento, HUD, marcadores `EntradaOeste`/`EntradaLeste` e `Passage` para a vizinha. A borda leste da V04 está fechada por parede até existir a M01.
- Teste `scripts/debug/prologo_travessia_test.gd`: ida P01→V04 e volta até P01 pelas passagens, 16 transições, tudo OK (o jogador é posto a 100 px da borda; não anda a sala inteira).
- Pendente: caminhada completa em tempo real por cada sala (a primeira tentativa estourou 5 min); catacumbas D01–D08, montanhas, povoado e Ócrida; entradas verticais (T/F) no gerador.
- Caminhada completa: `scripts/debug/prologo_caminhada_test.gd` (rodar com `--headless --fixed-fps 60`, leva segundos). Um robô corre cada sala de ponta a ponta e pula quando trava, P01→V04→P01: 14 travessias OK. Só cobre o corredor do piso; mezaninos, plataformas altas e o tabuleiro da V03 seguem validados só por cálculo. Atenção: o pulo precisa de `InputEventAction`; `Input.action_press("jump")` não dispara o jogador.

### Graybox das 24 salas (2026-12-21)

- `tools/levels/gen_prologo_graybox.py` gera as 24 salas: P01–P04, V01–V04, M01–M02, H01–H03, O01–O03 e D01–D08.
- Ligações: 15 horizontais na cadeia P01→O03, mais D01–D02, D03–D05 e D06–D04. Buracos (poços) ligam M02–D01, D02–D03, D03–D04, D06–D07 e D07–D08. Atalho de mão única D08→D01 (liberado pelo lado D08).
- M02 tem o buraco de D01 numa plataforma de 32 px (não no piso), porque a rota passa pelo piso.
- Validação de alcance das plataformas: tudo alcançável (desnível ≤ 35,9 px, vão ≤ 62,6 px). Verificação estática: 47 passagens, todas com cena de destino e marcador de chegada existentes.
- Caminhada completa das 16 salas da superfície (P01→O03 e volta): `scripts/debug/prologo_caminhada_test.gd`, 30 travessias OK.
- Pendente: a dungeon (D01–D08) ainda não foi percorrida em jogo; poços são só queda (sem escadas), e a arena D08 é vazia. Escadas, portões e os estados da V03 ficam para depois.
- Rota da dungeon: `scripts/debug/prologo_dungeon_test.gd`, 7 trechos OK: D01→D02→D03→D04→D06→D07→D08→D01 (o atalho). O robô cai nos buracos e chega pelo lado da saída horizontal, para não cruzar o próprio buraco. Antes, a chegada em D04 caía de volta sobre o buraco de D03.
- HUD de localização em cada sala (`scripts/ui/prologo_sala_hud.gd`): nome da sala no canto superior direito e mini mapa das 24 salas no canto inferior direito, com a sala atual destacada. Dados em `data/level/prologo_mapa.json`, gerados junto com as cenas. Nascimento do jogador agora escolhe um x sem buraco por perto (antes caía no buraco de D03 logo ao entrar).

### Comparação do graybox com o documento (2026-12-21)

Topologia (24 salas, tabela de conexões 3.2) e tamanhos em módulos já batiam. Corrigido por causa dos esboços 3.3:
- D03 (poço 1×3): agora é vertical de verdade. Entrada pelo topo, 28 patamares atravessáveis em ziguezague descendo (dá para subir de volta com o kit básico), saída F no piso para D04 e saída lateral E para D05 numa abertura parcial da parede, no patamar do 1º giro.
- D01: entrada pelo topo (borda alta com gatilho de subida para a M02). D08: acesso superior ao atalho para D01 (degraus até uma borda no canto direito, gatilho no alto) e entrada inferior vinda de D07.
- V01: rampas suaves de verdade (polígonos de colisão), mais o obstáculo baixo. O robô de caminhada passa por elas.
- Recessos opcionais no alto: P02 e V02. Galerias de O03 (uma de cada lado). Dois patamares em D02, plataformas intermediárias em D04, segunda reentrância em D06.
- "Subida" para outra sala agora é um gatilho acima de uma borda (o jogador pula): é a "escada" do graybox.

Ainda diferente do documento: P01 sem margem de água; P04 sem o muro; P03 com nichos só na arte (fundo da arcada); M02 sem o volume fechável G na saída E e com o acesso a D01 numa plataforma, não no poço do piso; M01 sem as duas rotas locais; H02 sem a torre/escada interna. Passagens do atalho: o portão G de D01/D08 não existe.

**V03 refeita (2026-12-21):** a ponte B (laje plana a 128 px do piso) agora é a rota principal, subida por escadas de 4 degraus nas duas margens largas. A camada L é o piso sob a laje, opcional, partida por um pilar central em dois bolsões com blocos de pedra seca. O caminhador sobe e desce a ponte (o robô passou a pular só junto ao degrau e a segurar o pulo). `sol()` ganhou o 7º campo `estrutura` (peça ignorada na validação de alcance).

## Referências abertas de cenário (2026-12-21)

Pasta nova `referencias_abertas/` (hoje `referencias/terceiros/`) (com `.gdignore`, o Godot não importa), copiada do pacote "Assets_Abertos_Via_Egnatia" trazido pelo dono. Só PNGs de packs **CC0**: Ansimuz (igreja e coleção: castelo, castelo escuro, cidade noturna), Stony Tiles 32 px, karsiori Mountains e Woods, Forest Pass. Origem, autores e links em `referencias_abertas/CREDITOS.md`; não exigem crédito.
- Uso: base de forma, material e composição. A arte final é redesenhada com as cores do jogo (a P01 segue as cores do cais V3, decisão do dono) e na escala do jogo; nada é ampliado nem recolorido direto para `assets/`. Os tiles do Ansimuz são de 16 px e não devem ser ampliados 2×.
- Fora: SeaHook (CC BY 4.0, exigiria crédito; as peças de madeira do cais serão feitas do zero), Kenney e Cam Tatz (não são pixel art), RottingPixels e carroça Pixor (estilo/vista).
- Lista de peças da P01 aprovada pelo dono: reaproveita o cais V3 e acrescenta navio mercante, prancha de desembarque, borda com água, degrau de cantaria, tábuas sobre estacas, arco da saída leste, muralhas de Dirráquio no fundo (camada nova sobre o céu e mar do V3) e amarras. Começa pelo navio.
- Navio mercante (peça 1) em RASCUNHO: `tools/sprites/elenco_v3/cais_p01.js` gera `assets/environment/cais_p01/navio_mercante.png` (264x124, cores do cais V3 via rampas da paleta de `raster.js`, contorno colorido automático). Casco cortado 6 px abaixo da linha d'água: a faixa de água da frente (peça 3) cobre o resto. Três rodadas de revisão; captura em `docs/screenshots/p01_navio_x3.png`. Ainda não está em nenhuma cena.
- Peças 2 e 3 em RASCUNHO, no mesmo gerador: `prancha.png` (88x28; do convés, antes da cabine, ao topo do cais), `cais_borda.png` (16x72; encaixa à esquerda da cantaria, coroamento saliente com contraluz, faixa molhada) e `agua_frente.png` (4 quadros de 64x48 que repetem em x; topo da faixa 28 px abaixo do chão, cobre o fundo do navio). Cores novas no gerador: rampas `cantaria`, `mar` e `reflexo`, tiradas de `cais_jogavel.js`. Montagem de teste (não é cena): navio em x = -24, prancha em (150, chão-24), cais a partir de x = 232. Captura: `docs/screenshots/p01_chegada_x3.png`.
- Peças 4 a 6 em RASCUNHO: degrau de cantaria (meio de 64 que repete + pontas), tablado de tábuas (borda de 32 que repete, estaca com linha d'água a 30 px, escora) e `arco_leste.png` (96x128; fiadas alinhadas com a cantaria, para o muro continuar com `cantaria.png` por cima e dos lados; no vão, fachada de casa com janela acesa). Captura: `docs/screenshots/p01_saida_x3.png`. Restam as muralhas de fundo (7) e as amarras (8).
- Peças 7 e 8 em RASCUNHO, mais a quina do muro: `muralhas.png` (640x64, L3; muralha e torres só de x = 372 à borda e de 0 a 52, para deixar mar, sol e colinas livres; tons da cidade do ceu_mar, um degrau mais claros), `amarra.png`/`amarra_longa.png` e `muro_quina.png`. Com isso as 8 peças da lista da P01 existem.
- Montagem de teste da sala inteira (1280 px): `tools/sprites/elenco_v3/previa_p01.py`. Navio atrás do tablado de tábuas a oeste (Niketas nasce no tablado, ao pé da prancha), cantaria a partir de x = 160, degrau de 384 a 640 (como no graybox), props do cais V3 espalhados e o muro com o arco a partir de x = 1184. Capturas: `docs/screenshots/p01_montagem_{oeste,leste}_x3.png`. Ainda não é cena: a `P01_cais.tscn` continua graybox.

### P01 com arte na cena (2026-12-21)

- `tools/levels/gen_prologo_graybox.py` ganhou a camada `ARTE` (hoje só `arte_p01`). A colisão da sala é a mesma do graybox; o cinza some e entram os sprites, na mesma montagem da prévia: fundo `ceu_mar` em `Parallax2D` (0.4, descido `f - 288` px para o pé escuro do abismo não aparecer acima do cais, com a faixa de cima na cor do topo do céu), muralhas em outro `Parallax2D` (0.45), navio atrás do tablado, água animada, cantaria em `Sprite2D` com `region` repetida, degrau sobre o sólido do graybox (384..640), muro com o arco e props do cais V3. Continua: edite o gerador, não a cena.
- `scripts/level/frame_cycler.gd` (`FrameCycler`): avança o `frame` dos `Sprite2D` filhos a `fps` (água a 6 FPS).
- Capturas no Godot: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- p01` → `docs/screenshots/p01_cena_{chegada,degrau,guindaste,arco}_x3.png`.
- Testes depois da troca: `movement_test` 42/0, `passage_test` OK, `prologo_travessia_test` OK.
- Pendente na P01: marinheiro e guarda (NPCs), luz/`CanvasModulate`, o pé da prancha cai atrás do Niketas no nascimento.
- O dono jogou a P01 e aprovou como está (2026-12-21); quer dar retoques mais adiante. Próxima sala com arte: P02 (Armazéns), primeiro interior.


## Papa e Patriarca: base de sprite (2026-12-21)

- Gerador novo por partes: `tools/sprites/clero/gen_clero.py` (Python + PIL). Usa as rampas da paleta do elenco V3 (lida de `raster.js`), célula 96x80, pés na linha 79, proporções do Niketas (cabeça ~9 px, rosto 7 px). Cada quadro redesenha as partes a partir de um esqueleto (respiração, passo, braço); nada é esticado. `_e` espelhado no gerador.
- **Papa** (Roma, 1064): camelauco branco cônico com aro de ouro (sem tiara, que é do séc. XIV), casula vermelha em sino, alva branca, pálio com cruzes, sapatos vermelhos, barba branca curta, férula. 75 px com o gorro. `livre` = mãos juntas.
- **Patriarca** (Constantinopla, 1064): cabeça descoberta (sem mitra, que é pós-1453), cabelo e barba longos, felônio índigo com cruzes de ouro (polystaurion), omofório branco com cruzes, sticharion marfim com galões, báculo em tau. 70 px com o báculo, 68 sem. `livre` = Evangeliário de ouro no peito.
- Animações: `idle` (6 q., 6 FPS), `walk` (8 q., 8 FPS) e `bless` (8 q., 8 FPS), em `assets/characters/<nome>/anim/`, manifestos `data/animations/papa.json` e `patriarca.json`. Ainda não estão em nenhuma cena.
- Prévias: `docs/screenshots/clero_estatico_x6.png` (ao lado do Niketas) e `clero_base_x3.png` (todas as folhas).
- Rodada 2 (refino no código): cabeça, mãos e Evangeliário viraram mapas ASCII (`PAPA_HEAD`, `PATRIARCA_HEAD`, `HANDS`, `LIVRO`) com perfil de rosto (sobrancelha, olho, nariz, orelha); antebraço em outra veste (manga da alva no Papa, epimanikia de ouro no Patriarca); dobras da casula e do felônio caem do braço em diagonal; sombra sob o braço e barra escurecida; valores mais escuros, perto do elenco.
- Status RASCUNHO: silhueta, figurino e escala funcionam, mas o acabamento (rosto, mãos, dobras) fica abaixo do elenco pintado. Caminho natural: usar estes PNGs como guia de pose e proporção para uma ilustração em alta, reduzida pelo pipeline do V3.

### P04 (Portão de Dirráquio) com arte na cena (2026-12-21)

- Mesmo padrão da P01: gerador Node `tools/sprites/elenco_v3/portao_p04.js` → `assets/environment/portao_p04/` (11 peças, cores do cais V3, mais as faixas do céu do `ceu_mar` e a rampa de ferro do elenco), montagem de teste `previa_p04.py` e `arte_p04()` no `gen_prologo_graybox.py`. A colisão é a do graybox; nada mudou na geometria.
- Leitura da sala: a muralha em corte. Os três degraus do graybox (96..384) viram a escada de cantaria encostada na face de dentro (um tom mais escura, fica atrás do jogador); a plataforma alta (384..576, y 576) é o adarve sobre o túnel do portão, com parapeito na borda de fora e a torre do portão atrás (ameias, seteiras, janela da guarda acesa, estandarte). No túnel: grade levadiça erguida, lanterna do cais V3 e a folha do portão aberta encostada. Fora (576..640): estrada de terra, marco miliário da Via Egnatia, colina com ciprestes. Fundo numa peça só (640x768, a sala tem a largura da tela, então sem parallax): fim da tarde, sol baixo atrás da cidade (cúpula, torre sineira, casas com janelas acesas), serras da Candávia subindo a leste.
- Props: carroça nova (comboio do EV03) a oeste; barril e saco de grãos do cais V3 ao pé da escada. `portao_fechado.png` (folha de lado) existe para o estado fechado do EV02, ainda fora da cena.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- p04` → `docs/screenshots/p04_cena_{chegada,escada,adarve,tunel,saida}_x3.png`. Teste: `prologo_travessia_test` OK.
- Com isso a P04 deixa de estar "sem o muro" (ver a comparação acima).
- Pendente na P04: guardas (NPCs), portão fechado até o EV02, luz/`CanvasModulate`. A carroça encosta no primeiro degrau por trás.

### P02 (Armazéns) com arte na cena (2026-12-21)

- Lista de peças aprovada pelo dono. Gerador novo `tools/sprites/elenco_v3/cais_p02.js` (mesmo padrão de `cais_p01.js`: rampas do cais V3, `selout`, nenhuma cor fora das rampas; acrescenta a rampa `ceu` com as faixas do ceu_mar) → 16 PNGs em `assets/environment/cais_p02/`. Lista e tamanhos em `ASSET_LIST.md`.
- `arte_p02()` em `tools/levels/gen_prologo_graybox.py`. A colisão continua a do graybox e o tamanho da sala não mudou (1280x768, piso em y = 704). Leitura: interior de armazém com o telhado no alto (forro e tesouras, linha em y = 300, pendurais em 64 + 192k), parede de cascalho, três janelas altas (x 160, 544, 928) com feixes de luz que descem 0.42 px por linha e param na primeira superfície (o gerador calcula a altura e corta com `region`; `modulate` alfa 0.3). Os patamares, o mezanino e o recesso viram tablados sobre esteios (esteio na ponta oeste de cada tablado e na leste quando nada continua dali; a cada ~128 px no mezanino, com escoras), guarda-corpo de ripas no fundo do mezanino e do recesso. Paredes de cantaria nas pontas com o portal de arco: só a metade de dentro aparece, com o céu do entardecer no vão.
- Props: estantes sob o mezanino e uma em cima; caixas do cais V3 em 30%B (só decoração, a passagem fica livre); talha pendurada na tesoura do meio; duas lanternas de parede. O recesso (75%U, x ≈ 960) fica livre para o item opcional, que ainda não existe.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- p02` → `docs/screenshots/p02_cena_{entrada,caixas,mezanino,recesso,saida}_x3.png`.
- Testes depois da troca: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`, `prologo_caminhada_test` e `prologo_dungeon_test` OK.
- Pendente na P02: item opcional no recesso, luz/`CanvasModulate` de interior, a parede ainda mostra a repetição dos remendos de reboco (peça de 256 px).

### P03 (Praça) com arte na cena (2026-12-21)

- Mesmo padrão da P01. Gerador das peças: `node tools/sprites/elenco_v3/praca_p03.js` → `assets/environment/praca_p03/`. Usa as cores do cais V3 (rampas de `cais_p01.js`, mais `frio` e `azul`, também da paleta de `raster.js`).
- Peças novas (RASCUNHO): lajeado (`lajes_topo`), portal do armazém a oeste com o muro (`portal_oeste`, `muro_oeste`), arcada (`arcada_vao` repetido e `arcada_fim`), `nicho` com ícone e velas, `estandarte` (8 quadros, 8 FPS), `banco`, `patamar`, bagagens (`bau`, `fardos`) e `fachadas` (casario em parallax 0.7, com uma abertura para o porto).
- `gen_prologo_graybox.py` ganhou `arte_p03`. A colisão não mudou. Oeste: portal da saída para a P02 e o descanso (oratório do cais e banco, 20%). Meio: o patamar (448..576) virou tribuna de pedra. Leste: arcada de 5 vãos (640..1134) com dois nichos, estandartes e as bagagens das delegações (55–75%), e a carroça de mão junto à saída para a P04. O marco miliário ficou só na P04 (fora do portão), que chegou junto pelo merge com o `main`. Céu e mar do cais V3 ao fundo, como na P01.
- Os **nichos** do documento entraram só como arte, no fundo da arcada. A rota e a geometria são as mesmas.
- `FrameCycler` aceita `metadata/frame_offset` por sprite, para os estandartes não balançarem juntos.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- p03` → `docs/screenshots/p03_cena_{portal,oratorio,patamar,arcada,leste}_x3.png`.
- Testes: `movement_test` 42/0, `passage_test` OK, `prologo_travessia_test` OK, `prologo_caminhada_test` OK (atravessa a P03 nos dois sentidos).
- Pendente na P03: NPCs (delegações, capelão), o gatilho do EV02 e o checkpoint `CP_P03`; luz/`CanvasModulate`; o oratório é só decoração (não é o descanso de verdade); os bancos somem um pouco na sombra da arcada; os fardos leem mal em 1x; o casario está chapado (sem textura de reboco).

## Sons do jogador: golpes e passos (2026-12-21)
- `tools/audio/gen_sfx.py` (só stdlib) sintetiza 15 WAV mono 16 bits em `assets/audio/sfx/`: 4 passos de bota em
  pedra, golpes `golpe_1..3` (o terceiro mais pesado) e `golpe_aereo`, `acerto_carne`, `acerto_bloqueado`,
  `defesa_bloqueio`, `defesa_aparo` (clangor longo), `pulo`, `aterrissagem` e `esquiva`.
- `PlayerAudio` (`scripts/player/player_audio.gd`), criado pelo `Player` em `_ready` (`player.audio`), com 6 vozes.
  Passos nos quadros 0 e 4 do ciclo de WALK/RUN (o contador anda mesmo com a pose PROVISÓRIA; mais baixos ao
  andar), sem repetir o mesmo passo seguido. Golpe quando a hitbox liga; impacto em `hitbox.landed`; pulo,
  aterrissagem (mais alta se pesada) e esquiva por `state_changed`; `receive_hit` chama `on_hit_received`
  (apanhou, defendeu, aparou). Tom sorteado ±5–10%. `audio.history` guarda os últimos sons para teste.
- Verificado em headless: andar/correr 1,5 s + 1 s = 9 passos; combo, pulo, aterrissagem e esquiva tocam na ordem.
  Testes: movimento 42/0, Fase Beta 1 16/0, passagem OK.
- Pendente: ouvir e ajustar volumes; superfícies (madeira do cais, água); sons do Reanimado, do portão e da chave.
- Música nos mapas do Prólogo e no Castrum: `Music` escolhe pelo prefixo do arquivo (D = Dies irae; P/H/O = Kyrie; V/M e castrum = Phos Hilaron).

### 2026-12-21: Ícone do oratório
- `oratorio.png` (gerado por `tools/sprites/elenco_v3/cais_jogavel.js`): o painel genérico virou um ícone
  bizantino de verdade, um Cristo Pantocrator em busto (24x34 px) com moldura de madeira e filete vermelho, fundo de ouro,
  nimbo cruciforme, IC XC, mão abençoando, Evangelho, quíton vermelho com clavo e himácio azul. Lamparina
  de vidro vermelho no altar. Vale para o cais jogável, a Fase Beta 1 e a P03.
- O ícone de São Miguel danificado (lista de assets) continua pendente; este é o oratório comum.

## Fonte bitmap do texto (2026-12-21)

- A DejaVu vetorial a 8 px na tela 640x360 trocava "o" por "a", comia espaços e acentos ("ícone" virava "kone").
- Nova fonte **Imago Pixel** desenhada pixel a pixel em `tools/fonts/gen_pixel_font.py` (BMFont): maiúsculas de 7 px, minúsculas de 5 px, acentos do português compostos, ç, setas, travessões, ·, ×, …, º e °. 134 glifos.
- É a fonte padrão do projeto; o HUD e o diálogo usam ela; o rótulo do Prólogo passou de 10 para 8 px (escala 1:1).
- Conferido nas capturas `beta01_*`: diálogo nítido e com acentos.
- Pendente: ², ≤ e ≥ não têm glifo (só aparecem em comentários hoje).


### 2026-12-21: Personagens no Prólogo (P01 e P03)
- `tools/levels/gen_prologo_graybox.py` ganhou `NPCS`: personagens do elenco V3 com conversa
  (`Interactable`) nas posições da tabela da seção 5 do documento do Prólogo, apoiados no degrau ou
  no bloco que estiver embaixo (`chao_em`). Nó `Personagens` em cada sala.
  - P01 Cais: Eirene a 35% (no degrau, no lugar do "marinheiro", que não tem sprite) e Rurik como
    guarda a 78%.
  - P03 Praça: Guillaume (escolta latina) a 42%, Anselmo (religioso latino) a 60% e Theodoros
    (religioso bizantino) a 72%, com as falas do EV02 adaptadas.
- As falas são rascunhos; os nomes e papéis dos acompanhantes ainda dependem de aprovação do dono.
  Papa e Patriarca ficaram de fora (são da cinemática EV00, não de Dirráquio). P04 continua sem NPCs.
- Testes `prologo_caminhada_test` e `prologo_travessia_test` passam (rodar com `--fixed-fps 60`,
  senão o teste anda em tempo real). Capturas `p01_cena_*` e `p03_cena_*` refeitas.

### 2026-12-21: Trailer vertical do Prólogo (reels, vídeo conceitual)
- `scripts/debug/trailer_prologo.gd`: roteiro gravado no Godot, tela 360x640 (x3 = 1080x1920). Faixa de cima com título
  da cena, jogo num quadrado 360x360 (SubViewport), faixa de baixo com legenda ou diálogo em máquina de escrever, tudo na Imago Pixel.
  Aviso "VÍDEO CONCEITUAL · JOGO EM DESENVOLVIMENTO" fixo no topo, cartela de abertura e repetido no fim.
- Ordem: aviso → Papa (Roma) e Patriarca (Constantinopla) com a animação `bless` → P01 (Eirene, Rurik) → P02 (corrida e saltos)
  → P03 (Guillaume, Anselmo, Theodoros, virados para o Niketas só no trailer) → P04 (combo no adarve) → Reanimado, Almanasianos,
  Devotanos e Kenosianos (sprites estáticos 3x) → combate real com o Reanimado com IA → título.
- Montagem: `tools/trailer/montar_trailer.sh` (grava, junta SFX do Movie Maker, Kyrie e Dies irae, gera
  `docs/trailer/imago_dei_prologo_reels.mp4`, ~65 s, H.264 60 FPS). O Movie Maker só fixa o passo e grava o áudio; os quadros
  são salvos pelo script, porque ele grava no tamanho base do projeto (640x360).
- Notas: em script `-s` não dá para tipar `Player` (compila antes dos autoloads); a entrada do buffer precisa de
  `SubViewport.push_input`; `_walk_to` para (ou pula) quando o Niketas encosta numa parede, em vez de andar no lugar.
  Os números de dano não aparecem (vão para a cena atual, fora da SubViewport).

### 2026-12-21: Redesenho do Papa e do Patriarca
- Novas matrizes ilustradas em `tools/sprites/clero/Matrizes/`, com anatomia adulta, vestes volumosas, rostos e mãos definidos. Papa com casula bordô e férula; Patriarca com felônio índigo, barba longa, Evangeliário e báculo em tau.
- O gerador `tools/sprites/clero/gen_clero.py` rasteriza cada pose na paleta V3, em células 96x80 com pés na linha 79. Alturas de repouso: 74 px (Papa) e 69 px (Patriarca).
- 20 PNGs substituídos: poses livres/equipadas e folhas idle (3 poses originais, 6 quadros), walk (4 poses originais, 8 quadros) e bless (3 poses originais, 8 quadros), para ambas as direções. Manifestos preservam contagem, FPS e pivô.
- Prévias ampliadas atualizadas em `docs/screenshots/clero_estatico_x6.png` e `clero_base_x3.png`; dimensões, transparência, apoio no chão e espelhamento verificados em todos os quadros. Revisão visual do dono pendente.

### 2026-12-21: V01 (Estrada florestal) com arte, primeiro kit do Vale
- Lista de peças e rampa nova `folha` aprovadas pelo dono. Gerador `tools/sprites/elenco_v3/vale_v.js` (mesmo padrão
  de `portao_p04.js`; cores do cais V3 + `folha`) → 20 PNGs em `assets/environment/vale_v/`. Lista em `ASSET_LIST.md`.
- `arte_v01()` em `gen_prologo_graybox.py`. A colisão não mudou. Continua a saída da P04 (fim de tarde, estrada de terra,
  ciprestes): três `Parallax2D` (céu e serras 0.3, colinas 0.5, linha de copas 0.75), outeiro e tronco caído sobre os
  sólidos do graybox, árvores e miúdos atrás do jogador. A classe `Arte` ganhou `na_frente()`: nó `Frente` escrito depois
  do Niketas (capim escuro preso à borda de baixo). Caixa de suprimento a 80% é só a `caixa_pequena` do cais V3.
- Copas sombreadas pela forma da copa inteira (`global` em `copa()`), com contraluz de oeste; sem isso cada disco vira uma bolha.
- Prévia `previa_v01.py` → `docs/screenshots/v01_montagem_*.png` e `v01_pecas_x3.png`. Capturas no Godot:
  `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- v01` → `v01_cena_*_x3.png`.
- Testes: `movement_test` 42/0 (rodar **sem** `--fixed-fps`: com ele dá 6 falhas falsas no combate), `passage_test`,
  `prologo_travessia_test` e `prologo_caminhada_test` OK.
- Pendente na V01: E01 (sem sprite) a 43%, caixa de suprimento sem pickup, cruz pequena demais, chão abaixo da estrada
  chapado (terra.png da P04), folhas sem animação. Próximo no kit: V02 (ruínas baixas: cantaria gasta + este kit).


### 2026-12-21: Caminhada do clero
- Papa e Patriarca receberam novo ciclo `walk` com oito poses distintas a 8 FPS (contato, apoio, passagem e elevação), com balanço das vestes e do báculo. Matrizes novas `papa_walk.png` e `patriarca_walk.png`.
- Quatro folhas de animação atualizadas, mantendo células 96x80 e pivô (48,79). Verificadas transparência, apoio no chão, oito poses únicas e reprodução do ciclo em ambas as direções pelo `SpriteAnimator` no Godot 4.8 headless.
- Prévia animada em `docs/screenshots/clero_walk.gif`.

### 2026-12-21: Povoado (H01–H03) com arte na cena
- Sala mais barata até aqui: **nenhuma peça nova**. `arte_h01/h02/h03()` em `gen_prologo_graybox.py` montam o que já
  existia: `ceu_mar` em parallax (o lago de Ócrida com a cidade ao fundo), madeira da P02, fachadas e telhado da P03,
  terra, escada, porta e carroça da P04 e props do cais V3. A colisão é a do graybox.
- Os tablados da P02 viraram a função `tablados()` (a P02 sai idêntica) e o `Arte.sprite` ganhou `src` para recortar
  um pedaço da textura (o telhado é a faixa de telhas da `arcada_vao`; a H01 usa só um recorte das fachadas).
- H01: estrada de terra à beira do lago, cercas de ripas (o guarda-corpo da P02), barranco de terra no degrau do
  graybox, marco miliário, carroça e cestos de peixe; as primeiras casas aparecem a leste em parallax 0.8.
- H02: escada de pedra da P04 nos três degraus largos, escadinha de madeira e a varanda de uma casa de pedra com
  telhado e janelas; sob a varanda, a porta, o nicho com o ícone e cacos no chão; mercado com duas barracas a leste.
  **EV17 (rascunho):** o pregador (sprite do Devotano) a 58% e Guillaume a 45%, como companheiro. A fala do
  morador entrou na conversa do pregador (o morador não tem sprite). `NPCS` aceita cenas fora de `characters/`
  (`"enemies/devotano"`).
- H03: duas casas em corte (as "reentrâncias"): parede de cascalho, forro e tesouras, escadinha interna e sobrado
  (oeste 0..400, leste 632..1168), prateleiras e mantimentos; o lugar do item opcional (80%U) fica livre. Barraca do
  comerciante entre as casas e o marco da estrada para Ócrida.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- h01 h02 h03` →
  `docs/screenshots/h0{1,2,3}_cena_*_x3.png`. Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`
  e `prologo_caminhada_test` (atravessa H01–H03 nos dois sentidos) OK.
- Pendente: sprites de civis (morador, civil que reage, comerciante e os civis da H01), a imagem danificada, o
  evento EV17 de verdade (hoje são só conversas, sem gatilho nem bloqueio do M02→H01), o item opcional da H03 e
  luz/`CanvasModulate`.
- **Casario rural** (primeira peça própria da área, a pedido do dono): `node tools/sprites/elenco_v3/povoado_h.js` →
  `assets/environment/povoado_h/casario_rural.png` (640x144, L4, repete em x, dá a volta na borda). Povoado da Macedônia
  bizantina: térreo de pedra seca, sobrado de taipa caiada com enxaimel saliente, telhado de quatro águas de telha canal,
  galerias de madeira com panos no parapeito; igrejinha de nave única com abside, fiadas de tijolo e campanário de
  empena; pomar, ciprestes, meda de palha, cerca de vime e muro seco. Substitui as fachadas da P03 nas três salas.
  Primeira versão com a pedra nos tons `longe` sumia contra o lago; a pedra passou para a rampa `pano` (mais escura
  que o reboco) e a folhagem desceu um degrau. Travessia, caminhada e passagem OK.
- **Casa da varanda da H02 em escala jogável** (mesmo gerador, cores da camada jogável): `pedra_seca` (térreo, 64x64),
  `sobrado` (taipa caiada com enxaimel, 128x144, mãos-francesas espelhadas), `beiral` (telha canal de frente, 64x28),
  `janela_rural` e `porta_rural`. Trocam a cantaria, o telhado da arcada, as janelas da P02 e a folha do portão da P04
  na H02. Janelas no meio dos vãos, longe dos esteios (x 560, 752, 880). Primeira passada com reboco claro e
  chapado demais e vime em grade; ficou um tom abaixo, mais escuro sob o beiral, com um remendo irregular só.
  Capturas `h02_cena_*_x3.png` refeitas; travessia e caminhada OK.
- Pendente na casa: o remendo de vime se repete a cada 128 px (4 vezes na fachada); a parede não tem quina nas pontas.

### 2026-12-21: Integração do clero no Godot
- Cenas reutilizáveis `scenes/characters/papa.tscn` e `patriarca.tscn`, com `SpriteAnimator` e `idle` automático. A configuração `autoplay` é opcional; os animadores existentes continuam usando suas máquinas de estados.
- No trecho de Roma e Constantinopla de `scripts/debug/trailer_prologo.gd`, as cenas entram por lados opostos, caminham até o centro durante um ciclo completo e executam a bênção. A duração do trecho foi preservada.
- Verificado no projeto com Godot 4.8 headless: cena real, oito quadros percorridos durante o deslocamento e transição para bless, sem placeholders; a sequência completa de Roma e Constantinopla executou.

### 2026-12-21: V02 (Ruínas da estrada) com arte
- Peças de ruína acrescentadas a `tools/sprites/elenco_v3/vale_v.js` (calcário antigo na rampa `pano`, com musgo e lascas):
  `mureta`, `portico`, `escadaria`, `muro_arco`, `coluna_quebrada`, `tambor`, `capitel`. Funções novas `alvenaria()`,
  `lascas()` e `coluna()`, reaproveitáveis na V04.
- `arte_v02()` em `gen_prologo_graybox.py`; a colisão não mudou. A plataforma U é o entablamento de um pórtico (passa-se
  por baixo, entre as colunas); os degraus e o recesso no alto são o topo de um muro em ruína com um arco; os degraus que
  descem viram escadaria. Fundos da V01 descidos `f - 320` px, com `ColorRect` da cor do topo do céu atrás.
- Prévia `previa_v02.py`; capturas `capture_prologo.gd -- v02` → `v02_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`, `prologo_caminhada_test` e `prologo_dungeon_test` OK.
- Pendente na V02: E01 (35%) e E02 (72%U) sem sprite, item opcional (90%U); a parte de cima da sala é só céu
  (vista do recesso); a escadaria e o muro são maciços, mas o jogador passa por trás deles no piso (degraus atravessáveis,
  como na P04). Próximo: V04 (ruínas elevadas, mesmo kit), deixando a V03 (ponte, três estados) por último.

### 2026-12-21: V04 (Ruínas da encosta) com arte
- Peças da vigia em `vale_v.js` (calcário da V02; função nova `vaoArco()`): `escada_sobe`, `muro_passagem`,
  `arco_ligacao`, `torre_vigia`. `arte_v04()` em `gen_prologo_graybox.py`; a colisão não mudou. Os degraus viram escada
  maciça, a plataforma 352..672 é o topo de um muro com dois arcos no pé, o degrau 672..768 é um arco de ligação e a
  plataforma alta é o topo da torre: o mirante (78%), com um capitel caído que lê como braseiro.
- Os fundos do Vale passaram para `fundos_vale()` (V01, V02 e V04); as cenas da V01 e da V02 saíram idênticas.
- Prévia `previa_v04.py`; capturas `capture_prologo.gd -- v04` → `v04_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`, `prologo_caminhada_test` e `prologo_dungeon_test` OK.
- Pendente na V04: E02 (40%) e E01 (68%U) sem sprite; gatilho do EV05 no mirante (82%U) e o volume E fechado até a defesa;
  a torre é uma parede grande e lisa (pede mais variação); acima do mirante, só céu. Falta no Vale só a V03 (ponte, três estados).


### 2026-12-21: Catacumbas D01–D07 com arte (kit A06)
- Kit A06 novo em `tools/environment/catacumbas_a06.py` (Python, cores só de `palette.py`, como manda a regra do
  cenário): 40 peças em `assets/environment/catacumbas_a06/` (pedra úmida, lóculos, ossuário, teto de rocha, piso,
  lajes, degraus, pilares, arcos, grades, celas, correntes, velas e candelas animadas, halo aditivo, props da D05–D07).
  Lista em `ASSET_LIST.md`.
- Montagem em `tools/levels/arte_catacumbas.py`, ligado ao `gen_prologo_graybox.py` por duas linhas (`instala`), num
  arquivo à parte porque outras sessões editam o gerador ao mesmo tempo. `arte_catacumba()` lê a colisão do graybox
  e põe: parede, teto com as bocas das subidas, meio arco nas saídas abertas, pilastra nas paredes fechadas, piso com
  os buracos, escadas de alvenaria (degraus encadeados), lajes com pilares, blocos. Cada sala só lista faixas e props.
  A colisão não mudou.
- D01 (boca com luz da superfície, feixe e corrente até o patamar, portão do atalho fechado com degraus no escuro,
  descanso com nicho e velas), D02 (lóculos, ossário, velas de aviso no buraco), D03 (lajes salientes em ziguezague,
  arco para a D05 no 1º giro), D04 (parede de ossos e galerias recuadas), D05 (fissura, esconderijo, vela de indício),
  D06 (celas com grade ou porta, argolas, trapos, palha), D07 (colunas, panos e mesa ritual com símbolo fictício).
  A D08 fica cinza até o B01.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd [-- d02]` →
  `docs/screenshots/d0X_*_x3.png`. Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test` e
  `prologo_dungeon_test` OK.
- Pendente: inimigos, itens e o B01; os estandartes da D07 ficam altos e quase não aparecem; a repetição da parede
  ainda se nota nas salas largas.
- **Ambientação "breu e vela"** (escolha do dono, mesmo dia): rampas novas `cripta` (pedra jogável, verde-musgo) e
  `cripta_fria` (fundo) em `palette.py`, com duas cores-base novas (`breu_cripta`, `pedra_cripta`); o kit foi
  recolorido com elas. Cada sala D ganhou `CanvasModulate` quase preto (`cripta[1]`) e uma `PointLight2D` âmbar
  (`fogo[2]`) por vela e candela, tremendo em degraus a 8 FPS (`FlickerLight`, `scripts/level/flicker_light.gd`;
  grupos `dynamic_lights` e `night_lights`). Os halos pintados saíram. Luzes frias fixas na boca da D01 (superfície)
  e na fissura da D05. Uma luz fraca e fria segue o Niketas (`FollowNode`, `scripts/level/follow_node.gd`) para ele
  não sumir no breu. Na D03 há velas a cada quatro lajes, para a descida se ler; na D07, na escada e no mirante.
  Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test` e `prologo_dungeon_test` OK.

### 2026-12-21: Caminhada dos cinco personagens restantes
- Guillaume, Rurik, Eirene, Anselmo e Theodoros têm oito poses de caminhada equipada a 8 FPS nas duas direções. Matrizes ilustradas em `tools/sprites/elenco_v3/Matrizes/walk_*.png`, rasterizadas por `gen_walk.py` na paleta V3, mantendo células 96x80 e pés na linha 79.
- Folhas em `assets/characters/<nome>/anim/` e manifestos em `data/animations/`. As cenas dos cinco personagens usam a propriedade opcional `walking` de `PixelCharacter`; a vitrine do cais (`cais_provisorio.tscn`) alterna a caminhada com W ou botão Andar, com equipamento ativo.
- Validação no Godot 4.8: oito quadros em ciclo, troca de direção e retorno às poses estáticas para os cinco personagens. Prévia em `docs/screenshots/elenco_walk.gif` e `elenco_walk_x3.png`.

### 2026-12-21: V03 (Ponte do Genuso) com arte, só o estado da ida
- Decisão do dono: por ora só V03_ANTES. Peças em `vale_v.js`: `ponte`, `aterro_oeste`, `aterro_leste`, `pedras_secas`,
  `cascalho_topo`, `rio` (4 quadros, `frame_cycler` a 4 FPS) e `juncos`; rampas `mar` e `reflexo` do cais V3 no gerador.
  O `selout` copia em laço (o `splice(...novo)` estourava a pilha em imagens grandes).
- `arte_v03()` em `gen_prologo_graybox.py`; a colisão não mudou. Leitura: o piso é o leito seco do rio (camada L, pedras
  secas sobre os blocos); a estrada sobe por aterros com degraus de pedra ao tabuleiro da ponte romana de dois arcos; o
  pilar central cobre o sólido de estrutura; o rio estreito corre ao fundo sob os arcos.
- Comboio no tabuleiro: duas carroças da P04 e carga do cais V3 (20–65%), no nó `Arte/Comboio` (para trocar pelas variantes
  depois). NPCs em `NPCS["V03"]` com falas do EV04: Anselmo (36%), Theodoros (56%) e Guillaume como comandante (65%).
  `NPCS` aceita um 6º elemento opcional, o chão (aqui y = 576), porque `chao_em()` só olha até 100 px acima do piso.
- Prévia `previa_v03.py`; capturas `capture_prologo.gd -- v03` → `v03_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`, `prologo_caminhada_test` e `prologo_dungeon_test` OK.
- Pendente na V03: estados ATAQUE e APÓS (variantes de arte e lógica), animais do comboio, checkpoint `CP_V03`, item
  opcional do ramal L (50%), gatilhos do EV04/EV06. Com isso as quatro salas do Vale têm arte (rascunho).

### 2026-12-21: M01 (Subida) e M02 (Desfiladeiro) com arte
- Lista aprovada pelo dono: hora azul (sol posto, fio laranja no horizonte, estrelas, névoa) e rocha fria na rampa `ferro`
  do elenco, sem cor nova. Gerador `tools/sprites/elenco_v3/montanha_m.js` → `assets/environment/montanha_m/` (22 peças).
  A rocha natural usa facetas de Voronoi (células 44x26) iluminadas de cima/oeste; o mesmo `rocha()` com tons de névoa faz
  o paredão ao longe da M02.
- `fundos_montanha()`, `chao_trilha()`, `arte_m01()` e `arte_m02()` em `gen_prologo_graybox.py`; a colisão não mudou.
  Fundo, serras com pinheiros, névoa translúcida (`modulate` 0.35) e pinhal em parallax 0.3/0.5/0.6/0.8.
- M01: os degraus 128..416 são terraços de rocha; os degraus de 32 sobem por blocos empilhados à laje saliente do platô
  (672..928), com raízes pendendo e a rota de baixo passando sob ela. Rastros do EV08 a leste: pegadas na trilha e um
  farrapo vermelho na árvore seca junto à saída.
- M02: paredão da garganta em parallax 0.7 cobrindo o céu; escadaria talhada na rocha sobre os degraus e a plataforma; portal
  antigo de pedras toscas, verga rachada, sem símbolos, na face do penhasco (1056..1120, entrada do poço da D01, soleira no
  nível da plataforma). A 70%, as pegadas terminam junto a uma lanterna caída. Pedregulhos ao lado da saída leste, sem bloquear.
- Prévia `previa_m.py` → `m01_/m02_montagem_*` e `m_pecas_x3.png`; capturas `capture_prologo.gd -- m01 m02` →
  `docs/screenshots/m0{1,2}_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `passage_test`, `prologo_travessia_test`, `prologo_caminhada_test` e `prologo_dungeon_test` OK.
- Pendente nas Montanhas: o desmoronamento que bloqueia a saída leste da M02 (estado do evento), inimigos, gatilho do
  ponto de investigação, as pegadas são discretas (conferir em jogo se leem).
- Revisão (mesmo dia): o pé da rocha escurece faceta a faceta, sem o pontilhado granulado; o paredão da M02 virou lajes
  em pé (lê como penhasco, não calçada), desceu 60 px para mostrar o céu e perdeu as linhas soltas; a névoa virou bancos
  macios; o brilho da hora azul subiu e aparece entre os picos; sem as linhas compridas na encosta; pegadas mais escuras;
  lanterna maior (26x15), ainda acesa, com brilho no chão; o portal vem antes da escadaria (sem a costura). Testes de novo OK.



### O01 (Portão urbano de Ócrida) com arte na cena (2026-12-21)

- Pesquisa histórica de Santa Sofia e lista de peças de O01–O03 em `contexto/arte/ARTE_OCRIDA.md`, aprovada pelo dono. Ordem: O01 → O02 → O03.
- Gerador novo `tools/sprites/elenco_v3/ocrida_o01.js` (4 peças, cores do cais V3) e montagem em `tools/levels/arte_ocrida.py`,
  ligada ao `gen_prologo_graybox.py` por `instala(globals())`. Fica fora do gerador principal para não disputá-lo com as outras salas.
  A colisão é a do graybox.
- Leitura da sala: a oeste, a face de dentro da muralha. O jogador chega pelo arco da torre do portão; os quatro degraus do graybox
  viram a escadaria pública até a porta da escada da muralha. A guarita fica ao pé da escadaria, onde ficará o guarda (32%B). A leste,
  a rua em nível com o casario na colina (fortaleza no alto, igreja com cúpula) e o lago à vista. No fim, dois vãos da arcada da P03
  anunciam o pórtico do pátio (O02).
- Alvenaria mista (pedra e faixas de tijolo) como marca de Ócrida, sem cor nova. O lago e o céu são o `ceu_mar` da H03, com as
  cúpulas da cidade do cais ao fundo.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- o01` → `docs/screenshots/o01_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `prologo_travessia_test` OK, `prologo_caminhada_test` OK. Com `--fixed-fps 60`, o
  `movement_test` dá 5 falhas de combate e da escadaria no cais jogável; sem a flag (como no CLAUDE.md), passa.
- Só a cena O01 foi regravada (as outras salas estavam sendo mexidas em paralelo). Rodar o gerador inteiro também produz a mesma O01.
- Pendente na O01: guarda e NPC da delegação (EV18), luz/`CanvasModulate`. A pedra continua no tom do cais V3; se o dono quiser
  Ócrida mais clara, é a pergunta 2 do `ARTE_OCRIDA.md`.


### O02 (Pátio de Santa Sofia) com arte na cena (2026-12-21)

- Gerador `tools/sprites/elenco_v3/ocrida_o02.js` (2 peças) e `arte_o02()` em `tools/levels/arte_ocrida.py`. A colisão é a do graybox.
- Leitura da sala: a oeste, o pórtico (4 vãos da arcada da P03) continua o que começa no fim da O01, com nicho e bancos. No meio,
  a fiale sobre o bloco do graybox (448..576): o jogador pisa na borda da bacia, sob o cupulim. Ciprestes no pátio. A leste, o flanco
  sul da catedral (x 880..1280) com alvenaria mista, arcadas cegas, bíforas das galerias (bate com as galerias da O03), tambor e cúpula
  de chumbo, e o portal do nártex aberto, com velas lá dentro e a Virgem com o Menino em mosaico no tímpano, junto à saída para a O03.
- Capturas: `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- o02` → `docs/screenshots/o02_cena_*_x3.png`.
- Testes: `movement_test` 42/0, `prologo_travessia_test` OK, `prologo_caminhada_test` OK. Só a cena O02 foi regravada.
- Pendente na O02: NPC a 55%B, luz/`CanvasModulate`. As cúpulas grandes do `ceu_mar` (o horizonte de Dirráquio, reaproveitado
  em H e O) aparecem atrás da catedral e competem com ela. Vale um fundo próprio de Ócrida, sem essas cúpulas.


### Fundo próprio de Ócrida (2026-12-21)

- `fundo_ocrida.png` (640x360, no gerador `ocrida_o01.js`) substitui o `ceu_mar` do cais em O01 e O02. Ele não tem as cúpulas grandes de
  Dirráquio, que competiam com Santa Sofia: as mesmas faixas de céu, a serra da Galičica na outra margem do lago, o sol no vale entre
  os montes, o reflexo, barcos de pesca e um mosteiro pequeno. O horizonte fica na mesma linha (205) e a montagem é a mesma
  (`fundo_ocrida()` em `arte_ocrida.py`, parallax 0.4).
- A catedral da O02 passa a ser a única cúpula do horizonte. Capturas `o01_cena_*` e `o02_cena_*` refeitas; travessia e caminhada OK.
- A H01–H03 continua com o `ceu_mar`: trocar lá também é decisão do dono (o povoado é de outra sessão).

### 2026-12-21: Repouso animado dos cinco personagens
- Guillaume, Rurik, Eirene, Anselmo e Theodoros têm `idle` e `idle_free` a 6 FPS, seis quadros de três poses de respiração, nas duas direções. Matrizes `idle_*.png` em `tools/sprites/elenco_v3/Matrizes/`, rasterizadas por `gen_idle.py`.
- As cenas dos cinco personagens passam a reproduzir a animação de repouso por padrão, com início aleatório; `walking` mantém a caminhada equipada e o retorno ao idle. O gerador de caminhada preserva as animações de repouso nos manifestos.
- Validação no Godot 4.8: seis quadros em ciclo, equipamento, direção, caminhada e retorno ao repouso; todos os manifestos carregaram sem fallback para idle, idle_free e walk. Prévia animada em `docs/screenshots/elenco_idle.gif` (equipados acima, livres abaixo).

### Animações dos quatro inimigos V3 (2026-12-21)

- Almanasiano, Devotano, Kenosiano e Reanimado receberam repouso (6 quadros, 6 FPS), caminhada (8 quadros, 8 FPS) e ataque equipado (9 quadros, 10 FPS), em ambas as direções. O Reanimado usa também a caminhada a 10 FPS na perseguição.
- Golpes: estocada do cajado ritual, chicotada do flagelo, balanço do incensário e corte de espada lascada. Matrizes ilustradas pelo gerador de imagens integrado, em `tools/sprites/elenco_v3/Matrizes/anim_*.png`; gerador `gen_enemy_animations.py` na mesma árvore. Prompt de cada matriz: personagem isolado da referência V3, perfil direito, 4 × 4 sem rótulos e com fundo transparente; primeira fileira respiração, duas fileiras marcha alternada e última fileira preparação, execução do gesto com a arma e recuperação.
- Folhas em `assets/enemies/<grupo>/anim/`, manifestos em `data/animations/`. No cais provisório, W alterna caminhada, J dispara o golpe e V troca a direção. O Reanimado com IA usa as folhas automaticamente.
- Prévias: `docs/screenshots/enemies_{idle,walk,attack}.gif` e `enemies_poses_x2.png`. As folhas esquerdas são pré-espelhadas por quadro; variantes livres e reações hurt/stagger/death do Reanimado continuam provisórias.


### O03 (Santa Sofia) com arte na cena (2026-12-21)

- Gerador `tools/sprites/elenco_v3/ocrida_o03.js` e `arte_o03()` em `tools/levels/arte_ocrida.py`. A colisão é a do graybox.
  Com isso as três salas de Ócrida têm arte (rascunho).
- A igreja é uma peça só (`nave_o03.png`, 1280x768) alinhada com a colisão, porque a câmera mostra quase só a faixa de y 360..768
  e o detalhe ficou ali. No centro, a abside: a Virgem entronizada com o Menino num medalhão, a Comunhão dos Apóstolos (Cristo duas
  vezes junto ao altar sob o cibório) e uma fila de santos bispos, como no programa do arcebispo Leão. Dos lados, São Basílio e
  São João Crisóstomo (no lugar dos arcanjos, que não couberam; ligam-se à Missa de São Basílio). Nas galerias, a Hospitalidade de
  Abraão e os Três Jovens na fornalha. Acima das escadas, santos guerreiros com escudo e lança. Por cima de tudo, o arco triunfal com
  medalhões e uma Ascensão leve (quase sempre fora da tela).
- Na frente: templon baixo (ainda não é a iconóstase alta), passadeira, candelabros, três lustres (polykandela, 4 quadros a 6 FPS),
  feixes de luz da cúpula com alfa baixo, dois suportes de ícone. O descanso a 16%B é o oratório do cais, com um banco, sob a galeria oeste.
- Os afrescos usam uma função `figura()` paramétrica (santo de frente, bispo com omofório de cruzes, asas, orante, livro). Rostos
  com olhos, nariz e barba a partir de cabeças de 4 px de raio.
- Testes: `movement_test` 42/0, `prologo_travessia_test` OK, `prologo_caminhada_test` OK. Só a cena O03 foi regravada.
- Pendente na O03: autoridades e delegações (EV19), gatilho de encerramento a 50%B, checkpoint `CP_O03`, descanso de verdade
  (hoje é só decoração), luz/`CanvasModulate` de interior (a cena está clara para um interior ao entardecer), ambiência reverberante.
  A existência de papas entre os bispos segue sem confirmação.

### 2026-12-21: Executáveis para PC e cena do cais provisório jogável
- Presets "Windows Desktop" e "Linux" em `export_presets.cfg` (x86_64, `.pck` embutido). Templates do Godot 4.8 instalados em
  `~/.local/share/godot/export_templates/4.8.stable` (Web, Linux e Windows x86_64). Saída em `builds/` (fora do git):
  `builds/windows/ImagoDei.exe`, `builds/linux/ImagoDei.x86_64`, e os `.zip` de cada um. Comando:
  `godot --headless --path . --export-release "Windows Desktop" builds/windows/ImagoDei.exe` (idem `"Linux"`).
- A cena principal do projeto agora é `prologo/P01_cais.tscn`: o jogo abre no Prólogo. O binário de Linux abre a P01 sem erro
  de carga; o `.exe` do Windows não foi rodado.
- `scenes/environments/cais_provisorio_jogavel.tscn`: fundo do cais provisório (1280x360, duas faixas) com o Niketas jogável,
  7 aliados com conversa, 3 inimigos parados (Devotano, Kenosiano, Almanasiano, sem IA) e o Reanimado com IA.

### 2026-12-21: Controle de celular no Prólogo
- `TouchControls.is_mobile()` (toque, `mobile`, `web_ios`, `web_android`). O `prologo_sala_hud.gd` põe, em cada sala, os botões de toque
  (layout PLAYER) quando é celular; o mini mapa vai para o alto à esquerda e o nome da sala sai de cima de Painel/Reinic.
- Botão **Controle** (alto, no centro) liga e desliga os botões na tela. No PC nada aparece. Testado só por captura com a função
  forçada; falta testar num iPhone de verdade. Versão web reexportada em `web/`.

### 2026-12-21: Reforma de assets, piloto da cantaria do cais (EM REVISÃO)
- Skill `imago-dei-reforma-assets` (módulo alvenaria). Peça compartilhada escolhida por alcance: `cantaria.png` e
  `cantaria_topo.png` (cais V3), usadas no chão de P01–P04, H02, O01 e O02.
- Gerador: `tools/sprites/elenco_v3/cais_jogavel.js`. Antes: tijolos chapados de mesma altura. Agora: fiadas de alturas
  diferentes, blocos irregulares com aresta de luz, sombra, manchas em grupos, lascas, rachaduras e fios de umidade.
  Mesmas cores do cais V3, mesmo tamanho (256x56 e 256x14), emenda em x e y conferida. Só esses dois PNGs mudaram.
- Visto em `p01_cena_chegada_x3.png` e `p03_cena_portal_x3.png` (recapturadas). Falta ver as demais salas, a torre de P03
  (outra peça) e a plataforma elevada de P01, e a aprovação estética do dono. Testes de física não rodados (só visual, mesmas dimensões).

### 2026-12-21: Inimigos postos no Prólogo (teste)

- Posições da §4.3 de `Metroidvania_Medieval_Prologo_Level_Design.md` aplicadas em `tools/levels/gen_prologo_graybox.py` (`INIMIGOS`, `TIPOS_INIMIGO`): V01, V02, V04, M01, M02, D02, D04, D06, D07 e D08 (B01). Cada sala ganha o nó `Inimigos` com instâncias de `reanimado_ia.tscn`, patrulha de ±64 px e chão achado pelo gerador (B = piso, U = plataforma mais alta sob o ponto).
- Todos usam a IA do Reanimado; E01/E02 trocam só o visual (Devotano), E03 (Kenosiano), E04 (Almanasiano), E05/E06/B01 (Reanimado; B01 com 120 de vida e 22 de dano, como na Beta 1).
- `SpriteAnimator.play` agora cai em pose próxima quando o manifesto não tem a animação (chase→walk; hurt, stagger e death→idle), porque os três visuais novos só têm idle, walk e attack.
- Fora: V03 (emboscada depende do estado do evento), D03 e D05. Na M01 o E03 de 82% está no piso: não há plataforma ali.
- Pendente: ouvir/jogar e ajustar patrulha, vida e dano; checkpoints e gatilhos; IA própria do Devotano/Almanasiano.
- **Propagação (mesmo dia):** novo módulo `tools/sprites/elenco_v3/pedra.js` (bloco com face, luz, sombra, manchas, lascas,
  rachaduras e umidade, com gerador de números próprio, então não altera o `rand` das outras peças). Ligado a `portao_p04.js`
  (torre, muralha, escada), `praca_p03.js` (`muro`, patamar, portal, arcada) e `cais_p01.js` (degrau). Mantido o passo de 14 px
  das fiadas para alinhar com a cantaria. Regenerados `cais_p01`, `praca_p03`, `portao_p04`; só os PNGs de pedra mudaram.
  Visto em P01 (degrau), P03 (portal) e P04 (chegada, adarve). Pendentes: H02, O01, O02 (usam a cantaria nova, não olhei),
  muralhas de parallax, vale V, montanha M, catacumbas D, e a aprovação estética do dono.

### 2026-12-22: Metroidvania-System (MetSys 1.6.1) e mapa do Prólogo
- Addon em `addons/MetroidvaniaSystem/` (repo KoBeWi/Metroidvania-System), plugin ativo.
- `tools/levels/gen_prologo_metsys.py` gera `data/level/MapData.txt` a partir das listas do
  `gen_prologo_graybox.py` (não roda o gerador das cenas): 24 salas, 78 células de 640x384,
  camada 0 Superfície e camada 1 Catacumbas. Edite o script, não o mapa na aba MetSys.
- `MetSysSettings.tres` aponta para esse arquivo. Teste headless: 78 células, 24 cenas atribuídas.
- Integrado: `gen_prologo_graybox.py` põe um `RoomInstance` em cada sala (as 24 cenas foram
  regeneradas; só essa linha mudou). `prologo_sala_hud.gd` usa o minimapa do MetSys (5x3 células,
  escala 0,5), cria o `save_data` na primeira sala e chama `set_player_position` a cada quadro.
  O mapa só mostra as salas visitadas. O MetSys exige um script de elementos customizados:
  `scripts/level/metsys_elements.gd` (vazio).
- Tema do minimapa: cópia em `data/level/MinimapaTema.tres` (sem as células decorativas das áreas
  desconhecidas). Para o visual pixel art, edite essa cópia, não a do addon.
- Falta: tema pixel art, salvar o `save_data` junto com o jogo, mapa em tela cheia. M02 -> D01
  (entre camadas) e o atalho D08 -> D01 não aparecem como bordas.

### 2026-12-22: Seletor de salas (F10)
- `scripts/ui/room_picker.gd` (`RoomPicker`): menu em jogo com as 24 salas do Prólogo por região.
  F10 abre e fecha (Esc também), pausa o jogo, e o clique leva à sala pela `EntradaOeste` via
  `SceneTransition`. Criado pelo `prologo_sala_hud.gd`, então existe em todas as salas.
- Ação `debug_rooms` (F10) em `visual_settings.gd`. Teste: abrir, ir à D03, conferir pausa e sala.
- Em `addons/MetroidvaniaSystem/Database/EditorMapView.gd`: rolagem do mouse ou touchpad move a
  visão do editor do MetSys (o addon só tinha o botão do meio). Some se o addon for atualizado.

## Golpes especiais (2026-12-22)

Quatro sistemas novos no jogador, todos com parâmetros em `data/player/niketas_config.tres`:

- **Execução** (`EXECUTE`): ataque perto de inimigo em `STAGGER` (parry ou golpe de peso) finaliza o inimigo, com invulnerabilidade, hitstop e cura de 10. A execução vem do componente `Executable` (`scripts/combat/executable.gd`): o inimigo o anexa como filho, define `is_vulnerable` e reage aos sinais `began`, `released` e `struck`. Hoje só o `ReanimadoAI` o usa; Devotano, Kenosiano e Almanasiano ainda não têm IA.
- **Golpe de peso** (`CHARGE` → `HEAVY_ATTACK`): segurar `heavy` (U/B, gatilho esquerdo) por 0,55 s e soltar. `guard_break` desequilibra o inimigo.
- **Corte de arrombar** (`UP_ATTACK`): cima + ataque no chão.
- **Queda sagrada** (`PLUNGE`): baixo + ataque no ar; acertar um inimigo quica e devolve o golpe aéreo.

Pendente: arte e animação das 5 poses novas (`up_attack`, `charge`, `heavy_attack`, `plunge`, `execute` estão no manifesto como PROVISÓRIAS), sons próprios, botão `heavy` nos controles de toque, execução nos outros inimigos, orações, cura por frasco e posturas.
Teste: `scripts/debug/golpes_especiais_test.gd` (18 verificações); `movement_test.gd` segue com 42.

## Reforma de Ócrida a partir do Kit_Ocrida (2026-12-22): piloto da O01, em revisão

Referências do ChatGPT em `referencias/chatgpt/O/ocrida/` (conceito V2, atlas de arquitetura e props; só inspiração, nada copiado).
Piloto: `casario_o01.png` (gerador `tools/sprites/elenco_v3/ocrida_o01.js`), com telhado de telha canal terracota, face oeste das casas acesa pelo sol e beiral em sombra, só com as rampas V3 do gerador. Compartilhado com a O02.
Alvenaria mista da muralha, escadaria e guarita clareada (pedra de tons `pano` com fiadas de tijolo, como no atlas; constante `ST` no gerador). Fachada da catedral da O02 (`fachada_o02.png`, `ocrida_o02.js`) com a mesma pedra clara. Pórtico novo de Ócrida (`arcada_vao_o02.png`, `arcada_fim_o02.png`: coluna de mármore, arco de aduelas pedra/tijolo, telhado terracota), usado na O01 e na O02 em vez da arcada da P03 (`arte_ocrida.py`); a P03 não mudou. Pendente, aguardando aprovação do dono: Santa Sofia (O03). Colisão e entradas não mudaram. Capturas: `docs/screenshots/o01_cena_*`.


## Referências de cenário do Prólogo (2026-12-22)

13 PNGs gerados para as seis áreas (24 salas), cada uma com prancha de cenário e atlas, mais uma referência exclusiva da O03. Índice e revisão em `referencias/chatgpt/INDICE_PROLOGO.md`. V03 tem variantes de carroças e detritos no atlas, D08 tem proposta visual de arena. Assets oficiais continuam em RASCUNHO; integração pelos geradores e novas capturas permanecem pendentes. Testes da versão atual: `movement_test.gd` 42 verificações, 0 falhas; `passage_test.gd` PASSAGEM: OK. Ambos registraram avisos de recursos ainda em uso no encerramento.

### 2026-12-22: Conferência das referências do Codex e D08
- **Conferência** das 13 imagens de `referencias/chatgpt/`: nenhuma está na grade de pixels (blocos de 1 px, 12 mil a 55 mil cores por imagem, bordas suavizadas); servem só de forma e luz, como a especificação já prevê. Os atlas têm fundo magenta (limpo) e as pranchas vêm em faixas 2172x724, não por sala. Fora do padrão: D tem molduras, rótulos e uma figura humana; O tem marcadores da captura; M foi a segunda proposta (portal à direita).
- **O Codex apagou** `referencias/chatgpt/O/ocrida/01_conceito/Ocrida_V1.png` (continua no git, commit `ae639e1`); decidir se volta.
- **D08** ganhou arte (`arte_d08` em `tools/levels/arte_catacumbas.py`): quatro colunas, arcos cegos, candelas junto às colunas e velas na plataforma do atalho. Colisão e entradas não mudaram. Vistas `d08_*` em `data/captures/prologo_views.json`; capturas em `docs/screenshots/d08_*_x3.png`. Testes: `movement_test` 42/0, `passage_test` OK, `prologo_dungeon_test` OK.
- **Pendente:** guardião B01 e portas e piso próprios da arena; reforma das demais salas a partir das referências (P, V, M, H, O) pelos geradores, uma área por vez.
- **H01–H03 (a partir das referências do Codex):** três peças novas em `povoado_h.js` (`trigal.png`, `horta.png`, `palheiro.png`), usadas na H01 junto com o cipreste do Vale; o fundo das três salas passou a ser o lago de Ócrida (`fundo_ocrida.png`, sem as cúpulas de Dirráquio), via parâmetro novo `png` em `fundo_lago` (P01 e P04 seguem com o `ceu_mar`). Colisão e entradas não mudaram. Capturas `h01_*`, `h02_*`, `h03_*`. As referências do Codex foram feitas a partir das nossas capturas, então P e V já batiam e não foram alteradas.
- **Fluxo definido pelo dono (2026-12-22): ChatGPT gera -> Claude analisa e edita -> aplica no asset.** As peças dos atlas passam a ser usadas de fato, não só como guia. Ferramenta: `tools/sprites/atlas_chatgpt/processa_atlas.py <letra> <atlas.png> --escala <k> [--nomes lista.json]` (acha as peças fora do magenta, recorta, tira o halo, reduz à grade por `escala`, quantiza numa paleta única de 32 cores por atlas, sem dither, alfa binário). Saída em `assets/environment/chatgpt/<letra>/` com catálogo `.json` e prancha `_prancha.png`. A escala se calibra por uma régua do próprio atlas (figura de 70 px no D: 0.565) ou pela colisão do graybox (M: 0.64, os terraços de 286x95 casam com os 3 degraus).
- **Aplicado:** D02 (lóculos), D06 (grades e portas de cela), D07 (altar ritual) e D08 (portal grande, estandartes, candelabros com luz) em `tools/levels/arte_catacumbas.py`; M01 (terraços) e M02 (portal antigo, poste de lanterna, pedregulhos) em `gen_prologo_graybox.py`. Capturas `d02_*`, `d06_*`, `d07_*`, `d08_*`, `m01_*`, `m02_*`.
- **Montado também (2026-12-22):** P01–P04 (barril, cesto, caixa, corda, carroça, marco, banco e nicho com mosaico trocados pelas peças do atlas P, via `p_v3()`/`CGP` no gerador); V03 com **três estados de arte** (`Ida`, `Emboscada`, `Apos`) sobre a mesma colisão, com carroças intactas, avariadas e queimadas, fumaça e poeira (`scripts/level/ponte_estados.gd`; o estado fica em `PonteEstados.estado_global` e a captura aceita `estado=emboscada`); H01 (feixes de trigo, horta, palheiro, ânfora, cesto, laranjeira) e H02 (barracas do mercado); O02 (arcada de 4 vãos, fiale, ciprestes) e O03 (candelabros e proskynetária). Nomes e tamanhos-alvo por peça em `tools/sprites/atlas_chatgpt/nomes_*.json` e `alvos_*.json`: as peças da IA não têm escala coerente entre si, então `--alvos` fixa a largura ou a altura final de cada uma.
- **Assets antigos (2026-12-22):** as peças do ChatGPT que substituem um asset foram promovidas ao **caminho oficial** com o mesmo nome (`promove.py`), e os antigos foram para `assets/assets_antigos/` (lista em `LEIA-ME.md`; a pasta tem `.gdignore`). Fundos aplicados: **nave de Santa Sofia (O03)**, com a prancha do ChatGPT na escala 0.565 (casa com as galerias e escadas do graybox; templon, candelabros, lustres e ícones vêm pintados) e **paredão da M02** (faixa de 1280 px, espelhada para emendar, céu transparente). Os fundos de parallax de P, V, H, D e O01–O02 (céu, serras, copas) continuam os nossos.
- **Troca direta (2026-12-22):** `tools/sprites/atlas_chatgpt/troca_direta.py` põe a peça do ChatGPT no **mesmo quadro** do asset antigo (sem esticar, encostada embaixo ou em cima), recortada de novo da imagem original em resolução cheia e quantizada na paleta do atlas; o antigo vai para `assets/assets_antigos/`. Cenas e geradores não mudam. 25 trocas (arcos, nicho, argola, crânios e palha das catacumbas; árvore seca, pinheiros, pedras, capim e zimbro da montanha; tambor e tufos do vale; janela e porta rurais; fardos, baú, prateleiras, janela e portal do armazém; sacos). Recusadas na prancha `assets/assets_antigos/troca_direta.png`: a mureta (bloco de colisão) e a torre da P04 (traz a passagem embaixo). Sem par bom: ossos, trapo, estandarte, ossário, depósito, farrapo, pedras secas, árvore B, caixas empilhadas, barril deitado e barco.
- **Ainda sem uso:** peças de V (rochas, ruínas, ponte), restante de H (casas, porta, capela), O (muralha, torre, fachada, mosaicos), e o guardião B01 da D08. A fachada de Santa Sofia do atlas O vem cortada no portal, então a nossa continua. Os desenhos do trigal, horta e palheiro em `povoado_h` saíram de uso.
- **Fundos de parallax do ChatGPT (2026-12-22):** `tools/sprites/atlas_chatgpt/fundos_chatgpt.py` monta os fundos a partir das **pranchas de cenário** (não dos atlas), na escala 0.64: separa os planos por cor (céu e longe, meio, perto), põe o chão da prancha na linha do chão da cena, emenda em 640 px (corte seco nas silhuetas, mistura no céu), estende o céu para cima em faixas lisas até a cor do `CeuTopo` e preenche o que um plano mais perto tapava com o vizinho da mesma linha. Saída em `assets/environment/chatgpt/<letra>/`; `--promove` põe cada um no caminho oficial (mesmo quadro, cenas intocadas) e arquiva o antigo. **13 trocados:** `ceu_mar` (também usado pelo cais jogável e pela Fase Beta 1), `muralhas` (agora a cidade de Dirráquio com a cúpula), `fachadas` (P03), `fundo` da P04, `fundo_vale`/`colinas`/`bosque` (as colinas viraram mata distante, a mesma mata a 70 % no roxo do ar), `fundo_montanha`/`serras`/`pinhal`, `fundo_ocrida` (céu e serras da fileira H01 com o lago azul da O01), `casario_o01` (cidade no morro) e `casario_rural`. Ficou o nosso: `nevoa` da montanha. Capturas `p0*`, `v0*`, `m0*`, `h0*`, `o0*` refeitas. Defeitos conhecidos: o céu estendido é um degradê em faixas (sem as nuvens da prancha), o mar/lago repete a cada 160 px e o pavilhão da O01 aparece duas vezes por tela no casario.
- **Controles de toque reorganizados (2026-12-22):** `TouchControls` (layout PLAYER) em arranjo de controle de videogame, com 12 px de folga das bordas. À esquerda, uma cruz de 44 px com setas desenhadas na textura (a fonte bitmap não tem `^`). À direita, Pular (56 px) no canto, Golpe ao lado, Esquiva e Defesa em arco acima, e Usar e Correr menores. Painel e Reinic. foram para o topo central, e o nome da sala voltou ao canto direito. Captura: `scripts/debug/capture_toque.gd [-- P01_cais]` → `docs/screenshots/toque_*.png`.
- **Ícone e APK Android (2026-12-22):** ícone do jogo com o busto do Niketas (elmo e escudo com o Chi-Rho) sobre vinho com moldura dourada, gerado por `tools/icon/gen_icone.py` → `assets/icon/` (192 px, camadas adaptativas frente/fundo e monocromática). Agora é o `config/icon` do projeto. Preset "Android" em `export_presets.cfg` (pacote `com.imagodei.prologo`, arm64-v8a + armeabi-v7a, tela deitada, imersivo, sem Gradle) e `import_etc2_astc` ligado. Ferramentas em `~/.local/share/godot/` (modelos 4.8, Java 17, Android SDK com build-tools 36.1.0 e plataforma 36; chave de depuração em `keystores/debug.keystore`). Exportar: `godot --headless --path . --export-debug "Android" builds/android/ImagoDei.apk`. Ainda não testado num aparelho.

## 2026-12-23: pastas de inimigos por variante

- `assets/enemies/<grupo>/<nome>01/` (com `anim/` dentro): `almanasianos/almanasiano01`,
  `devotanos/devotano01`, `kenosianos/kenosiano01`. Cenas, manifestos `data/animations/*.json`,
  `.import` e `gen_enemy_animations.py` apontam para o novo caminho. Variantes futuras: `<nome>02`, ...
- O Reanimado (Soldado Imperial Reanimado, IA da Beta 0.1) foi para `almanasianos/reanimado01/`: na história,
  os reanimados são mortos submetidos pelos almanasianos, não uma facção à parte.

## 2026-12-23: frestas e pedaços soltos nos fundos de parallax

- Diagnóstico em `contexto/arte/DIAGNOSTICO_FUNDOS_PARALLAX.md` (agora **resolvido**): colunas de 1 px transparentes
  no meio das faixas (o céu aparecia como risco na muralha do P01) e um bloco amarelo solto no céu do `bosque`, partido
  na emenda de 640 px (lasca nas duas bordas da tela no V01).
- `fundos_chatgpt.py`, na etapa final (`grava`, depois da quantização, então só copia cores que já existem):
  `sem_frestas` (fresta de 1 px vira a cor vizinha), `sem_vaos` em duas passadas (vão que não se liga ao céu por cima
  e fenda de até 6 px que desce à base viram a cor das vizinhas; a base do pinhal ficou maciça) e `sem_ilhas_circular`
  (apaga o que não se liga ao chão, com a coluna 639 vizinha da 0). Valem só para as camadas com silhueta; céu e mar
  opacos não mudam. Cores de pixels que já existiam não mudaram.
- Regenerados e promovidos: `muralhas`, `serras`, `pinhal`, `colinas`, `bosque`, `fachadas`, `casario_o01`, `casario_rural`.
  Varredura nos oficiais: nenhuma fresta, vão preso nem ilha (fora a `nevoa`, pontilhada de propósito e de outro gerador).
- Capturas refeitas: `p01_*`, `p03_*`, `v01_*`, `m01_*`, `m02_*`, `h01_*`, `o01_*`.

## 2026-12-23: BUG-004 corrigido (agachar sozinho sob plataformas finas)

- Causa: `gen_prologo_graybox.py` marcava as plataformas finas como `one_way_collision`, mas deixava o corpo na
  camada 1 (mundo sólido). `Player.fits_at()` as lia como teto: a esquiva sob elas terminava em `CROUCH` (ex.: P02,
  chão sob a escada Solido_2–4, x 60–260). E `on_one_way_floor()` não as reconhecia: ↓ + pulo não descia.
- Correção: o gerador põe `collision_layer = 2` nas plataformas finas (como o `StoneBlock` da Beta 1). As 24 salas
  foram regeneradas; as 154 plataformas finas estão na camada 2. A P03 também perdeu os UIDs que o editor tinha gravado
  (formato do gerador). Efeito colateral esperado: não dá mais para se pendurar na quina de uma plataforma fina
  (a borda só detecta paredes sólidas, igual à Beta 1).
- Varredura de todos os pisos do Prólogo depois da correção: nenhum ponto alcançável onde Niketas não caiba em pé.
  O Prólogo não tem túnel de agachar; cais jogável e Beta 1 já estavam certos.
- Regressão: `scripts/debug/plataformas_finas_test.gd` (camada em todas as salas, esquiva sob a escada da P02 e
  descida pelo Solido_3).

## 2026-12-23: BUG-001 corrigido (cura gratuita pela Lasca do Gargano)

- `Player.refresh_stats()` somava o aumento da vida máxima ao HP atual a cada equipamento; equipar e desequipar a
  Lasca (+10) curava 10 por ciclo. Agora mudar o máximo não cura: vida cheia continua cheia no novo máximo, ferido
  mantém o HP (desequipar só corta o excesso). O jogo continua começando com a vida cheia.
- Regressão: `scripts/debug/reliquia_vida_test.gd`, com o jogador de verdade (10 verificações).
- Pasta `assets/enemies/boss/vardan/` criada para o boss Vardan, o Sentinela Morto (ficha em
  `contexto/arte/BOSS_VARDAN.md`). Ainda sem arte conceitual no projeto nem sprite.

### 2026-12-23: Vardan, o Sentinela Morto (arte)
- Codex gerou a partir da referência do dono as quatro poses e folhas de animação
  das duas fases, 128×112 por quadro, em `assets/enemies/boss/vardan/`.
- Pranchas originais e folha de revisão em `referencias/vardan/`; conversão reproduzível
  por `tools/sprites/vardan/processa.py`.
- Cena, manifesto, combate e revisão em jogo ficam para a etapa de integração.
- Vardan entregue (Codex) e conferido: 11 animações em célula 128x112. Manifesto `data/animations/vardan.json`,
  cena `scenes/enemies/boss/vardan.tscn` e vitrine `scenes/test/teste_vardan.tscn` (com o Niketas para escala).
  Falta a IA de boss (escudo, marcha fúnebre, segunda fase) e decidir a sala.

## 2026-12-23: fundos de parallax em `assets/backgrounds/`

- Os 15 fundos novos (pranchas do ChatGPT) saíram das pastas de área de `assets/environment/` para
  `assets/backgrounds/<região>/`: `porto/` (ceu_mar, muralhas, fachadas, fundo_p04, que era `portao_p04/fundo.png`),
  `vale/` (fundo_vale, colinas, bosque), `montanha/` (fundo_montanha, serras, pinhal, paredao), `povoado/`
  (casario_rural) e `ocrida/` (fundo_ocrida, casario_o01, nave_o03). `git mv` com os `.import` (UIDs mantidos).
- Atualizados: `gen_prologo_graybox.py` (constante `BG`), `arte_ocrida.py`, `gen_fase_beta1.py`, `props_cais_v3.py`,
  as tabelas de `promove.py` e `fundos_chatgpt.py` (destino `../backgrounds/...`, rótulo por `promove.rotulo`) e as
  prévias `previa_p01/p04/v01–v04.py`. Prólogo regenerado; na `fase_beta1.tscn` e na `cais_jogavel.tscn` só o
  caminho mudou (regenerar a Beta 1 apagaria a passagem para o cais, posta à mão depois). A névoa da montanha
  (`montanha_m/nevoa.png`) não é das pranchas e ficou onde estava.
- Os 5 fundos antigos da raiz de `assets/backgrounds/` (`l1_ceu_mar`, `l2_horizonte`, `l3_nevoa`, `l3_paisagem` do
  Castrum e `cais_provisorio`) foram para `assets/assets_antigos/backgrounds/`. `teste_hp.tscn`, `cais_provisorio.tscn`,
  `cais_provisorio_jogavel.tscn` e `castrum_sancti_michaelis.tscn` ficam sem fundo até o Codex gerar os substitutos:
  pedido em `assets/backgrounds/FALTA_GERAR.md`.
- Capturas `docs/screenshots/salas/` refeitas (P01, P04, V01, M02, H01, O03): as antigas eram de antes da troca dos
  fundos. Testes: Beta 1 16/16, travessia 30/30, passagem e plataformas finas OK.
- IA do Vardan (`VardanAI`, `scenes/enemies/boss/vardan_ia.tscn`): dormente, marcha lenta que vira devagar, golpe
  pesado, escudo que defende golpes leves pela frente, marcha fúnebre (golpe leve não interrompe), desequilíbrio por
  parry ou golpe de peso, segunda fase sem escudo e errática, morte com o corpo na arena e recomeço quando o Niketas
  morre. Arena `scenes/test/arena_vardan.tscn`; teste `scripts/debug/vardan_test.gd` (29 verificações, 0 falhas).
  As cenas de teste do Vardan usam `porto/ceu_mar.png` com um piso simples (o `cais_provisorio.png` foi arquivado).

### 2026-12-23: Vardan — revisão de movimento
- Redesenhados idle, walk e attack em ambas as fases com postura inclinada,
  passos arrastados e ataques desequilibrados. Marchas e ataques com oito quadros.
- Atualizados manifesto, GIFs de revisão e sincronização do golpe com o quadro 6.
- Velocidade horizontal acompanha a cadência da passada; 29 verificações do
  teste da arena passaram.

## 2026-12-23: Santa Sofia (O03) — piso e profundidade

- Retomada da versão gerada antes da interrupção do PC. Nave com arcadas laterais em perspectiva, ícones mais definidos, opus sectile iluminado e paleta azul, pedra e ouro.
- Gerador `tools/sprites/atlas_chatgpt/nave_santa_sofia.py`: pranchas originais em `referencias/chatgpt/O/`, saída 1280×768. Faixa do mosaico em y 684–736; piso de colisão em y 704, galeria em y 544.
- Candelabros de primeiro plano com parallax 1.12 e sombra de contato projetada sobre piso e plataformas. `arte_o03()` reproduz a cena O03; geometria física preservada.
- Seis vistas capturadas em Godot, incluindo abside e galeria; revisadas em 640×360 e abside em 3×. Travessia e caminhada do Prólogo passaram. Em revisão estética pelo dono.

## 2026-12-23: Vardan na D08 (Arena das catacumbas)

- O Vardan agora é o B01, o "Guardião do ritual" do level design, na D08 em 60%B (x 768, piso 704).
  No gerador `gen_prologo_graybox.py`, a tabela `CHEFES` troca a IA do Reanimado pela `vardan_ia.tscn`
  e põe na sala um nó `Arena_B01` (`scripts/level/boss_arena.gd`, `BossArena`).
- `BossArena`: o atalho para a D01 fica fechado com grade até a vitória. Quando o chefe acorda, a volta
  para a D07 também fecha e a barra do chefe aparece. Se o jogador morre, o Vardan volta a dormir e a
  volta reabre. A vitória fica no save do MetSys (`prologo/D08/B01`): voltando à sala, o chefe não está
  mais lá e o atalho continua aberto.
- Teste `scripts/debug/d08_arena_test.gd` (14 verificações, 0 falhas). Movimento (42), Vardan (29) e
  passagem continuam passando. Capturas `d08_*` conferidas.
- Pendente: a recompensa em 60%B depois da vitória (o level design não diz qual é) e a revisão da luta
  em jogo pelo dono.

## 2026-12-23: Prólogo revisão v1.0, etapa 1 (topologia V03 ↔ D01 e rio sob a ponte)

Especificação: `IMAGO_DEI_Prologo_Especificacao_Claude.md` (anotações do autor no esquema impresso).
- A entrada das catacumbas saiu da M02 e foi para a **V03**: caverna no leito, na margem oeste sob o
  arco (x 544..608), do lado do comboio. Em `gen_prologo_graybox.py`, `POCOS` troca M02 por V03 e o
  marcador da D01 passa a `EntradaPoco_V03`. A boca usa o `buraco.png` do kit A06 (provisório; a escada
  entra na etapa das escadas). A luz da boca na D01 segue a V03 (`arte_catacumbas.py`).
- **Marcos do Prólogo:** `PrologoMarcos` (`scripts/core/prologo_marcos.gd`), única fonte de verdade,
  guardada em `MetSys.save_data.stored_objects` (`prologo/marco/<nome>`). Quem depende de um marco entra
  no grupo `marcos_prologo`. Primeiro marco: `ponte_bloqueada`.
- `AcessoCondicional` (`scripts/level/acesso_condicional.gd`): sem o marco, a passagem fica desligada e
  uma tampa sólida cobre o buraco; com ele, a tampa some e a boca aparece. Tabela `ACESSOS_CONDICIONAIS`.
  **Ainda não há quem marque `ponte_bloqueada`**: o evento do portão é a próxima etapa.
- **Rio da V03** (pedido do dono): vão no piso de 640 a 1280 (tabela `RIOS`), água funda emendada na do
  fundo, pilar central na água. Quem cai volta à margem do seu lado (`KillZone`, perde vida). As pedras
  secas saíram. A ponte é a única travessia.
- **M02:** sem passagem para a D01; o portal antigo foi fechado com duas pilhas de pedregulhos.
- Mapas: mini mapa (catacumbas sob a V03, colunas 6–8), SVG do graybox, mapa topológico (V03–D01
  "caverna", V03–V04 "portão" fechável) e comentário do `gen_prologo_metsys.py` (MapData não mudou).
- Testes: novo `scripts/debug/v03_caverna_test.gd` (12 verificações, 0 falhas). Dungeon OK (agora grava
  a vitória do Vardan antes do atalho; falhava desde a arena da D08), caminhada, travessia, D08 (14) e
  passagem OK. `movement_test`: 6 falhas de combate/escadaria que já existiam antes desta etapa
  (conferido no código anterior, com `git stash`).
- Capturas: `docs/screenshots/salas/V03_ponte.png`, `M02_desfiladeiro.png` e
  `docs/screenshots/v03_caverna_aberta_x3.png` (`capture_v03_caverna.gd`).
- Próximas etapas: evento do portão da V03 (bloqueio, colisão, marco); comboio em P04 e reconhecimento
  V01/V02; chave do Vardan e corda D08 → D01; escadas entre salas; andar de cima da P02; elenco de
  inimigos V01–M02 (só almanasianos e reanimados).

## 2026-12-23: Prólogo revisão v1.0, etapa 2 (portão da ponte e evento de bloqueio)

- `PortaoPonte` (`scripts/level/portao_ponte.gd`, um `Interactable`): portão na ponta leste do tabuleiro
  da V03 (x 1446, pé em y 576). Fonte única: marco `portao_aberto`. Dele saem a colisão (do tabuleiro
  até o teto da sala, sem pular por cima), a arte (`Arte/PortaoPonte/Fechado|Aberto`), o aviso
  "Examinar" e a passagem V03 → V04 (`PassagemLeste` desligada com o portão fechado). Examinar sem
  chave: "trancado" (antes do bloqueio) ou a fala do bloqueio; com o marco `chave_ponte`, abre de vez
  (não fecha de novo, não gasta a chave duas vezes, some o aviso).
- `EventoPonte` (`scripts/level/evento_ponte.gd`): ao entrar na V03 com `comboio_partiu`, marca
  `ponte_bloqueada` uma única vez (abre a caverna) e o Guillaume fala (rascunho de 3 falas). Sem o
  marco do comboio, não faz nada. Reentrar não repete.
- Pegadas dos almanasianos descem do aterro oeste até a boca da caverna (aparecem com o bloqueio).
- No gerador: tabelas `PORTOES` e `EVENTOS_PONTE`.
- **Ainda ninguém marca** `comboio_partiu` (etapa do comboio) nem `chave_ponte` (etapa da chave da D08).
  Os testes marcam à mão.
- Arte do portão provisória (postes e folha da P04, folha_portao do atlas P): pedido em `ASSET_LIST.md`.
- Testes: novo `v03_portao_test.gd` (14 verificações, 0 falhas). Caminhada e travessia agora começam com
  `portao_aberto` (atravessam a V03). Caverna (12), dungeon, caminhada, travessia, D08 (14) e passagem OK;
  `movement_test` com as mesmas 6 falhas antigas.
- Capturas: `docs/screenshots/v03_portao_{fechado,aberto}_x3.png` e `v03_caverna_aberta_x3.png`
  (`capture_v03_caverna.gd`).
- Pendente da especificação: a emboscada da ponte (estado `emboscada` da `PonteEstados`) não foi usada;
  aguardando decisão do dono.

## 2026-12-23: Prólogo revisão v1.0, etapa 3 (comboio em P04 e reconhecimento da estrada)

- **Comboio em P04** (decisão adotada, a confirmar pelo dono): Guillaume, Anselmo e Theodoros saíram da
  P03 para a P04, com a carroça. A P03 ficou sem NPCs (transição para o portão). Eirene e Rurik (P01)
  agora apontam para o portão.
- `PortaVozComboio` (`scripts/level/porta_voz_comboio.gd`), no Guillaume: 1ª conversa fala dos homens
  "endemoniados" na estrada e pede o reconhecimento (`comboio_instruido`); sem a estrada limpa, o comboio
  espera; com ela, confirma a partida (`comboio_partiu`) e, ao fim da conversa, leva Niketas à V03
  (marcador `ChegadaComboio`, no tabuleiro), onde o `EventoPonte` dispara o bloqueio. Falas: rascunhos
  da especificação.
- `BloqueioMarco` (`scripts/level/bloqueio_marco.gd`): P04 → V01 fechada até `comboio_instruido`;
  V02 → V03 fechada até `comboio_partiu` (aviso muda depois da estrada limpa). Tabela `BLOQUEIOS`.
- `EncontrosEstrada` (`scripts/level/encontros_estrada.gd`): os inimigos de V01 e V02 são obrigatórios
  (`OBRIGATORIOS`: V01/E04_01, V02/E05_01, V02/E04_01; o gerador confere com `INIMIGOS`). Cada morte vira
  marco; com todos, `estrada_limpa` e Niketas diz que precisa voltar. Obrigatório derrotado não reaparece.
  `ReanimadoAI` ganhou o sinal `died` (golpe, execução ou abismo).
- `VisivelPorMarco`: o comboio (NPCs e carroça) some da P04 quando parte. `FalaEvento`: fala de evento
  sem NPC, usada também pelo `EventoPonte`.
- **Elenco (R06):** V01, V02, V04 e M01 agora só com almanasianos (E04) e reanimados (E05); M02 já era.
  Os devotanos e kenosianos (E01–E03) saíram dessas salas. H01 em diante sem mudança (a confirmar).
- Testes: novo `comboio_test.gd` (24 verificações, 0 falhas: T03–T07). Caminhada e travessia começam com o
  Prólogo adiantado (comboio partido, ponte bloqueada, portão aberto). Portão (14), caverna (12), dungeon,
  D08 (14) e passagem OK; `movement_test` com as mesmas 6 falhas antigas.
- Capturas refeitas: `docs/screenshots/salas/{P03,P04,V01,V02}_*.png`.
- Ainda falta: chave do Vardan (`chave_ponte`) e corda D08 → D01; escadas entre salas; andar de cima da P02.

## 2026-12-23: Prólogo revisão v1.0, etapa 4 (chave do Vardan e corda D08 → D01)

- **Chave** (`ChaveMissao`, `scripts/level/chave_missao.gd`, nó `ChaveDaPonte` da D08 em x 830): não
  existe antes da vitória; com o sinal `victory` da `BossArena`, cai no chão livre entre o candelabro e os
  degraus, com uma luz fria fraca (a arena é escura) e um brilho em degraus. Pegar marca `chave_ponte` e
  Niketas fala ("A chave do portão. Preciso voltar à ponte."). Voltando à arena sem pegá-la, ela continua
  lá; pega, não volta. Arte: `chave_ponte.png` (16x9, rampa metal) no kit A06.
- **Corda:** o atalho D08 → D01 deixou de ser um gatilho de pulo. Agora é uma corda (`Ladder` com textura
  própria: `segment`, `segment_width`) pendurada da boca do teto (x 1152, y 34) até a plataforma alta
  (y 512); a passagem para a D01 fica no alto dela (y 232), fora do alcance de um pulo. Sobe em ~3 s.
  A D01 não tem caminho de volta pela corda. Arte: `corda.png` (8x16, cânhamo, rampa ouro).
- `BossArena`: sinal `victory` e `revealed_on_victory` (corda e passagem escondidas e sem área até a
  vitória; com a vitória salva, aparecem ao entrar). O atalho saiu de `locked_until_victory` (a grade
  ficaria flutuando no alto).
- `catacumbas_a06.py`: peças `corda` e `chave_ponte` e a opção `--so` (gera só as peças pedidas; rodar
  tudo poderia sobrescrever peças promovidas do atlas).
- `FalaEvento` agora adia a criação da fala (chamada de dentro de sinal de colisão dava erro de física).
- Testes: novo `chave_corda_test.gd` (15 verificações: T12–T14, T16, T18). Dungeon sobe a corda (200
  quadros). Comboio (24), portão (14), caverna (12), D08 (14), caminhada, travessia e passagem OK.
- **Correção:** nas etapas 1–3 registrei "6 falhas antigas" no `movement_test` e o `vardan_test` com 3
  falhas. Eram efeito de eu rodar esses dois com `--fixed-fps 60`; rodados como está documentado (sem a
  opção), passam: movimento 42/42, Vardan 29/29.
- Captura: `docs/screenshots/d08_chave_corda_x3.png` (`capture_d08_chave.gd`).
- Ainda falta: escadas nas passagens verticais entre salas (R08) e o andar de cima da P02 (R07).
