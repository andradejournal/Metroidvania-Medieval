# Vardan, o Sentinela Morto (boss)

Nome provisório. Pasta de assets: `assets/enemies/boss/vardan/`.
Ficha do dono, 2026-12-23.

## Identidade

- **Facção:** Almanasianos.
- **Altura:** 2,20 m.
- **Natureza:** guerreiro morto, cujo corpo foi reanimado e escravizado por uma entidade demoníaca.
- **Aparência:** historicamente medieval, como na referência. O traço principal é o **elmo
  pontiagudo com máscara antropomórfica**. O horror vem da imobilidade da face de metal sobre um
  corpo que não deveria estar vivo.
- **Som:** nenhuma expressão e nenhuma voz. Só o ruído da cota de malha, das botas e da espada
  arrastando no chão.

## Mecânica

| Elemento | Comportamento |
|---|---|
| Ataque pesado | Golpes de espada lentos e violentos. |
| Muralha de ferro | Usa o escudo para bloquear ataques frontais. |
| Marcha fúnebre | Avança sem recuar quando recebe golpes leves. |
| Segunda fase | Larga o escudo e empunha a espada com as duas mãos, com movimentos mais erráticos. |

## Escala do sprite

| Personagem | Altura | Sprite |
|---|---|---|
| Niketas | 1,80 m | 70 px |
| Vardan | 2,20 m | 86 px (o elmo pode somar alguns pixels) |

A proporção é a mesma: 70 × 2,20 / 1,80 ≈ 86 px.

## Notas técnicas (proposta do Claude, a confirmar)

- **Célula:** com 86 px e mais o elmo, a figura passa da célula 96x80 do elenco. Proposta:
  célula **128x112**, pivô (64, 111), pés na última linha, mantendo o padrão do elenco
  (`vardan_<anim>_{d,e}.png`, faixa horizontal).
- **Animações mínimas:** idle, walk (marcha lenta), attack pesado, block (escudo), transição de
  fase (largar o escudo) e, na fase 2, idle, walk e attack com as duas mãos. Também hurt e death.
- **Base de código:** pode partir do Reanimado (`scenes/enemies/reanimado_ia.tscn`). A "marcha
  fúnebre" é uma super armor contra golpes leves; o "muralha de ferro" é um bloqueio frontal que
  só cede pelas costas, a golpes pesados ou ao parry.
- **Sons:** malha, passos pesados e a espada arrastando entram em `tools/audio/gen_sfx.py`.

## Produção

- **Arte conceitual e sprites: o dono gera no Codex** (decisão de 2026-12-23). O Claude não gera esse boss.
- Entrega esperada em `assets/enemies/boss/vardan/`: poses `vardan_{equipado,livre}_{d,e}.png` e folhas
  `anim/vardan_<anim>_{d,e}.png`, faixa horizontal, célula 128x112, pés na linha 111, figura com ~86 px.
  Fundo transparente, pixel art sem antialiasing. Os lados `_d` e `_e` são desenhados, não espelhados.
- Depois da entrega, o Claude confere escala e pivô e monta a cena e o manifesto `data/animations/vardan.json`.
- **Entregue em 2026-12-23** e conferido: 4 poses e 11 folhas, célula 128x112, pés na linha 111,
  figura de 86–93 px, 52 cores, sem semitransparência; os lados `_e` foram desenhados (não são espelho).
  Animações: idle (4), walk (6), attack (6), block (4), hurt (4), phase_transition (5), idle_phase2 (4),
  walk_phase2 (6), attack_phase2 (6), hurt_phase2 (4), death (6).
- Cena só com o sprite (vitrine): `scenes/enemies/boss/vardan.tscn`.

## IA de boss (2026-12-23)

Cena jogável `scenes/enemies/boss/vardan_ia.tscn` + `scripts/enemies/vardan_ai.gd` (`VardanAI`).
Arena de teste: `scenes/test/arena_vardan.tscn` (uma tela, Niketas jogável, barra do chefe embaixo).
Teste automático: `scripts/debug/vardan_test.gd` (29 verificações).

| Estado | O que faz |
|---|---|
| DORMANT | Parado como estátua até o jogador chegar a 170 px. |
| MARCH | Anda até o jogador (14 px/s; fase 2: 24 px/s com paradas e arrancadas). Vira devagar (0,4 s): dá para passar por trás. |
| ATTACK | Golpe pesado: preparação 0,8 s, dano 24. Fase 2: preparação variável (0,4–0,85 s), dano 20, 40% de chance de repetir. |
| BLOCK | Fase 1, muralha de ferro: golpe leve pela frente é defendido, sem dano. Durante o golpe o escudo sai da frente. |
| STAGGER | Parry ou golpe de peso: guarda aberta por 1,2 s (fase 2: 0,9 s). |
| TRANSITION | Na metade da vida (100 de 200) larga o escudo; invulnerável por 1,3 s. |
| DEATH | Cai e o corpo fica; sinal `defeated`. |

- **Marcha fúnebre:** golpe leve que passa (por trás, durante o golpe dele ou na fase 2) tira vida mas não interrompe nem empurra.
- **Como vencer na fase 1:** parry no golpe pesado, golpe de peso (quebra a guarda), atacar pelas costas ou durante o golpe.
- Sem execução (golpe de misericórdia): o boss não morre de um golpe.
- Se o Niketas morre, a luta recomeça do zero quando ele volta (vida cheia, fase 1, dormente).
- Sinais para a sala: `awakened`, `phase_changed(fase)`, `defeated`. Todos os números são `@export`.
- **Falta:** sons (malha, passos, espada arrastando) e a sala definitiva.
- Vitrine: `scenes/test/teste_vardan.tscn`, ao lado do Niketas. ← → troca a animação, Espaço repete,
  V vira, W liga a marcha. Capturas: `scripts/debug/capture_vardan.gd` → `docs/screenshots/vardan_*`.

## Em aberto

- **Arte conceitual:** referência original e pranchas geradas em `referencias/vardan/`.
- **Onde ele luta:** pode ser o B01 do Prólogo (Guardião do ritual, D08), que o level design já descreve como
  "guardião almanasiano, corpo reanimado de aparência pesada", ou o Guardião do Portão da Beta 1.
- O nome final.

## Entrega de sprites (Codex, 2026-12-23)

- Quatro poses estáticas e animações em duas direções, com RGBA de transparência binária,
  altura de referência de 88 px incluindo o elmo e células de 128×112 px.
- Pranchas originais e revisão visual em `referencias/vardan/`; conversor em
  `tools/sprites/vardan/processa.py`.
- Nomes e quadros por direção:

| Animação | Quadros | FPS sugerido |
|---|---:|---:|
| `idle` | 4 | 6 |
| `walk` | 8 | 6 |
| `attack` | 8 | 7 |
| `block` | 4 | 8 |
| `phase_transition` | 5 | 6 |
| `idle_phase2` | 4 | 8 |
| `walk_phase2` | 8 | 7 |
| `attack_phase2` | 8 | 9 |
| `hurt` | 4 | 8 |
| `hurt_phase2` | 4 | 8 |
| `death` | 6 | 6 |

No ataque de ambas as fases, a lâmina avança no quadro 6 (índice 5). A transição
solta o escudo entre os quadros 3 e 4. É possível instanciar um escudo caído nesse ponto.
A animação de morte parte da postura sem escudo e termina deitada.
Ajustar FPS, hitboxes, deslocamento e pivô visual durante a integração no Godot.

### Revisão de movimento — estilo cambaleante

Idle, marcha e ataque de ambas as fases foram redesenhados com postura inclinada,
ombros caídos, balanço do tronco e passos arrastados. A marcha e os golpes passam
a oito quadros por direção. A velocidade horizontal acompanha a hesitação de cada
passo; o golpe conserva os tempos de combate e sincroniza a janela de dano com
o sexto quadro. Pranchas anteriores em `referencias/vardan/primeira_versao/`.
