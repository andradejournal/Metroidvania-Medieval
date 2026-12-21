# Manifesto de animações (Beta 0.1)

Fonte de verdade: `data/animations/niketas.json` e `data/animations/reanimado.json`.
O `SpriteAnimator` (`scripts/combat/sprite_animator.gd`) lê o manifesto. Se a folha de uma
animação existir, ele a usa sozinho. Se faltar, mostra a pose estática indicada em `placeholder`
e marca a animação como **PROVISÓRIA** (aparece no painel F1).

**Niketas: as 26 animações abaixo têm folha** (2026-12-21; `_e` é espelho por quadro, a retocar). **Reanimado: nenhuma pronta**, ainda usa a pose estática do elenco V3.
Nada é deformado, esticado, interpolado nem espelhado por código.

## Convenção das folhas

| Item | Valor |
|---|---|
| Célula | 96 x 80 px, sem espaçamento nem margem |
| Organização | faixa horizontal: quadro 1 à esquerda |
| Pivô | (48, 79): centro entre os pés, na última linha de pixels do pé |
| Pés | todos os quadros com o pé de apoio na linha 79 (exceto no ar) |
| Direção | duas folhas: `_d` (olha à direita) e `_e` (à esquerda, espelhada à mão; nunca `flip_h`) |
| Paleta | a do elenco V3 (`tools/sprites/elenco_v3/raster.js`) |
| Caminho | `assets/characters/niketas/anim/niketas_<anim>_<d/e>.png` |
| Altura | Niketas tem 70 px em pé (elmo incluso); agachado e na esquiva, até 44 px |

Para entregar uma animação, salve as duas folhas no caminho acima com o número de quadros do
manifesto. Não precisa mexer em código: a física não muda, porque golpes e estados contam o tempo
em segundos e a animação só acompanha.

## Niketas

| Animação | Estado(s) | Quadros | FPS | Loop | Provisória usa | Observações |
|---|---|---|---|---|---|---|
| idle | IDLE | 8 | 8 | sim | equipado | respiração, peso, tecidos, espada natural |
| walk | WALK | 8 | 10 | sim | equipado | passo militar, contato do pé nos quadros 1 e 5 |
| run | RUN | 10 | 12 | sim | equipado | tronco inclinado, manto reage |
| turn | TURN | 3 | 16 | não | equipado | troca de peso (só visual, o controle responde na hora) |
| jump_start | JUMP_START | 2 | 16 | não | equipado | preparação; o impulso sai no 1º quadro |
| jump_rise | JUMP_RISE | 2 | 10 | sim | equipado | subida |
| jump_apex | JUMP_APEX | 2 | 10 | sim | equipado | ápice |
| fall | FALL | 2 | 10 | sim | equipado | queda |
| land | LAND | 3 | 16 | não | equipado | 0,06 s leve / 0,16 s pesada |
| crouch | CROUCH parado | 2 | 8 | sim | equipado | ≤ 44 px de altura |
| crouch_walk | CROUCH andando | 6 | 10 | sim | equipado | |
| attack_01 | ATTACK_01 | 7 | 16 | não | equipado | prep. 0,10 · ativo 0,07 · rec. 0,265 s |
| attack_02 | ATTACK_02 | 8 | 16 | não | equipado | prep. 0,12 · ativo 0,08 · rec. 0,30 s |
| attack_03 | ATTACK_03 | 10 | 14 | não | equipado | prep. 0,20 · ativo 0,09 · rec. 0,425 s |
| air_attack | AIR_ATTACK | 6 | 16 | não | equipado | prep. 0,07 · ativo 0,10 · rec. 0,20 s |
| dash | DASH | 4 | 16 | não | equipado | 0,18 s, corpo baixo |
| block | BLOCK | 2 | 8 | sim | equipado | escudo à frente |
| parry | PARRY | 4 | 16 | não | equipado | |
| hurt | HURT | 3 | 12 | não | equipado | 0,3 s |
| death | DEATH | 10 | 10 | não | equipado | último quadro parado |
| interact | INTERACT | 4 | 8 | sim | livre | conversa |
| kneel | KNEEL | 6 | 10 | não | livre | 0,6 s |
| pray | PRAY | 12 | 8 | não | livre | sinal da cruz bizantino: testa, peito, ombro direito, ombro esquerdo |
| climb | CLIMB | 6 | 8 | sim | livre | |
| ledge_hang | LEDGE_HANG | 4 | 6 | sim | livre | mãos 52 px acima dos pés |
| ledge_climb | LEDGE_CLIMB | 5 | 16 | não | livre | 0,32 s |

Quadros de golpe sincronizados pelo progresso do estado: quadro = ⌊t / duração total × quadros⌋.

## Soldado Imperial Reanimado

Caminho: `assets/enemies/reanimated/anim/reanimado_<anim>_<d/e>.png`, mesma convenção.

| Animação | Quadros | FPS | Loop | Provisória usa | Observações |
|---|---|---|---|---|---|
| idle | 6 | 6 | sim | equipado | espasmos |
| walk | 8 | 8 | sim | equipado | patrulha arrastada |
| chase | 8 | 10 | sim | equipado | perseguição |
| attack | 9 | 10 | não | equipado | prep. 0,55 (legível) · ativo 0,12 · rec. 0,7 s |
| hurt | 3 | 10 | não | equipado | 0,35 s |
| stagger | 4 | 8 | sim | livre | depois do parry, 1 s |
| death | 10 | 10 | não | livre | 1 s, some aos poucos |

## Outros assets ausentes

- Efeitos sonoros (passos, golpes, metal do parry, impacto, ambiente): nenhum áudio no projeto.
- NPCs aliados (Eirene, Anselmo, Theodoros): só a pose estática; falta idle.
- Boneco de treino, oratório, escada e cantaria do cais jogável: gerados por
  `tools/sprites/elenco_v3/cais_jogavel.js`. São funcionais, mas não passaram por revisão de arte.
