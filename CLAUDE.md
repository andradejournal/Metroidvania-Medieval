# IMAGO DEI: guia para sessões do Claude

Metroidvania medieval 2D em Godot 4.4+ / GDScript. Fase atual: **Beta 0.1
(movimentação e combate) e Beta 1 (primeira fase com cisterna, chave e portão)** de Niketas (Apúlia, 1064). Já tem movimento,
combo, esquiva, defesa e parry, o Reanimado com IA simples, interações (NPCs, oratório,
escada, bordas), HUD mínimo e debug F1–F9. Niketas tem 26 animações; o Reanimado ainda é
provisório: veja `contexto/arte/ANIMATION_MANIFEST.md`.

**O jogo principal começa no Prólogo** (`run/main_scene` = `scenes/environments/prologo/P01_cais.tscn`).
Cais jogável, Fase Beta 1 e demais mapas são só de teste.

Antes de trabalhar, leia: `contexto/projeto/PROGRESS.md` (onde estamos),
`contexto/arte/ART_DIRECTION.md` (regras de arte) e `contexto/projeto/ASSET_LIST.md` (o que falta).
Ao terminar, atualize `PROGRESS.md` e o status em `ASSET_LIST.md`.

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

- **Tela interna 640x360** (3x em 1080p). Personagens com 62–77 px.
- **Personagens: elenco V3** (promovido em 2026-12-21). PNGs prontos em
  `assets/characters/` e `assets/enemies/`, `<nome>_{equipado,livre}_{d,e}.png`,
  células 96x80, pés na linha 79. Paleta própria, fora de `palette.py` (exceção
  aceita pelo dono). A fonte está em `tools/sprites/elenco_v3/` (Node.js +
  ImageMagick 7); não edite os PNGs à mão sem pedido.
- **Cenário, paleta:** famílias legadas e catacumbas usam `tools/lib/palette.py` (nunca hex soltos;
  mudou? `python3 tools/build_palette.py`). As famílias V3 (porto, vale, montanha, povoado, Ócrida)
  usam rampas próprias dentro do gerador JS (`tools/sprites/elenco_v3/`), exceção aceita pelo dono.
  Não misture as duas fontes numa peça.
- **Atlas do ChatGPT:** fluxo do dono: o ChatGPT gera (`referencias/chatgpt/<letra>/`), o Claude analisa, edita e aplica no asset.
  `tools/sprites/atlas_chatgpt/processa_atlas.py` recorta as peças para `assets/environment/chatgpt/<letra>/`
  (32 cores por atlas); as cenas as usam por `arte_catacumbas.py` e `gen_prologo_graybox.py`. A escala se calibra pela colisão.
  Peça nova que substitui um asset vai para o **mesmo caminho oficial** (`tools/sprites/atlas_chatgpt/promove.py`) e o antigo
  vai para `assets/assets_antigos/` (com `.gdignore`; lista em `LEIA-ME.md`). Não rode os geradores JS antigos (`vale_v.js`,
  `povoado_h.js`, `montanha_m.js`): sobrescrevem as peças novas. Fundos: `nave_santa_sofia.py` (O03), `fundo_paredao.py` (M02) e `fundos_chatgpt.py` (parallax de P, V, M, H e O; `--promove` troca os oficiais).
  Os fundos oficiais ficam em `assets/backgrounds/<região>/` (`porto`, `vale`, `montanha`, `povoado`, `ocrida`);
  o que falta gerar ali está em `assets/backgrounds/FALTA_GERAR.md`.
  Troca no mesmo quadro do antigo, sem mexer na cena: `troca_direta.py` (tabela `PARES`; `--testar` só gera a prancha).
- **Reforma estética de cenário:** use a skill `imago-dei-reforma-assets` (`.claude/skills/`).
- Cenário é **mapa de pixel em ASCII** dentro de scripts Python em
  `tools/environment/`. Cada caractere é uma cor de rampa. O script gera PNGs
  em `assets/...`. O PNG é a saída e o `.py` é a fonte editável.
- Rode o gerador e **olhe o PNG ampliado** (Read na imagem) antes de dar por feito.
- Depois de mudar a cena, rode a captura de screenshots e olhe `docs/screenshots/*_x3.png`.
- **Texto: fonte bitmap Imago Pixel** (`assets/fonts/imago_pixel.fnt`), padrão do projeto
  (`gui/theme/custom_font`). Gerada por `tools/fonts/gen_pixel_font.py`; amostra em
  `docs/reference/fonte_imago_pixel.png`. Use sempre `font_size` 8 (escala 1:1; maiúsculas
  de 7 px, linha de 13 px). Falta um caractere? Desenhe no gerador, não use fonte vetorial.
- Godot instalado em `~/.local/bin/godot` (4.8).
- Origem dos personagens: centro dos pés. Chão do cais provisório: y = 288.
- **Fase Beta 1** (O Cais e a Muralha): `scenes/environments/fase_beta1.tscn`, mundo 3840x920 com
  câmera vertical, gerada por `tools/levels/gen_fase_beta1.py` a partir de `contexto/level_design/LEVEL_DESIGN_BETA1.md`.
  Edite o gerador, não a cena. Loop: Chave da poterna (cisterna) abre o Portão da muralha.
- Cena do protótipo: `scenes/environments/cais_jogavel.tscn` (Beta 0.1, mundo 1920x360,
  chão em y = 288). As peças vêm de `tools/sprites/elenco_v3/cais_jogavel.js`, com as cores
  do cais V3. O visualizador do elenco continua em `scenes/environments/cais_provisorio.tscn`.
  O Cais Imperial v1 (480x270) está posto de lado até ser refeito.
- Animação de personagem: 8–16 FPS, independente dos 60 FPS. O elenco V3 ainda é estático.
  O `SpriteAnimator` lê `data/animations/*.json` e usa a folha `<nome>_<anim>_{d,e}.png`
  quando ela existe; sem ela, mostra a pose estática marcada como PROVISÓRIA. **Nunca
  deforme, estique nem espelhe imagens estáticas para simular animação.**

## Gameplay (Beta 0.1)

- Jogador: `scenes/player/niketas_jogador.tscn` + `scripts/player/player.gd`. Máquina de
  estados com um script por estado em `scripts/player/states/`; as transições permitidas
  estão declaradas em `Player._build_states`.
- **Todos os parâmetros** ficam em `data/player/niketas_config.tres` (`PlayerConfig`),
  inclusive os golpes (`AttackData`). O F8 edita durante o jogo.
- Combate: `Hitbox`, `Hurtbox` e `HitInfo` em `scripts/combat/`. As camadas de física têm nome
  em `project.godot` (1 mundo, 2 plataforma fina, 3 jogador, 4 inimigo, 5–8 hurtboxes e
  hitboxes, 9 interação, 10 escada). O autoload `GameTime` faz hitstop, câmera lenta e congelamento.
- Depois de mexer na física, rode os testes:
  `godot --headless --path . -s res://scripts/debug/movement_test.gd` (42 verificações) e
  `.../fase_beta1_test.gd` (16 verificações). Caverna e rio da V03: `.../v03_caverna_test.gd` (12); portão e evento da ponte: `.../v03_portao_test.gd` (14). Comboio (P04 → V01/V02 → V03): `.../comboio_test.gd` (24). Chave do Vardan e corda D08 → D01: `.../chave_corda_test.gd` (15). Rode `movement_test` e `vardan_test` sem `--fixed-fps`. Marcos da história: `PrologoMarcos`. Boss Vardan: `.../vardan_test.gd` (29), arena `scenes/test/arena_vardan.tscn`; no jogo ele é o B01 da D08 (`BossArena`, teste `d08_arena_test.gd`, 14). Capturas da fase: `capture_fase_beta1.gd` → `beta1_*`.
- Screenshots das salas do Prólogo: `scripts/debug/capture_prologo.gd [-- p01 d02 ...]`, vistas em `data/captures/prologo_views.json`.
- Sala inteira em 1:1 (sem Niketas e HUD): `scripts/debug/capture_salas_inteiras.gd [-- p01 ...]` → `docs/screenshots/salas/` (+ `_area_<L>.png`).
- Screenshots da cena jogável: `scripts/debug/capture_gameplay.gd` → `docs/screenshots/beta01_*`.
- Vida e inventário **unificados**: o `Player` cria um nó `Health` (`player.vitals`) em `_ready`,
  `player.health` é só um atalho em float, e o `Inventory` filho do jogador aponta para esse `Health`
  (consumíveis curam via `Inventory.use`). `HitReaction` e os `modifiers` do inventário ainda não
  afetam o jogador. Cena de teste isolada: `scenes/test/teste_hp.tscn`.
- Fases ligadas por `Passage` (`scripts/level/passage.gd`, Area2D com `target_scene` e
  `entry`) e o autoload `SceneTransition`. Ele escurece a tela, troca a cena, põe o jogador
  no Marker2D `entry` e mantém a vida; `metadata/facing` no marcador define o lado.
  Hoje: borda leste do cais jogável ↔ borda oeste da Fase Beta 1. O inventário ainda não
  passa entre fases. Teste: `scripts/debug/passage_test.gd`.
- Música: autoload `Music` (`scripts/core/music_player.gd`), troca por cena com crossfade; trilhas
  geradas por `tools/audio/gen_music.py` em `assets/audio/music/`. M liga/desliga.
- SFX do jogador: `PlayerAudio` (`player.audio`, `scripts/player/player_audio.gd`) escuta estados, hitbox e
  quadro do sprite (passos). WAV gerados por `tools/audio/gen_sfx.py` em `assets/audio/sfx/`.
- Prólogo (Via Egnatia): graybox em `scenes/environments/prologo/`, gerado por
  `tools/levels/gen_prologo_graybox.py` a partir de `contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md`.
  Medidas do controlador (M0): `scripts/debug/m0_medicao_saltos.gd`. Edite o gerador, não as cenas.
- Em `.tscn` escrito à mão, as propriedades de script vêm **depois** da linha `script =`;
  antes dela o Godot as descarta sem avisar.

## Convenções de código

- GDScript com tipos estáticos, tabs, `class_name` em componentes reutilizáveis.
- Input só via ações registradas em `scripts/core/visual_settings.gd`.
  Toggles F1–F4 da vitrine chegam por sinais do autoload `VisualSettings`. Na cena
  jogável, o `DebugTools` desliga `showcase_hotkeys`, e as F1–F9 passam a ser do debug.
- Luzes que reagem a F3 vão no grupo `dynamic_lights`; fogo vai também em `night_lights`.
- Nomes de nós e pastas de cena em português; código e API em inglês.
- Cenas `.tscn` podem ser escritas à mão, mas valide abrindo no Godot.

## Rodar

```bash
godot --path .                              # abre o jogo
godot --path . --editor                     # abre o editor
python3 tools/build_palette.py              # regenera a paleta
godot --display-driver x11 --path . -s res://scripts/debug/capture_sectors.gd   # screenshots p/ revisão
godot --display-driver x11 --path . -s res://scripts/debug/capture_gameplay.gd  # screenshots da Beta 0.1
godot --headless --path . -s res://scripts/debug/movement_test.gd               # teste de física e combate
godot --headless --path . -s res://scripts/debug/passage_test.gd                # teste da passagem entre fases
```
