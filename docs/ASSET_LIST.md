# IMAGO DEI — Lista de Assets

Status: `—` não iniciado · `RASCUNHO` em andamento · `OK` aprovado na revisão
visual · `SUBSTITUIR` abaixo do padrão, precisa de pixel artist humano.

Coluna **Modelo**: quem deve produzir (ver `CLAUDE.md`).
**O** = Opus (define o estilo) · **S** = Sonnet (segue um padrão já aprovado).

## Personagens

Elenco V3 (ChatGPT, promovido em 2026-12-21): poses estáticas de perfil, 4 variantes
cada (`equipado`/`livre` × `d`/`e`). **Falta animação** para todos.

| Asset | Pasta | Etapa | Modelo | Status |
|---|---|---|---|---|
| Niketas | assets/characters/niketas | 2 | 26 (anim/) | OK (animado; espelho do lado esquerdo a retocar) |
| Guillaume | assets/characters/guillaume | 2 | — | OK (estático) |
| Theodoros | assets/characters/theodoros | 5 | — | OK (estático) |
| Anselmo | assets/characters/anselmo | 5 | — | OK (estático) |
| Eirene | assets/characters/eirene | 5 | — | OK (estático) |
| Rurik | assets/characters/rurik | 5 | — | OK (estático) |
| Soldados imperiais secundários | assets/characters/niketas (variante) | 5 | — | — |

## Inimigos

| Asset | Pasta | Etapa | Modelo | Status |
|---|---|---|---|---|
| Devotano penitente | assets/enemies/devotanos | 2 | — | OK (estático) |
| Soldado reanimado | assets/enemies/reanimated | 2 | — | OK (estático) |
| Kenosiano contemplativo | assets/enemies/kenosianos | 5 | — | OK (estático) |
| Almanasiano | assets/enemies/almanasianos | 5 | — | OK (estático) |

## Cenário provisório

| Asset | Pasta | Status |
|---|---|---|
| Cais estático 640x360 (pacote V3) | assets/backgrounds/cais_provisorio.png | provisório |

## Interface e efeitos de combate

| Asset | Pasta | Status |
|---|---|---|
| Barra de HP (cabeça e HUD), desenhada em código | scripts/combat/health_bar.gd | RASCUNHO |
| Piscar de dano (shader) | assets/shaders/hit_flash.gdshader | RASCUNHO |
| Números de dano (fonte padrão 8) | scripts/combat/hit_reaction.gd | RASCUNHO (falta fonte bitmap) |

## Fundos (parallax)

> Tudo abaixo é do Cais Imperial v1, desenhado para 480x270 e personagens de 44 px.
> Está **posto de lado** e precisa ser refeito na escala nova (status efetivo: SUBSTITUIR).

| Asset | Camada | Etapa | Modelo | Status |
|---|---|---|---|---|
| Céu + nuvens + horizonte dourado | L1 | 3 | O | RASCUNHO |
| Mar Adriático, ilhas, barcos, montanhas | L2 | 3 | O | RASCUNHO |
| Falésias, aqueduto, cidade, cúpulas, fumaça | L3 | 3 | O | RASCUNHO |
| Arquitetura próxima (casas, muralhas, árvores) | L4 | 3–4 | O→S | RASCUNHO |
| Primeiro plano (cordas, folhagem, colunas) | L6 | 3–4 | S | RASCUNHO |

## Setor A: Cais Imperial (Etapa 3)

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Tileset do cais (calcário, escadas, fundação) | environment/tilesets | O | RASCUNHO |
| Plataformas de madeira | environment/architecture | S | — (prancha gerada, fora da cena) |
| Embarcação mercante bizantina | environment/props | O | RASCUNHO |
| Mastros, cordas, redes | environment/props | S | RASCUNHO |
| Ânforas, barris, caixas | environment/props | S | RASCUNHO |
| Guindaste manual | environment/props | S | RASCUNHO |
| Água + reflexos (animado) | effects | O | RASCUNHO |
| Gaivotas (animado) | effects | S | — (etapa 6) |
| Estandarte imperial bordô (animado) | environment/props | O | RASCUNHO |

## Setor B: Caminho das Oliveiras (Etapa 4)

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Tileset do caminho romano | environment/tilesets | S | — |
| Oliveiras (2–3 variações) | environment/vegetation | O | — |
| Ciprestes | environment/vegetation | S | — |
| Muros baixos, vegetação rasteira, ervas | environment/vegetation | S | — |
| Ruína romana + colunas quebradas | environment/architecture | O | — |
| Oratório + ícone de São Miguel danificado | environment/architecture | O | — |
| Casas de pedra com telhado de terracota | environment/architecture | S | — |
| Varal com tecidos (animado) | environment/props | S | — |
| Carroça abandonada | environment/props | S | — |

## Setor C: Portão da Fortaleza (Etapa 4)

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Tileset de muralha | environment/tilesets | O | — |
| Torres quadrangulares | environment/architecture | O | — |
| Portão em arco pleno + portas ferradas | environment/architecture | O | — |
| Capela bizantina + mosaico dourado | environment/architecture | O | — |
| Inscrições gregas | environment/architecture | S | — |
| Braseiros (animados) | environment/props | S | — |
| Bandeiras desgastadas (animadas) | environment/props | S | — |
| Destroços: ícones quebrados, armas, sangue seco | environment/props | S | — |

## Efeitos e UI

| Asset | Pasta | Etapa | Modelo | Status |
|---|---|---|---|---|
| Texturas de luz em pixel art (fogo, sol) | effects | 3 | O | RASCUNHO |
| Névoa marítima | effects | 3 | S | RASCUNHO |
| Folhas caindo, poeira iluminada | effects | 6 | S | — |
| Fumaça de chaminé | effects | 6 | S | — |
| Fonte bitmap para F1/F2 | fonts | 2 | S | — (usando fonte padrão sem antialias) |
| Escudo caído (prop do reanimado) | environment/props | 2 | O | SUBSTITUIR (escala antiga; fonte só no histórico do git) |
