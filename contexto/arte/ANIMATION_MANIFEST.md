# Manifesto de animações (Beta 0.1)

Fonte de verdade: `data/animations/niketas.json` e `data/animations/reanimado.json`.
O `SpriteAnimator` (`scripts/combat/sprite_animator.gd`) lê o manifesto. Se a folha de uma
animação existir, ele a usa sozinho. Se faltar, mostra a pose estática indicada em `placeholder`
e marca a animação como **PROVISÓRIA** (aparece no painel F1).

**Niketas: as 26 animações têm folha no pacote V4** (`Niketas_70px_Arte_V4`, 2026-12-21). **Reanimado: idle, walk, chase e attack prontos**, com hurt, stagger e death ainda provisórios.
Nada é deformado, esticado, interpolado nem espelhado por código. As folhas `_e` vêm espelhadas pelo pacote.

## Convenção das folhas

| Item | Valor |
|---|---|
| Célula | 128 x 112 px (Niketas, V4); o Reanimado ainda usa 96 x 80 |
| Organização | faixa horizontal, sem espaçamento: quadro 1 à esquerda |
| Pivô | Niketas (64, 111): última linha de pixels da célula, centro entre os pés. O offset do sprite é −(64, 112) |
| Pés | no chão, a linha de apoio fica na última linha. Quadros de ar (jump_rise, jump_apex, fall) ficam acima dela |
| Direção | duas folhas: `_d` (olha à direita) e `_e` (à esquerda, pré-espelhada; nunca `flip_h`) |
| Caminho | `assets/characters/niketas/anim/niketas_<anim>_<d/e>.png` |
| Altura | Niketas tem ~70 px em pé; agachado e na esquiva, menos |

Para trocar uma animação, substitua as duas folhas com o mesmo número de quadros e atualize
`frames`/`fps` no manifesto se mudar. Os tempos dos golpes (`data/player/niketas_config.tres`)
já batem com os quadros ativos do pacote. Se a arte mudar o quadro ativo, ajuste também os
tempos do golpe. Lembre que um `.png` substituído precisa de reimportação do Godot
(`godot --headless --path . --import`), senão o jogo segue usando o cache antigo.

## Niketas (V4)

| Animação | Estado(s) | Quadros | FPS | Loop | Golpe e quadros ativos |
|---|---|---|---|---|---|
| idle | IDLE | 12 | 6 | sim |  |
| walk | WALK | 8 | 12 | sim |  |
| run | RUN | 8 | 15 | sim |  |
| turn | TURN | 2 | 18 | não |  |
| jump_start | JUMP_START | 2 | 20 | não |  |
| jump_rise | JUMP_RISE | 2 | 8 | sim |  |
| jump_apex | JUMP_APEX | 1 | 6 | sim |  |
| fall | FALL | 1 | 6 | sim |  |
| land | LAND | 3 | 16 | não |  |
| crouch | CROUCH parado | 1 | 6 | sim |  |
| crouch_walk | CROUCH andando | 4 | 10 | sim |  |
| attack_01 | ATTACK_01 | 8 | 16 | não | ativo nos quadros 4 · prep. 0.19 s · ativo 0.06 s · rec. 0.25 s |
| attack_02 | ATTACK_02 | 8 | 16 | não | ativo nos quadros 3, 4 · prep. 0.12 s · ativo 0.12 s · rec. 0.25 s |
| attack_03 | ATTACK_03 | 8 | 14 | não | ativo nos quadros 4, 5 · prep. 0.21 s · ativo 0.14 s · rec. 0.21 s |
| air_attack | AIR_ATTACK | 4 | 13 | não | ativo nos quadros 2, 3 · prep. 0.08 s · ativo 0.15 s · rec. 0.08 s |
| block | BLOCK | 2 | 6 | sim |  |
| parry | PARRY | 5 | 15 | não | quadro 3 aparado |
| hurt | HURT | 3 | 12 | não |  |
| dash | DASH | 3 | 15 | não |  |
| death | DEATH | 8 | 12 | não |  |
| interact | INTERACT | 4 | 5 | sim |  |
| kneel | KNEEL | 4 | 8 | não |  |
| pray | PRAY | 8 | 5 | não |  |
| climb | CLIMB | 4 | 8 | sim |  |
| ledge_hang | LEDGE_HANG | 2 | 4 | sim |  |
| ledge_climb | LEDGE_CLIMB | 5 | 10 | não |  |

Os tempos de golpe são em segundos e não mudam com o FPS da animação. Cada golpe mapeia o
progresso do estado para o quadro: quadro = ⌊t / duração total × quadros⌋, então a hitbox
cai sobre os quadros ativos marcados acima.

**Pendências do pacote V4:**
- Os quadros `_e` foram espelhados no pacote, incluindo o símbolo do escudo: revisão manual antes da versão final.
- Há diferenças pequenas de silhueta e equipamento entre algumas folhas (vem de desenhos diferentes).
- Algumas poses são protótipos: virar, rezar, escalar, agachar e sequências curtas. Algumas reaproveitam desenhos.
- Alguns estados rodam abaixo de 8 FPS (idle, interact, pray, ledge_hang, e outros de 6 FPS): é a escolha do pacote, mas a regra do CLAUDE.md fala em 8–16.

## Soldado Imperial Reanimado

Caminho: `assets/enemies/almanasianos/reanimado01/anim/reanimado_<anim>_<d/e>.png`, mesma convenção, mas com célula 96 x 80.

| Animação | Quadros | FPS | Loop | Provisória usa | Observações |
|---|---|---|---|---|---|
| idle | 6 | 6 | sim | equipado | espasmos |
| walk | 8 | 8 | sim | equipado | patrulha arrastada |
| chase | 8 | 10 | sim | equipado | perseguição |
| attack | 9 | 10 | não | equipado | prep. 0,55 (legível) · ativo 0,12 · rec. 0,7 s; extensão nos quadros 4 e 5 |
| hurt | 3 | 10 | não | equipado | 0,35 s |
| stagger | 4 | 8 | sim | livre | depois do parry, 1 s |
| death | 10 | 10 | não | livre | 1 s, some aos poucos |

## Devotano, Kenosiano e Almanasiano

Cada inimigo tem folhas `idle` (6 quadros, 6 FPS, loop), `walk` (8 quadros, 8 FPS, loop) e `attack` (9 quadros, 10 FPS, sem loop) nas pastas `assets/enemies/<grupo>/anim/`. As matrizes de poses fazem parte do gerador `tools/sprites/elenco_v3/gen_enemy_animations.py`. A variante equipada é animada; as folhas `_e` são pré-espelhadas.

## Outros assets ausentes

- Efeitos sonoros (passos, golpes, metal do parry, impacto, ambiente): nenhum áudio no projeto.
- NPCs aliados (Eirene, Anselmo, Theodoros): só a pose estática; falta idle.
- Boneco de treino, oratório, escada e cantaria do cais jogável: gerados por
  `tools/sprites/elenco_v3/cais_jogavel.js`. São funcionais, mas não passaram por revisão de arte.
