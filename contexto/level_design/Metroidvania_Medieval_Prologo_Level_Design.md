# Metroidvania Medieval — Prólogo: Via Egnatia

**Documento de level design e pipeline de produção**  
Versão: 0.1 · Planejamento / blockout · 21/12/2026  
Engine-alvo: Godot 4.x · Jogo 2D side-scrolling · Pixel art autoral

> **Revisão v1.0 (23/12/2026, anotações do autor no esquema impresso):** a entrada das catacumbas passou
> de M02 para a **V03** (caverna sob o arco oeste da ponte, aberta quando os almanasianos fecham o portão;
> marco `ponte_bloqueada`, disparado pelo `EventoPonte` quando o comboio chega). O portão fica na ponta leste
> do tabuleiro e só abre com a chave (marco `portao_aberto`). O comboio se forma na **P04** (Guillaume é o
> porta-voz); Niketas limpa V01 e V02 (encontros obrigatórios), volta, e o comboio segue até a V03. De V01
> a M02, só almanasianos e reanimados. Onde as seções 4–6 divergem disso (EV03–EV07, NPCs da P03, elenco
> E01–E03 nessas salas), vale a revisão. O Vardan (B01, D08) carrega a chave: ela cai com a vitória, e
> uma corda (não um gatilho de pulo) leva da arena à D01. Sob a ponte corre um rio que não dá para atravessar a pé. M02 não liga mais a
> nenhuma sala D (o portal antigo está desmoronado). Onde este documento ainda fala em M02 ↔ D01 (EV09,
> EV15, T17), vale a revisão; a narrativa do comboio (P04, reconhecimento em V01/V02, portão da V03, chave
> do chefe da D08, corda D08 → D01) está sendo implementada por etapas. Ver `PROGRESS.md`.

> Este documento é um plano de implementação para o prólogo, não um mapa final ou um projeto Godot já testado. As dimensões, posições, falas e nomes locais são propostas de trabalho. A ordem narrativa é a premissa aprovada; os detalhes de balanceamento devem ser confirmados em jogo antes de congelar as salas.

---

## Sumário

1. [Visão geral e decisões narrativas](#1-visão-geral-e-decisões-narrativas)
2. [Padrões técnicos e convenções](#2-padrões-técnicos-e-convenções)
3. [Etapa 1 — Mapa bruto / graybox](#3-etapa-1--mapa-bruto--graybox)
4. [Etapa 2 — Inimigos, obstáculos e gameplay](#4-etapa-2--inimigos-obstáculos-e-gameplay)
5. [Etapa 3 — Assets e direção artística](#5-etapa-3--assets-e-direção-artística)
6. [Etapa 4 — NPCs, eventos e diálogos](#6-etapa-4--npcs-eventos-e-diálogos)
7. [Etapa 5 — Integração e sistemas no Godot](#7-etapa-5--integração-e-sistemas-no-godot)
8. [Etapa 6 — Áudio, interface e polimento](#8-etapa-6--áudio-interface-e-polimento)
9. [Etapa 7 — Testes, balanceamento e entrega](#9-etapa-7--testes-balanceamento-e-entrega)
10. [Backlog e ordem de produção](#10-backlog-e-ordem-de-produção)

---

# 1. Visão geral e decisões narrativas

## 1.1 Premissa

O jogo se passa em 1064, dez anos depois dos acontecimentos historicamente associados ao Grande Cisma de 1054. Uma delegação latina e uma delegação romano-bizantina tentam estabelecer um novo diálogo. A missão é fictícia; o eixo geográfico se inspira na Via Egnatia e nas paisagens do percurso ocidental, de Dirráquio a Ócrida.

Niketas, guerreiro romano-bizantino, integra a escolta. O prólogo apresenta a crise religiosa e política sem exigir que a divisão entre Oriente e Ocidente seja solucionada de imediato. O contato com uma ameaça sobrenatural obriga os dois lados a colaborar.

As três facções inimigas têm origens ficcionais:

- **Almanasianos:** praticantes de rituais que submetem corpos mortos à ação demoníaca. São a ameaça concreta do prólogo.
- **Devotanos:** ascetismo hipócrita, escrupulosidade e destruição de imagens e templos. Seus primeiros sinais aparecem na superfície, sem necessidade de um confronto decisivo agora.
- **Kenosianos:** confundem experiências místicas autênticas e enganosas. Permanecem misteriosos, podendo surgir apenas como indícios opcionais.

O mundo do jogo não deve representar as Igrejas latina e bizantina como facções inimigas. Os conflitos doutrinais são parte do contexto, enquanto as organizações sobrenaturais são criações do universo narrativo.

## 1.2 Decisão fundamental: continuidade do comboio

**Niketas não encontra o comboio destruído sem contexto.** Ele viaja com o grupo, atua como batedor e se afasta por ordem da escolta para investigar as passagens à frente. O comboio para junto à ponte do Genuso. Enquanto Niketas explora as ruínas próximas, o ataque acontece. Ele ouve o pedido de socorro e retorna.

Na mesma sala da ponte que viu anteriormente, Niketas encontra o combate em andamento. Após ajudar os sobreviventes, segue vestígios de inimigos que fugiram para o esconderijo. Um companheiro assume a segurança da delegação enquanto ele investiga. A exploração subterrânea torna-se uma consequência direta da emboscada, não uma missão desconectada.

Não é uma missão de escolta clássica: o jogador não precisa esperar carroças lentas durante toda a fase, e a saúde das carroças não é uma condição artificial de derrota. O comboio pode aparecer em pontos narrativos controlados, mantendo continuidade por meio de NPCs, diálogo, som e transições.

## 1.3 Fluxo narrativo

| Ordem | Região | Acontecimento |
|---|---|---|
| 0 | Roma e Constantinopla | Cinemáticas introdutórias curtas, sem mapa jogável obrigatório |
| 1 | Dirráquio | Desembarque, encontro das delegações e saída |
| 2 | Vale do Genuso | Viagem, função de batedor, parada junto à ponte |
| 3 | Ruínas próximas | Investigação interrompida por gritos de socorro |
| 4 | Ponte do Genuso | Retorno, ataque em andamento, defesa e resgate |
| 5 | Candávia | Perseguição, caminho montanhoso e descoberta da entrada |
| 6 | Catacumbas | Descoberta dos almanasianos, miniboss e atalho de volta |
| 7 | Superfície | Reencontro com a delegação e reorganização do comboio |
| 8 | Povoado | Contato com civis e sinais de outras doutrinas fictícias |
| 9 | Ócrida | Reunião em Santa Sofia, encerramento e abertura da campanha |

A direção macro é oeste → leste. A topografia real e as distâncias são condensadas para gameplay; viagens mais longas entre regiões podem ser comunicadas por cartelas, mudança de luz e pequenos intervalos de viagem. Não se pretende reconstruir cada edifício historicamente.

## 1.4 Pilares de level design

- A estrada liga os lugares; dungeons surgem como desvios coerentes, não como áreas arbitrárias.
- A distribuição da arquitetura e da topografia deve fazer sentido mesmo sem o protagonista.
- A verticalidade aumenta gradualmente: cais, vale, montanha, subterrâneo.
- A primeira dungeon ensina interconexões, atalhos, segredos e retorno.
- O backtracking importante modifica o cenário, acrescenta informação ou abre uma rota.
- A progressão obrigatória do prólogo não depende de uma habilidade futura, DLC ou missão secreta.
- Combates e diálogos devem alternar-se com períodos de exploração silenciosa.
- O jogador entende de onde veio, para onde vai e por que está mudando de direção.

## 1.5 Escopo

24 salas jogáveis planejadas. Meta inicial de 35–50 min na primeira visita, a validar; sem contar tentativas repetidas ou exploração exaustiva. O MVP deve priorizar a jornada completa e o loop de combate, não a quantidade de detalhes decorativos.

| Região | IDs | Salas | Ritmo sugerido |
|---|---|---:|---|
| Porto de Dirráquio | P01–P04 | 4 | 4–6 min |
| Vale do Genuso | V01–V04 | 4 | 7–10 min, incluindo retorno |
| Montanhas da Candávia | M01–M02 | 2 | 4–6 min |
| Catacumbas | D01–D08 | 8 | 12–17 min |
| Povoado | H01–H03 | 3 | 3–5 min |
| Ócrida | O01–O03 | 3 | 4–6 min |
| **Total** | | **24** | **34–50 min** |

Os interiores opcionais do povoado e as galerias urbanas são partes das salas existentes, não novas salas para o MVP.

---

# 2. Padrões técnicos e convenções

## 2.1 Escala provisória

| Parâmetro | Valor de planejamento |
|---|---|
| Viewport de referência | 640 × 360 px |
| Niketas | ~70 px de altura visual |
| Tile base | 32 × 32 px; detalhes menores em camadas visuais independentes |
| Módulo M | 640 × 384 px = 20 × 12 tiles |
| Câmera | Pode rolar dentro da sala; 24 px de diferença com a altura do módulo são intencionais |
| Sala básica | 1–2 módulos de largura |
| Salas longas | 2–3 módulos |
| Salas verticais | 2–3 módulos de altura |

A unidade é um **módulo de construção**, não uma tela de câmera exata. O módulo de 384 px evita fracionar tiles de 32 px. Não se deve escalar o sprite de Niketas só para satisfazer uma medida de tile.

### Parâmetros de movimentação para prototipagem

Não são valores canônicos. Medir o controlador em uma sala de teste antes de construir saltos:

- H = altura real da colisão do personagem.
- J = distância horizontal máxima de salto em condições normais, medida no protótipo.
- A = altura máxima alcançável de salto, medida no protótipo.
- Salto obrigatório iniciante: vão até 0,55 × J; desnível até 0,55 × A.
- Salto obrigatório intermediário: vão até 0,7 × J; desnível até 0,7 × A.
- Saltos opcionais difíceis: até 0,85 × J, depois de testar margem de erro.
- Corredor de passagem: preferir altura livre ≥ 1,5 × H (salvo áreas específicas de agachamento, se existir).
- Plataformas de aterrissagem: preferir largura livre ≥ 1,5 × H.
- Uma arena precisa de espaço para reagir, recuar, atacar e atravessar o inimigo quando essa opção fizer parte do combate.

O graybox usa retângulos sólidos, plataformas e volumes de câmera. Nenhuma dimensão de salto deve ser congelada sem testar a física implementada.

## 2.2 Eixos e posições

- Coordenadas locais de cada sala: origem no canto superior esquerdo; X cresce para a direita, Y para baixo.
- Na etapa 2, **X%** é a porcentagem da largura da sala, não uma coordenada global. Exemplo: X=60% em sala de 1.280 px → aproximadamente 768 px.
- Piso **B** = trajeto principal; **U** = nível superior; **L** = nível inferior. Em salas verticais: **T** = topo; **C** = centro; **F** = fundo. Cada marca deve ser projetada sobre a plataforma acessível no editor.
- As posições normalizadas são âncoras de planejamento, não pontos exatos de colisão. Ajustar ao chão, à largura do ator e à câmera no Godot.
- Leste = direita, oeste = esquerda no eixo de progressão. Uma sala pode ter retornos e percursos internos em sentido contrário.

## 2.3 Identificadores

- ID da sala: P01, V03, D08 etc.
- Porta: `V03_W` / `V03_E`, ou identificador de saída interna como `D01_SHORTCUT`.
- Marcador: `V03_E01` (inimigo), `V03_N01` (NPC), `V03_T01` (gatilho), `V03_I01` (item).
- Checkpoint: `CP_P03`, `CP_V03`, `CP_D01`, `CP_O03`.
- Estado de história: enum `ProloguePhase`, complementado por flags persistentes.

---

# 3. Etapa 1 — Mapa bruto / graybox

**Objetivo:** provar a geometria e a conectividade antes de adicionar inimigos, NPCs, sprites, itens, textos ou música.

## 3.1 Entregáveis

1. Mapa macro de salas com IDs e portas.
2. Cenas individuais com colisões de pisos, paredes, tetos, rampas e plataformas.
3. Camera bounds, pontos de entrada, saídas e percurso de retorno.
4. Cena isolada de teste do controlador.
5. Percurso percorrível apenas com as capacidades iniciais de Niketas.

Nesta etapa, a única entidade animada precisa ser um personagem de teste. Trechos ainda não implementados podem ser cinza; portas fechadas são volumes de bloqueio, ainda sem lógica narrativa sofisticada.

## 3.2 Mapa geral bruto

Diagrama **topológico**, sem escala geográfica. As linhas são conexões de salas; uma linha vertical pode ser uma escadaria, poço ou passagem em desnível.

```text
OESTE                                                                    LESTE

[P01]─[P02]─[P03]─[P04]─[V01]─[V02]─[V03]─[V04]─[M01]─[M02]─[H01]─[H02]─[H03]─[O01]─[O02]─[O03]


                             M02
                              │
                            [D01]────[D02]
                              ╎        │
                            [D08]    [D03]────[D05]
                              │        │
                            [D07]    [D04]
                              │        │
                              └─[D06]──┘
```

A entrada da dungeon é exclusivamente V03 ↔ D01 (revisão v1.0; antes era M02 ↔ D01). A linha pontilhada D08 ╎ D01 é a passagem de retorno, inicialmente fechada; nenhuma ligação direta M01 → D01 ou diagonal implícita existe. As salas externas são ligadas por transições entre regiões, condensando a distância histórica.

### Tabela de conexões especiais

| Conexão | Tipo físico |
|---|---|
| P04 ↔ V01 | Portão/limite regional |
| V03 ↔ V04 | Saída leste da ponte, acesso às ruínas |
| V04 ↔ M01 | Estrada que sobe para a Candávia |
| M02 ↔ H01 | Estrada de saída, porta controlável |
| V03 ↔ D01 | Caverna sob a ponte, acesso descendente (abre com o bloqueio do portão) |
| D01 ↔ D02 | Corredor superior |
| D02 ↔ D03 | Escada/descida |
| D03 ↔ D04 | Percurso para a galeria inferior |
| D03 ↔ D05 | Ramal lateral opcional |
| D04 ↔ D06 | Corredor na direção oeste |
| D06 ↔ D07 | Escada/subida à câmara |
| D07 ↔ D08 | Subida à arena |
| D08 ↔ D01 | Poço ou portão de atalho, liberado pelo lado D08 |
| H03 ↔ O01 | Entrada urbana |

Todas as outras ligações externas são simples transições W ↔ E no mapa principal.

## 3.3 Formato dos esboços em vista lateral

Os desenhos seguintes NÃO são mapas minimamente proporcionais; são padrões de geometria e direções. O quadro de medidas é a referência modular.

```text
#### = chão / sólido      ==== = plataforma atravessável por baixo
|    = parede             H    = escada / via vertical acessível
W/E  = saída lateral      T/F  = saída no topo/fundo
.    = espaço livre       G    = passagem física fechável (volume)
```

Em mapas brutos, nenhuma letra representa inimigo, personagem, loot ou evento narrativo.

### Área P — Porto de Dirráquio

```text
 P01                    P02                          P03                     P04
   cais                 armazéns                     praça                   portão
                        |======   ===|                                   ____ 
 W                      | H          |          ____                   |     |      E
###############___  ___#|#H##########|#########____###############_____|_____########
           pequeno desnível          saída do interior                    subida
```

| Sala | Módulos (L×A) | Geometria bruta e percurso |
|---|---:|---|
| P01 – Cais | 2×1 | Piso horizontal longo, um desnível baixo, margem de água não transitável e chegada claramente marcada. Saída E. |
| P02 – Armazéns | 2×2 | Piso B contínuo, mezanino U, escada/plataformas acessíveis desde B, recesso acima do corredor e retorno ao piso. W↔E. |
| P03 – Praça | 2×1 | Espaço amplo plano, patamar baixo, pequenos nichos que não interrompem a rota. W↔E. |
| P04 – Portão | 1×2 | Subida curta até muro, plataforma elevada opcional e passagem E; o corredor principal permanece acessível. |

**Critério:** entrar no porto e alcançar a estrada sem combate; explorar o mezanino e voltar ao piso inferior sem ficar preso.

### Área V — Vale do Genuso

```text
 V01                  V02                         V03                           V04
 estrada              ruínas baixas               ponte sobre o vale             ruínas elevadas
      ___                   ===                     ___________________                     ===
 W___/   \_____        ____|   |______             |                   |            _______/  |E
######################|###############____________|                     |__________|#########|
                                                ##|     ===   ===       |##
                                                ##|______#######________|##
                                                        caminho baixo
```

| Sala | Módulos | Geometria bruta e percurso |
|---|---:|---|
| V01 – Estrada florestal | 3×1 | Rampas suaves, solo firme, obstáculo baixo e dois trechos abertos. |
| V02 – Ruínas da estrada | 2×2 | Dois níveis: corredor B e plataforma U acessível por degraus; um recesso opcional no alto. |
| V03 – Ponte do Genuso | 3×2 | Ponte B plana o suficiente para carroças; margem oeste e leste largas; camada L opcional de pedras secas sob a ponte, com descida e subida por ambas as margens. |
| V04 – Ruínas da encosta | 2×2 | Subida B/U com saltos seguros e um mirante interno; saídas W/E no eixo da estrada. |

**Critério:** V03 deve ser uma boa sala tanto na ida quanto no retorno. V04 deve permitir que o jogador volte à ponte rapidamente (alvo: menos de 30–50 s de deslocamento desde seu ponto mais distante). Evitar longos trechos obrigatórios em subida durante a volta.

### Área M — Montanhas da Candávia

```text
 M01                                 M02
 subida e terraços                   desfiladeiro
                    ===              |== plataforma superior ==|
 W         ___      |                |                          |       E
___    ___|   |_____|___    _________|____     _____________ G _|_______
###|__|#################|__|#############| H |##########################
                                         | H | 
                                         | F | → D01
```

| Sala | Módulos | Geometria bruta e percurso |
|---|---:|---|
| M01 – Subida | 2×2 | Terraços rochosos, duas rotas locais (baixo e cima) que se reencontram. Saltos intermediários. |
| M02 – Desfiladeiro | 2×2 | Espaço de encontro de rotas, saída E para H01 com volume fechável. O portal antigo no alto da escadaria está desmoronado (sem acesso à D01). |

**Critério:** a entrada da dungeon deve ser visível ou facilmente identificável do caminho principal; o retorno do subterrâneo traz o jogador à mesma sala sem salto impossível.

### Área D — Catacumbas almanasianas

```text
                      entrada da V03
                            T
                         [D01]──────[D02]
                            G          H
                         [D08]      [D03]────[D05]
                            H          H
                         [D07]      [D04]
                            H          │
                            └────[D06]─┘

Rota estrutural: D01→D02→D03→D04→D06→D07→D08→D01
Ramal opcional:  D03↔D05
```

| Sala                | Módulos | Geometria bruta e percurso                                                                                                            |
| ------------------- | ------: | ------------------------------------------------------------------------------------------------------------------------------------- |
| D01 – Vestíbulo     |     1×2 | Entrada pelo topo; corredor E; acesso físico ao atalho por baixo, inicialmente fechado.                                               |
| D02 – Cripta        |     2×1 | Corredor baixo, dois patamares e recuo lateral; descida segura para D03.                                                              |
| D03 – Poço          |     1×3 | Plataforma central e patamares alternados. Saída inferior para D04 e lateral E para D05. Deve ser possível subir usando o kit básico. |
| D04 – Ossuário      |     2×2 | Galeria larga inferior, pequenas plataformas intermediárias; conexão a D03 e corredor para D06.                                       |
| D05 – Fosso lateral |     1×2 | Ramal opcional, descida curta, nicho isolado e retorno pelo mesmo acesso.                                                             |
| D06 – Celas         |     2×1 | Corredor com reentrâncias laterais rasas e saída de subida para D07.                                                                  |
| D07 – Câmara ritual |     2×2 | Salão de pé-direito alto, plataforma superior de observação, subida para D08.                                                         |
| D08 – Arena         |     2×2 | Piso central largo, duas extremidades de recuo e acesso superior ao atalho para D01.                                                  |

```text
 D03 — poço vertical      D04 — galeria           D08 — arena e atalho
       entrada T                                           T (D01)
   |====        |          |  ====    ====  |       |          H G |
   |       ==== |──D05     |                |       |          H   |
   |====        |          |                |       |              |
   |       ==== |          |####____########|       |##############|
   |____F_______|                  D06                 entrada inferior
```

**Critério:** percorrer a volta completa pela dungeon usando somente o kit inicial. D05 é totalmente opcional. O atalho D08→D01 reduz o retorno a muito menos que repetir a rota principal; permanece possível regressar manualmente se necessário.

### Área H — Povoado

```text
 H01                        H02                          H03
 entrada                    praça                        casas / saída
              ___              |===|                  |====  ====|
 W___________|   |_____________| H |__________________| H        |_______ E
###############################|#H#|##################|#H########|############
```

| Sala | Módulos | Geometria bruta e percurso |
|---|---:|---|
| H01 – Entrada rural | 2×1 | Estrada e pátio, transição gradual da montanha para a zona habitada. |
| H02 – Praça | 2×2 | Piso público largo, varanda/escada secundária; trajeto principal sem obstrução. |
| H03 – Casas e saída | 2×2 | Interiores representados por reentrâncias exploráveis na própria sala e plataforma superior opcional; saída E para Ócrida. |

### Área O — Ócrida

```text
 O01                      O02                        O03
 entrada urbana           pátio                      catedral
         ____                                        |===      ===|
 W______/    \___________     _____                  | H        H |
######################___|___|     |________________|#H########H#|####
                          pátio baixo                    nave principal
```

| Sala | Módulos | Geometria bruta e percurso |
|---|---:|---|
| O01 – Portão urbano | 2×2 | Acesso murado, escadas amplas e caminho em nível. |
| O02 – Pátio | 2×1 | Praça relativamente plana; acesso claro à igreja. |
| O03 – Santa Sofia | 2×2 | Nave ampla e galeria superior opcional acessível por escada. Ponto final de progressão. |

## 3.4 Regras de construção e revisão

- Portas emparelhadas: uma saída deve sempre apontar para uma entrada válida da sala vizinha.
- Na transição inversa, colocar o jogador de volta ao lado correto, fora do volume de transição, evitando loop de carregamento.
- Não colocar declive obrigatório com salto sem margem.
- Não usar fundo decorativo como piso de colisão.
- Testar caminho principal, ramais, backtracking e retorno pós-atalho.
- Reservar área nas duas margens de V03 para alterações futuras sem destruir o caminho de retorno.
- Usar apenas as habilidades que o prólogo efetivamente ensina.
- Na fase bruta, não adicionar armadilhas letais, adversários, rotas secretas escondidas por arte ou efeitos.

### Portão de aprovação da Etapa 1

- [ ] 24 cenas identificadas ou protótipos equivalentes, sempre com o ID correto.
- [ ] Percurso externo completo conectado em modo de teste.
- [ ] Grafo da dungeon sem ponta morta obrigatória ou desconectada.
- [ ] Passageiros podem ser simulados depois sobre o piso largo de V03.
- [ ] Câmera não revela o vazio externo involuntariamente.
- [ ] Distâncias de salto documentadas a partir do controlador real.
- [ ] Nenhuma sala exige arte, combate ou ficção para ser geometricamente percorrível.

---

# 4. Etapa 2 — Inimigos, obstáculos e gameplay

**Objetivo:** adicionar marcadores funcionais em cima da geometria congelada; ainda é permitido usar sprites de teste. Ajustar o espaço quando o combate revelar problemas, sem redesenhar toda a região.

## 4.1 Legenda dos mapas anotados

```text
e = inimigo inicial            a = inimigo da emboscada
u = morto reanimado            b = miniboss
n = NPC                        c = checkpoint
i = item opcional              t = gatilho de evento
g = portão narrativo           k = comboio em ponto designado
```

Os símbolos no mapa resumem a ocupação; a tabela de X%/piso abaixo é a fonte para posicionamento. Marcadores são implementados como nós editoriais (Marker2D), sem necessidade de arte definitiva.

### Mapa anotado por área

```text
Porto        [P01 n t]─[P02 i]─[P03 n c t]─[P04 k g t]
Vale         [V01 e]───[V02 e i]─[V03 k n c t | a]─[V04 e t g]
Montanha     [M01 a e]─[M02 a g t]
                            │
Dungeon                    [D01 c g]──[D02 u]
                             ╎             │
                           [D08 b t]    [D03 u i]──[D05 i]
                             │             │
                           [D07 u t]    [D04 u]
                             │             │
                             └─[D06 u t]───┘

Povoado      [H01 n]───[H02 n t]───[H03 n i]
Ócrida       [O01 n]───[O02 n]─────[O03 n c t]
```

O símbolo após a barra em V03 pertence a um estado diferente, nunca ao mesmo momento pacífico de chegada.

## 4.2 Catálogo provisório de inimigos

| ID | Arquétipo | Função | Comportamento de jogo |
|---|---|---|---|
| E01 | Saqueador da estrada | Tutorial de combate | Aproximação curta, golpe simples telegrafado, recuo, recuperação. |
| E02 | Vigia das ruínas | Combate em plataforma | Patrulha em faixa delimitada, percebe o jogador, ataque de alcance médio. |
| E03 | Assaltante do comboio | Emboscada | Pressão móvel com ataque previsível; inicialmente usa variante simples de E01. |
| E04 | Devoto almanasiano | Vínculo com a dungeon | Lutador humano; defesa ou golpe lento. Pode reaproveitar rig base, sem confundir com Devotanos. |
| E05 | Morto reanimado | Ameaça central | Movimento irregular estilizado, ataque lento e pausa, sem anatomia deformada nas sprites. |
| E06 | Vigia do ossuário | Segunda ameaça | Variante do reanimado com alcance maior e recuperação mais longa. |
| B01 | Guardião do ritual | Miniboss | Padrões bem telegrafados, duas fases simples ou uma fase com variação; vitória abre a saída. |

Por escopo, E01/E03/E04 podem usar a mesma base animada com variantes de roupa e comportamento; E05/E06 compartilham base de reanimado. O miniboss recebe identidade própria. Nenhuma quantidade numérica abaixo é balanceamento final.

## 4.3 Posicionamento por sala

X% = posição horizontal relativa; piso indicados em §2.2. Cada inimigo recebe um Marker2D com identificador único. Em sala de 2.560 px, por exemplo, X=40% → 1.024 px; o eixo Y será definido no piso correto. Use zona local de patrulha em vez de coordenadas absolutas globais.

| Sala | Inimigos (X%, piso) | NPCs, pickups, obstáculos ou marcadores |
|---|---|---|
| P01 | Nenhum | Niketas inicia em 8%B; marinheiro em 35%B; guarda em 78%B; saída E. |
| P02 | Nenhum | Item opcional 75%U; caixas com colisão baixa em 30%B, manter passagem; mezanino. |
| P03 | Nenhum | Delegações em 55–75%B; capelão/companheiro em 42%B; descanso 20%B; gatilho 45%B. |
| P04 | Nenhum | Carroças/guardas em 30–72%B; portão E, abre após reunião. |
| V01 | E01: 43%B | Zona de reação a 30–43%; caixa de suprimento 80%B; NPC da escolta apenas se necessário. |
| V02 | E01: 35%B; E02: 72%U | Item opcional 90%U; não exigir salto enquanto inimigo bloqueia a aterrissagem. |
| V03 – ida | Nenhum inimigo ativo | Comboio 20–65%B, junto à margem oeste e à ponte; NPC comandante 65%B; CP condicionado ao estado; ramal L com item opcional 50%L. |
| V03 – emboscada | E03: 28%B, 66%B; segundo grupo E03: 78%B, E04: 88%B | Gatilho W/E conforme retorno; carroças danificadas nas mesmas áreas; sobrevivente 15%B; saída E reabre após combate; CP após estabilização. |
| V03 – estabilizada | Nenhum obrigatório | NPCs reorganizam o comboio. Carroças/entulho em posição consistente; caminho W↔E aberto. |
| V04 | E02: 40%B; E01: 68%U | Mirante 78%U; gatilho da notícia em 82%U (alternativo na saída E); volume E fechado até defesa. |
| M01 | E03: 25%B (retirada roteirizada); E04: 60%B; E02/E03: 82%U | Rastros e passagem de terraços; o inimigo roteirizado pode escapar sem combate obrigatório; nunca depender de alcançar o ator fugitivo. |
| M02 | E04: 42%B; E04: 75%B, opcional | Ponto de investigação 70%B; entrada D01 50%F; estrada E fechada até concluir a investigação. |
| D01 | Nenhum | Descanso em 32%B; portão do atalho junto à saída inferior; pista visual do outro lado. |
| D02 | E05: 50%B | Primeiro reanimado isolado, espaço de recuo dos dois lados; ponto de revelação visual 75%B. |
| D03 | E05: 70%C (em plataforma larga) | Item opcional 22%T; descida por patamares; evitar inimigos em plataforma minúscula. |
| D04 | E05: 25%B; E05: 64%B; E06: 82%U | Ossuário e rota inferior; encontros separados por distância de câmera ou gatilho; evitar três ameaças simultâneas no MVP. |
| D05 | Nenhum obrigatório | Esconderijo secreto, item 78%F; luz/indício ambiental na entrada, caminho de volta garantido. |
| D06 | E05: 45%B; E04: 76%B | Evidência e sobrevivente opcional em recesso 82%B; não bloquear a porta da cela com hitbox. |
| D07 | E05: 30%B; E04: 70%B | Evidência ritual 62%B; ponto de observação 43%U opcional; passagem para a arena. |
| D08 | B01: 60%B | Entrada em 15%B; portas da arena; recompensa 60%B após a vitória; subida do atalho 85%B. |
| H01 | Nenhum | Civis 25%B, 65%B; atividade cotidiana; entrada da região. |
| H02 | Nenhum | Pregadores 58%B; morador em 22%B; civil que reage em 74%B; ponto de diálogo obrigatório. |
| H03 | Nenhum | Comerciante 38%B; civil 68%B; item opcional 80%U ou em interior acessível. |
| O01 | Nenhum | Guarda 32%B; NPC da delegação 75%B. |
| O02 | Nenhum | NPC em 55%B; acesso à igreja. |
| O03 | Nenhum | Autoridades e delegações agrupadas 45–78%B; descanso 16%B; gatilho de encerramento 50%B; galeria opcional. |

Locais de NPCs em cenas de grupo são âncoras, não ocupação de todos os atores no mesmo ponto. Distribuir os sprites em posições livres e bloquear apenas durante diálogos específicos.

## 4.4 Encontros de combate principais

### Tutorial: V01–V02

1. Primeiro inimigo isolado, visível antes de entrar em alcance.
2. Oferecer espaço largo para praticar ataque, defesa e esquiva apenas se implementados.
3. Segundo encontro com ameaça no alto, introduzindo combate em desnível.
4. Separar combate e salto obrigatório pelo menos no primeiro encontro.
5. Atravessar V01 e V02 não deve exigir derrotar todos os inimigos se for possível passar sem travar a narrativa.

### Emboscada: V03 — três estados da mesma sala

```text
V03_ANTES   (W) -- [k1] -- [k2] -- n -- ponte livre -- (E)
V03_ATAQUE  (W) -- n -- [k1*] a -- [k2*] -- a -- a / E04 -- (E:g)
V03_APOS    (W) -- n -- [k1*] -- [k2*] -- estrada livre -- (E)

k1/k2  = carroças intactas; k1*/k2* = mesmas carroças alteradas
a      = assaltante       n = NPC sobrevivente       g = saída controlada
```

- Antes: a camada de combate está desativada.
- Retorno: ativar grupo A (2 inimigos). Após término, grupo B (2 inimigos) entra a partir do lado leste, telegráfica e visivelmente. O jogador não precisa perseguir inimigos que saem do mapa.
- Após: inimigos obrigatórios derrotados, sobreviventes acessíveis; NPC explica fuga inimiga. As carroças permanecem danificadas.
- O atalho inferior da ponte não pode permitir ignorar o evento: coloque um gatilho que cobre as duas entradas da rota inferior e a saída E.
- A passagem inferior deve permanecer recuperável; se mesmo assim o layout favorecer pular o evento de forma frustrante, limitar a saída leste enquanto o combate está ativo sem prender o jogador no rio.
- Não provocar derrota automática por ficar longe do comboio durante a função de batedor.
- Não gerar inimigos na posição de entrada, na câmera imediatamente atrás de Niketas ou sobre uma plataforma de aterrissagem.

### Segunda ameaça: D02–D07

D02 introduz um morto reanimado isoladamente. D03 acrescenta verticalidade apenas depois de mostrar o padrão. D04 combina tipos em encontros espaçados; D06 e D07 introduzem contexto ritual e tensão. Evitar transformar todas as câmaras em arenas fechadas: o jogador deve poder explorar, escolher ramais e voltar.

### Miniboss: D08

**Proposta de combate ficcional:** guardião almanasiano, corpo reanimado de aparência pesada e desgastada. Não definir nome, silhueta final ou origem até a aprovação do design de personagem.

- Arena com centro plano e espaço lateral para esquiva.
- Ataque I: arco frontal telegrafado; janela evidente de recuperação.
- Ataque II: avanço curto; aviso visual distinto e término claro.
- Variação de ritmo perto da metade da vida, sem exigir golpe novo complexo.
- Sem inimigos adicionais no MVP, para ensinar leitura e punição de padrões.
- Ao morrer, Niketas retorna ao último checkpoint seguro; reiniciar o miniboss não exige repetir diálogos longos.
- Ao vencer, abrir a passagem D08→D01 e conceder prova narrativa; a prova não é uma habilidade obrigatória nova.

### Portão de aprovação da Etapa 2

- [ ] Todos os spawns usam IDs estáveis e não sobrepõem colisões.
- [ ] Tutorial, emboscada e miniboss são vencíveis com o kit inicial.
- [ ] Nenhum inimigo obrigatório pode cair em zona inacessível, travando a progressão.
- [ ] Os estados V03_ANTES, V03_ATAQUE e V03_APOS são navegáveis.
- [ ] O jogador consegue contornar NPCs e explorar os ramais sem quebrar eventos.
- [ ] D05 é opcional; o portão não depende de obter seu item.
- [ ] Playtest registra duração, dano sofrido, mortes e gargalos por sala.

# 5. Etapa 3 — Assets e direção artística

**Objetivo:** substituir a geometria e os marcadores de teste por arte autoral, sem alterar a lógica da fase já aprovada. Os recursos finais são produzidos por famílias reutilizáveis, não como uma imagem única de cada sala.

## 5.1 Direção artística geral

- Pixel art medieval de inspiração romano-bizantina, com referências do século XI.
- Cenários com profundidade, silhuetas legíveis, contraste e materiais reconhecíveis.
- Paleta variável por região, mas arte consistente quanto a escala, iluminação, tratamento de contornos e detalhamento.
- Evitar copiar personagens, cenários, níveis, interfaces ou assets de jogos existentes. Referências externas servem à pesquisa de materiais, composição e técnica, não como moldes para reprodução.
- Arquitetura religiosa deve remeter ao contexto da região e do período, evitando gótico tardio, armaduras de placas tardomedievais e elementos modernos deslocados.
- O jogador e os inimigos devem se distinguir do fundo; o terreno transitável deve ser compreensível sem contorno exagerado.
- Para motivos religiosos, pesquisa visual e histórica antes de criar mosaicos, afrescos, ícones e objetos litúrgicos.
- Violência e horror sobrenatural podem ser transmitidos por ambiente, sombra, som e expressão; não é necessário tornar toda cena explicitamente grotesca.

## 5.2 Ordem interna da passagem artística

1. **Tileset de colisão:** revestir primeiro o piso cinza e paredes. Arte não substitui colisão.
2. **Arquitetura e objetos grandes:** telhados, arcadas, carroças, escadarias, árvores e formações rochosas.
3. **Parallax:** horizonte, planos distantes, arquitetura e vegetação.
4. **Decoração:** vasos, lanternas, cordas, entulho, tecidos, barris e detalhes religiosos.
5. **Animações ambientais:** bandeiras, chamas, água, fumaça, partículas e árvores, moderadamente.
6. **Atores:** sprites finais de Niketas, inimigos, NPCs e miniboss; validar pivôs, colisões e escalas.
7. **Variantes narrativas:** estados intacto/danificado, portão aberto/fechado, posições dos sobreviventes.
8. **Revisão de legibilidade:** personagem e ameaças devem se destacar do cenário; reduzir densidade de decoração onde prejudicar o combate.

## 5.3 Famílias de assets

O projeto já tem materiais conceituais de Niketas e do cais. A compatibilidade técnica do pack existente não foi auditada neste documento. O primeiro passo é verificar dimensões, transparência, bordas, licenças, consistência visual e reutilização; não presumir que todos os sprites estão prontos para produção.

| Família | Assets mínimos | Regiões de aplicação |
|---|---|---|
| A01 — Pedra construída | Pisos, paredes, cantos internos/externos, blocos quebrados, escadas, rampas, arco simples, colunas | Todas as regiões |
| A02 — Madeira e comércio | Caixas, barris, sacos, vigas, portas, corrimãos, tábuas, cordas, carroça, variantes danificadas | Porto, vale, povoado, cidades |
| A03 — Natureza temperada | Terra, pedra natural, raízes, árvores, vegetação baixa, musgo, folhas, trilho de estrada | Estrada, montanha, povoado |
| A04 — Água e margens | Ondas, água corrente, margem, pilares e pedra de ponte | Porto, V03 |
| A05 — Arquitetura urbana | Fachadas modulares, telhas, balcões, portas reforçadas, janelas, guaritas, pavimentação | Porto, povoado, Ócrida |
| A06 — Subterrâneo | Pedra úmida, tetos de caverna, nichos, grades, correntes, plataformas, ossuário estilizado, velas | D01–D08 |
| A07 — Religioso | Ícones originais, afrescos/mosaicos, nichos, velas, luminárias, mobiliário e elementos litúrgicos adequados ao contexto | Porto, cidades, igreja, pistas narrativas |
| A08 — Efeitos | Poeira, água, fumaça, partículas de combate, sinais de impacto, pequenas chamas, luz ambiental | Todas, especialmente V03 e D |
| A09 — Atores | Niketas, companheiros, religiosos latinos e gregos, guardas, civis, inimigos, guardião | Conforme fase |

Produzir variações de canto, transição, interior e exterior antes de criar dezenas de props isolados. Um tileset incompleto de bordas pode multiplicar o retrabalho.

## 5.4 Aplicação detalhada por sala

| Sala | Assets de primeiro plano | Fundo / composição | Recursos exclusivos ou reaproveitados |
|---|---|---|---|
| P01 | Tábuas do cais, cais de pedra, barcos, cordas, barris, amarras | Mar Adriático, embarcações, muralhas distantes | Pack do cais a auditar; água e barco modular |
| P02 | Caixotes, vigas, piso de madeira, prateleiras, mezanino | Interior de armazém, janelas altas, luz filtrada | A02 reutilizado nos mercados e armazéns |
| P03 | Pavimento, arcadas, bancos, estandartes discretos, bagagens | Fachadas urbanas e porto distante | Grupo de autoridades e acompanhantes |
| P04 | Portão fortificado, dobradiças, escada, muro | Estrada além das muralhas | Portão reutilizável com estado aberto/fechado |
| V01 | Terra, pedras, musgo, troncos baixos | Bosque, colinas, caminhos distantes | A03 é o kit-base da superfície |
| V02 | Colunas quebradas, pedras antigas, restos de muretas | Árvores por trás das ruínas | Reaproveitamento de A01 com desgaste |
| V03 | Ponte, pilares, carroças intactas/danificadas, entulho e marcas do combate | Rio, barranco, vegetação ribeirinha; luz coerente nos três estados | Kit exclusivo da ponte + kit de transformação |
| V04 | Ruínas de vigia, muros baixos e degraus | Vale e elevações distantes | A01 + A03; manter silhueta do comboio distante apenas se coerente |
| M01 | Terraços rochosos, trilha, vegetação rala | Montanhas sobrepostas, névoa | A03 com variante de altitude |
| M02 | Fenda, portal antigo, escadaria, obstáculo na estrada | Penhascos e encosta | Portal e saída narrativa, sem símbolos explícitos demais |
| D01 | Arco, degraus, pedra úmida, portão superior | Silhueta da cripta e luz da superfície | A06, portão de atalho legível |
| D02 | Nichos funerários, arcos, candelas | Sombras profundas e corredor antigo | Introdução de A06 e E05 |
| D03 | Paredes de poço, patamares, escada, pedras salientes | Profundidade vertical com pouca distração | A06 adaptado a peças verticais |
| D04 | Nichos, ossuário, grades e plataformas | Galerias recuadas | Variações de arco e alvenaria |
| D05 | Fissuras, depósito escondido, item/totem discreto | Nicho natural | Kit de segredo: visual discreto e legível |
| D06 | Grades, portas de cela, correntes, tecido gasto | Corredor de celas | Portas interativas e indícios de vítimas |
| D07 | Mesa ritual ficcional, manuscritos, velas, pilares | Salão alto com luz controlada | Props inéditos da facção, identidade não confundida com culto cristão real |
| D08 | Piso de arena, arcos, portão, saída superior | Câmara de grande escala e sombras | Guardião original, animação própria e efeitos |
| H01 | Cercas, casas, cestos, vegetação cultivada | Terras e lago/paisagem distante quando apropriado | Combinação A02/A03/A05 |
| H02 | Mercado, bancos, bancas, varanda, vestígios de imagem danificada | Fachadas e telhados | NPC pregador e reação dos moradores |
| H03 | Casas, portas, suprimentos, prateleiras | Povoado e elevação | Interiores sem ampliar o número de salas |
| O01 | Muralha, portão, pedra urbana, escadas | Cidade em relevo | A01/A05 refinados |
| O02 | Pavimento, muros de pátio, arcadas | Exterior da catedral contextualizado | Reuso da arquitetura urbana |
| O03 | Nave, pilares, galeria, luminárias, mosaicos/afrescos, mobiliário | Profundidade arquitetônica da igreja | Kit A07 de maior acabamento; releitura autoral, não reconstrução exata |

## 5.5 Camadas e legibilidade

| Camada | Conteúdo | Colisão? |
|---|---|---|
| BG_FAR | Céu, mar, montanhas, horizonte urbano | Não |
| BG_MID | Edifícios distantes, árvores, arcadas recuadas | Não |
| BG_NEAR | Paredes de fundo, nichos e interior | Não |
| WORLD_SOLID | Piso, paredes e estruturas de gameplay | Sim |
| WORLD_ONEWAY | Plataformas atravessáveis por baixo | Sim, unidirecional |
| PROPS_BACK | Objetos atrás do jogador | Apenas props devidamente sinalizados |
| ACTORS | Niketas, NPCs, inimigos e projéteis | Conforme função |
| PROPS_FRONT | Folhagens, pilares de moldura, objetos no primeiro plano | Normalmente não |
| FX | Névoa, água, poeira, fumaça, partículas | Não, salvo hazard explícito separado |
| UI | HUD e elementos de diálogo | Não |

O primeiro plano não deve esconder inimigos ativos, nem fazer uma plataforma parecer acessível quando não é. Elementos de fundo não devem parecer piso transitável.

## 5.6 Variantes de arte para V03

| Elemento | Ida | Emboscada | Após |
|---|---|---|---|
| Carroça A/B | Intacta | Danos visíveis em posições coerentes | Mantém os danos |
| Guardas/civis | Parados ou conversando | Recuados ou pedindo socorro | Reorganizando-se |
| Objetos | Cargas e caixas estáveis | Alguns props deslocados | Entulho permanece |
| Luz/FX | Luz ambiente normal | Fumaça e poeira pontuais | Fumaça diminui |
| Geometria | Ponte transitável | Acessos controlados e pequenos obstáculos | Rotas principais reabertas |
| Som | Rio e conversa | Combate, carroças, pedidos de ajuda | Rio, vozes e silêncio relativo |

Separar essas variantes de arte em subcenas ou grupos, sobre a mesma colisão base. Evitar renderizar três imagens inteiras da sala. O estado de danos é persistente após o evento: uma transição ou recarga do save não restaura magicamente a carroça.

## 5.7 Organização, nomenclatura e revisão de sprites

Estrutura de recursos sugerida:

```text
assets/
  actors/
    niketas/
    enemies/{e01,e02,e03,e04,e05,e06,b01}/
    npcs/
  tilesets/
    stone/
    wood/
    terrain/
    urban/
    crypt/
    church/
  props/
    shared/
    port/
    road/
    caravan/
    dungeon/
    village/
    city/
  backgrounds/
  fx/
  audio/
  ui/
```

Usar nomes como `stone_wall_inner_corner.png`, `caravan_wagon_intact.png`, `caravan_wagon_damaged.png`, `niketas_idle_70px.png`. Não misturar escala de exportação 1×, upscale de preview e sprites finais. Definir pivô de pés consistente nos atores; armas e ataques são alinhados ao corpo sem esticar os membros.

### Portão de aprovação da Etapa 3

- [ ] Tiles finais preservam a colisão aprovada no blockout.
- [ ] Personagens mantêm proporções, pés, armas e anatomia coerentes em todos os frames.
- [ ] Todas as peças de borda e transição necessárias estão no atlas.
- [ ] Três estados visuais de V03 consistentes e sem reposicionar o comboio sem justificativa.
- [ ] Salas permanecem legíveis com os fundos e efeitos habilitados.
- [ ] Assets principais reutilizados entre áreas quando historicamente e visualmente adequados.
- [ ] Registrar origem/autoria/licença de todos os recursos reutilizados.

---

# 6. Etapa 4 — NPCs, eventos e diálogos

**Objetivo:** inserir a narrativa nos pontos de gameplay testados, sem interromper desnecessariamente o jogador e sem quebrar a ordem das ações.

As falas abaixo são rascunhos originais em português. Nomes dos acompanhantes, formulações teológicas e tratamento histórico devem ser aprovados antes da localização definitiva. Rótulos de função são usados para não fixar identidades que ainda não foram decididas.

## 6.1 Regras de comunicação

- Conversas obrigatórias: curtas, com objetivo legível ao final.
- Conversas opcionais: contexto político, religioso, cultural e personagens.
- Informações essenciais não dependem apenas de ouvir áudio; usar subtítulo e, quando necessário, atualização do objetivo.
- Não travar o controle por longos diálogos no meio de combate.
- Não repetir automaticamente a mesma conversa a cada retorno à sala.
- Permitir avançar/reler ou pular cinematics quando houver recursos para isso.
- Indicar que a urgência da emboscada é narrativa; não existe cronômetro oculto de morte de NPCs.

## 6.2 Roteiro de eventos

| ID | Sala | Condição | Ação / fala | Objetivo seguinte |
|---|---|---|---|---|
| EV00 | Cinemática | Novo jogo | Alternância entre Roma e Constantinopla, notícias de tensões e preparação de missão. | Chegar a Dirráquio |
| EV01 | P01 | Primeira entrada | Niketas desembarca; instruções simples de movimento/interação. | Encontrar a delegação |
| EV02 | P03 | Conversa principal | Apresentação do encontro e atribuição da escolta. | Dirigir-se ao portão |
| EV03 | P04 | EV02 concluído | Partida do comboio, transição de região. | Seguir pela estrada |
| EV04 | V03 | Primeira chegada | Chegada à ponte; carroças estacionam; comandante pede reconhecimento. | Investigar as ruínas |
| EV05 | V04 | Mirante ou tentativa de sair a E | Gritos/som distante; sinal e objetivo mudam para retorno. | Voltar à ponte |
| EV06 | V03 | Retorno após EV05, qualquer acesso | Estado ATAQUE, grupos de combate e resposta de civis. | Defender o comboio |
| EV07 | V03 | Todos os inimigos obrigatórios vencidos | NPC confirma sobreviventes e fuga dos inimigos. A escolta permanece; Niketas segue indícios. | Investigar Candávia |
| EV08 | M01 | Primeira visita após EV07 | Breve aparição de fugitivo, rastros que levam ao desfiladeiro. | Seguir os vestígios |
| EV09 | M02 | Aproximação à entrada | Descoberta da passagem subterrânea; bloqueio justificado da estrada. | Entrar nas catacumbas |
| EV10 | D02 | Aproximação de E05 | Revelação visual de morto reanimado, sem explicação completa. | Investigar o subterrâneo |
| EV11 | D06 | Interação com evidência principal | Indício de que não são viajantes desaparecidos por acaso. | Encontrar a origem dos rituais |
| EV12 | D07 | Interação com evidência ritual (obrigatória) | Revelação dos almanasianos e sua prática sobrenatural. Não ensinar métodos rituais. | Alcançar a câmara final |
| EV13 | D08 | Entrada na arena após EV12 | Fechamento das portas internas; início do miniboss. | Vencer o guardião |
| EV14 | D08 | B01 vencido | Conceder prova narrativa; liberar passagem D08→D01. | Sair das catacumbas |
| EV15 | M02 | Retorno pela entrada D01, EV14 | Sinal de que a estrada pode ser reaberta; notícia para a escolta. | Reencontrar o comboio na ponte |
| EV16 | V03 | EV15 concluído e jogador retorna | Reunião com grupo estabilizado; relatório e autorização de continuação. | Seguir para Ócrida |
| EV17 | H02 | Conversa/presença após EV16 | Pregador e reação de moradores; primeiros indícios devotanos. | Chegar à cidade |
| EV18 | O01 | Entrada após EV17 | Guardas recebem as delegações. | Ir a Santa Sofia |
| EV19 | O03 | Interação com autoridades | Reunião e apresentação das evidências. | Encerrar prólogo |

**Cuidado com o retorno:** EV15 não teleporta o jogador. O trajeto M02→M01→V04→V03 permanece aberto e o relatório em V03 é importante para preservar a continuidade. Após EV16, M02→H01 é liberado. Para não impor um segundo longo percurso repetitivo, pode-se oferecer em V03 uma opção explícita de viajar com o comboio até a saída de M02, via fade e transição coerente. O jogador também pode caminhar e explorar manualmente. Essa viagem não é um fast travel geral; fica disponível após o reencontro e só para o trecho já percorrido.

## 6.3 Scripts de diálogo — rascunho

### EV00 — Roma e Constantinopla

**Roma, entre cortes:** um religioso latino conversa com seu superior sobre a importância de preservar o diálogo apesar das divisões.

> Superior latino: “É precisamente quando a confiança se enfraquece que devemos ouvir com maior atenção.”

**Constantinopla:** uma autoridade imperial orienta seus representantes sobre a segurança da missão.

> Autoridade imperial: “A viagem não resolverá todas as nossas divergências. Mas deixemos que as palavras tenham a oportunidade que ainda lhes resta.”

Corte para Dirráquio. Cartela de local e ano.

### EV02 — Encontro das delegações, P03

> Religioso latino: “Agradecemos a escolta. Há notícias inquietantes sobre a estrada.”  
> Religioso bizantino: “O caminho para Ócrida exige cautela. Seguiremos juntos.”  
> Comandante: “Niketas, faça o reconhecimento das passagens. Quando houver perigo, informe-nos antes de prosseguir.”  
> Niketas: “Entendido. Manterei o caminho seguro.”

Objetivo: **Acompanhe o comboio pela Via Egnatia.**

Este diálogo justifica a liberdade de avançar, não uma separação arbitrária dos NPCs.

### EV03 — Partida, P04

> Guarda: “As carroças estão prontas. Devemos alcançar a próxima parada antes de escurecer.”

Atores caminham até a borda leste durante uma breve sequência; transição para V01. Em V01/V02, Niketas pode explorar adiante. O comboio é comunicado por vozes, rastros, breves passagens fora de combate e sua chegada a V03; não simular toda a viagem continuamente.

### EV04 — Parada na ponte, V03

> Comandante: “Vamos dar descanso aos animais junto à ponte. Há uma construção na encosta. Confira se a estrada adiante está livre.”  
> Companheiro: “Nós permaneceremos aqui.”

Objetivo: **Reconheça as ruínas próximas.**

### EV05 — Na encosta, V04

Som distante de uma carroça e um grito; breve pausa ou reação de Niketas. Não retirar o controle se ele estiver saltando ou em combate ativo. Ao tentar atravessar a saída leste antes de investigar, o mesmo evento é disparado de modo seguro.

> Voz distante: “À ponte! Socorro!”  
> Niketas: “O comboio!”

Objetivo: **Volte à ponte do Genuso.**

### EV06–EV07 — Combate e sobreviventes, V03

O jogador entra e vê o combate já em andamento. Não obrigá-lo a assistir à destruição do comboio como espectador passivo.

Após a defesa:

> Companheiro: “Alguns fugiram pela encosta. A escolta está ferida, mas cuidaremos dos sobreviventes.”  
> Religioso: “Aquilo não parecia um simples ataque de saqueadores.”  
> Comandante: “Investigue a passagem. Permaneceremos juntos até seu retorno.”  
> Niketas: “Vou descobrir de onde vieram.”

Objetivo: **Siga os vestígios para Candávia.**

### EV09 — Entrada da dungeon, M02

> Niketas: “Uma passagem abaixo da estrada... os vestígios terminam aqui.”

Objetivo: **Explore as catacumbas.**

A entrada é uma construção ficcional inserida na paisagem, não apresentada como monumento histórico real.

### EV10–EV12 — Descoberta, D02/D06/D07

D02: primeira criatura se move apesar de sinais de morte. Breve reação de Niketas após o combate.

> Niketas: “Isto não pode ser um homem vivo.”

D06: evidência de pessoas mantidas em cativeiro. Um sobrevivente pode ser incluído como diálogo opcional, se for compatível com a fuga narrativa.

> Sobrevivente (opcional): “Ouvi vozes. Chamavam aquilo de renascimento.”

D07: documento ficcional curto, apresentado como prova:

> “A morte não lhes restitui a vontade. O corpo permanece sujeito a algo que não lhe pertence.”

Niketas compreende que não se trata de ressuscitar a pessoa. Não detalhar um procedimento ritual; o conteúdo serve à ficção e à caracterização moral dos almanasianos.

Objetivo: **Interrompa a atividade do subterrâneo e leve as provas.**

### EV14–EV16 — Vitória e reencontro

D08: confirmação visual de vitória e abertura do atalho. Não inserir longa cinemática dentro da arena.

M02: exposição da passagem que volta a ser segura.

Na ponte:

> Niketas: “Encontrei um esconderijo sob a montanha. Os mortos eram servos de algo que os dominava. Trouxe provas.”  
> Religioso latino: “Então aquilo ultrapassa o que imaginávamos.”  
> Religioso bizantino: “Devemos levar este testemunho a Ócrida.”  
> Comandante: “A escolta está pronta para prosseguir. Faremos a travessia juntos.”

Objetivo: **Siga a delegação até Ócrida.**

### EV17 — Povoado, H02

O pregador devotano defende a destruição da arte sacra em nome de uma pureza fictícia. A conversa é desconfortável, mas não exige combate.

> Pregador: “Dizem que estas imagens conduzem os homens à piedade. Eu digo que devem ser quebradas.”  
> Morador: “Minhas crianças cresceram olhando para elas. Não vejo pecado nisso.”  
> Niketas (para companheiro): “Já não parecem ser casos isolados.”

Uma conversa opcional pode mencionar um grupo místico desconhecido, sem revelar os Kenosianos como ameaça principal.

### EV19 — Catedral, O03

> Religioso latino: “Não ignoramos o que nos divide.”  
> Religioso bizantino: “Nem podemos ignorar o que ameaça ambos.”  
> Niketas: “Se os documentos forem verdadeiros, o esconderijo era apenas um deles.”  
> Autoridade presente: “Preservemos as provas. Não deixaremos que isto se espalhe sem resposta.”

Encerramento: as delegações discutem como levar as notícias às respectivas autoridades e dar prosseguimento à investigação. A campanha posterior pode determinar se Niketas parte imediatamente, retorna a Dirráquio ou permanece em Ócrida. Não criar essas regiões agora.

## 6.4 NPCs e comportamento

- Em momentos estáveis: idle, fala, pequenas animações e patrulha restrita.
- Grupo de delegação: controlar por slots fixos e pequenos deslocamentos, evitando simulação de caravanas por dezenas de salas.
- Viajantes e civis não devem empurrar o personagem nem bloquear a única passagem; usar colisões de interação em vez de colisão sólida.
- Atores em combate podem representar guardas e sobreviventes, mas a vitória depende apenas dos inimigos obrigatórios contabilizados.
- Estado visual de feridos deve ser coerente após o evento, sem regeneração narrativa ao sair e voltar.
- Diálogo de primeira visita e de revisita são diferentes; após EV16 a ponte não oferece novamente a instrução de batedor.

### Portão de aprovação da Etapa 4

- [ ] A missão de Niketas é explicada antes de afastá-lo do comboio.
- [ ] O ataque começa em seu afastamento e é jogado durante o retorno.
- [ ] Existe motivo explícito para entrar nas catacumbas.
- [ ] O reencontro ocorre antes de abrir o caminho para o povoado.
- [ ] Objetivos correspondem à fase atual e são recuperáveis ao carregar o jogo.
- [ ] Não há falas duplicadas ou eventos acionáveis fora de ordem.
- [ ] Falas e detalhes históricos/teológicos foram revisados antes de tornar o roteiro definitivo.

---

# 7. Etapa 5 — Integração e sistemas no Godot

Esta seção descreve arquitetura proposta, não código compilado. As APIs e estrutura precisam ser adaptadas à versão do Godot e ao projeto existente.

## 7.1 Estrutura de cenas e dados

```text
scenes/
  player/Niketas.tscn
  ui/HUD.tscn
  ui/MapMenu.tscn
  ui/DialogueUI.tscn
  level/
    common/RoomBase.tscn
    P/P01.tscn ... P04.tscn
    V/V01.tscn ... V04.tscn
    M/M01.tscn ... M02.tscn
    D/D01.tscn ... D08.tscn
    H/H01.tscn ... H03.tscn
    O/O01.tscn ... O03.tscn
  actors/enemies/
  actors/npcs/
  props/
  effects/
data/
  rooms/
  map/
  dialogue/
  encounters/
scripts/
  core/
  player/
  levels/
  ai/
  ui/
  dialogue/
```

Proposta de nó para cada sala:

```text
RoomBase (Node2D)
├── Geometry
│   ├── Solid
│   └── OneWay
├── Backgrounds
├── PropsBack
├── Markers
│   ├── Entrances
│   ├── EnemySpawns
│   ├── NPCSpawns
│   └── ItemSpawns
├── Actors
├── StoryVariants
├── StoryTriggers
├── EncounterController
├── Exits
├── CameraBounds
├── FrontDecor
└── AmbientFX
```

Separar nós de colisão e arte. Se uma cena tiver tilemaps, usar a solução adequada à versão instalada do Godot; não amarrar o documento a uma API que ainda não foi conferida. A colisão base de V03 permanece compartilhada entre os estados.

## 7.2 Máquina de estados narrativa

Estados monotônicos para o prólogo:

| Fase | Descrição | Condição de entrada |
|---|---|---|
| INTRO | Início | Novo jogo |
| PORT_MEETING | Delegações no porto | EV01 |
| ROAD | Partida | EV03 |
| SCOUT | Reconhecimento da encosta | EV04 |
| AMBUSH_ACTIVE | Retorno à ponte necessário | EV05 |
| AMBUSH_CLEARED | Inimigos obrigatórios derrotados e escolta instruída | EV07 |
| TRACKING | Caminho de perseguição | EV08 |
| DUNGEON | Investigação subterrânea | EV09 |
| BOSS_CLEARED | Guardião vencido e prova adquirida | EV14 |
| REPORT | Retorno à escolta | EV15 |
| RESUMED | Relatório entregue na ponte | EV16 |
| OHRID | Chegada à cidade | EV18 |
| COMPLETE | Encerramento do prólogo | EV19 |

Flags complementares:
- `port_meeting_done`
- `bridge_enemy_group_a_done`, `bridge_enemy_group_b_done`
- `bridge_report_done`
- `dungeon_evidence_found`
- `boss_defeated`
- `shortcut_open`
- `village_event_done`
- `optional_items_collected` (conjunto por IDs)
- `visited_rooms` (conjunto por IDs)
- `dialogues_seen` (conjunto por IDs)

Não é necessário salvar todos os NPCs ou inimigos comuns individualmente, desde que as regras de respawn sejam claras. Eventos principais, itens únicos, atalhos e progresso narrativo precisam de persistência.

### Lógica conceitual de V03

```text
Ao carregar V03:
  se fase anterior a AMBUSH_ACTIVE:
      configurar visual pacífico
      desativar grupos hostis da emboscada
      mostrar comboio em parada (se fase SCOUT)
  se AMBUSH_ACTIVE:
      configurar visual de ataque / danos
      ativar grupos pendentes
      manter saída E controlada até defesa concluída
      manter acesso W para recuo
  se fase a partir de AMBUSH_CLEARED:
      configurar visual de situação estabilizada
      manter danos e sobreviventes coerentes
      desativar grupos obrigatórios já vencidos
      liberar saída E
  se fase REPORT:
      habilitar diálogo de reencontro
  se fase a partir de RESUMED:
      habilitar travel assist opcional e estado de comboio partido
```

O controle de fase pertence a um sistema único (ex.: autoload StoryState), não a flags independentes espalhadas sem sincronização. Eventos repetidos devem ser idempotentes: chamar EV14 duas vezes não gera duas provas nem duplica o item.

## 7.3 Matriz de travas e atalhos

| Porta / passagem | Antes | Depois | Comportamento de fallback |
|---|---|---|---|
| P04→V01 | Fechada | EV02/03 concluídos | Ponto de interação leva de volta à reunião |
| V03→V04 | Aberta na ida | Fechada temporariamente durante a defesa; reaberta em EV07 | Gatilho cobre acesso pela rota baixa |
| V04→M01 | Fechada | EV07 concluído | Tentativa na fase SCOUT dispara notícia de retorno |
| V03→D01 | Abre com o bloqueio do portão (ponte_bloqueada) | Continua acessível | Não fecha com jogador dentro |
| M02→H01 | Fechada | EV16 concluído | Objetivo lembra de retornar à ponte |
| D07→D08 | Fechada | EV12 concluído | Evidência obrigatória permanece disponível |
| D08→D01 | Fechada | EV14, miniboss vencido | Se falhar animação, estado lógico abre a porta |
| O03 encerramento | Interação bloqueada fora de fase | EV18 e conversa disponível | Sem iniciar cena final antes da chegada |

Na arena D08, travar as saídas durante o encontro, reabrir após vitória e restaurar posição correta se houver morte. Evitar que o jogador seja surpreendido ao nascer dentro da zona de gatilho, sem controle.

## 7.4 Checkpoints e recuperação

- **CP_P03:** depois da reunião, antes de sair do porto.
- **CP_V03:** confirmado na parada SCOUT; se morrer durante a emboscada, retomar no acesso seguro da ponte, em estado ATAQUE, sem voltar ao estado pacífico. Após EV07, atualizar snapshot para AMBUSH_CLEARED.
- **CP_D01:** antes da dungeon; opcionalmente ponto de descanso interno **antes** de D08 somente se os testes mostrarem retorno exagerado (sem adicionar sala).
- **CP_O03:** ao chegar ao núcleo final, após a progressão válida.

Salvar snapshots consistentes nas transições narrativas e checkpoints. Durante AMBUSH_ACTIVE, grupos já vencidos podem ficar vencidos no snapshot se o jogo salvar com êxito ao término de cada grupo; caso contrário a tentativa reinicia desde o começo do encontro, mas sempre sobre a mesma variante danificada. Não fazer um híbrido onde o portão espera um inimigo de uma versão que já não existe.

### Casos de recarga obrigatórios

1. Sair do jogo após o pedido de reconhecimento: retomar com objetivo SCOUT e ponte pacífica.
2. Morrer em V04 após ouvir gritos: V03 deve estar em AMBUSH_ACTIVE, nunca pacífica.
3. Morrer durante a defesa: reiniciar encontro conforme política de checkpoint e garantir reabertura das saídas.
4. Sair do jogo após derrotar o guardião: prova, miniboss e atalho persistidos juntos.
5. Carregar antes do reencontro: M02→H01 continua fechado e o objetivo direciona à ponte.
6. Retornar após EV16: não disparar a emboscada nem diálogos iniciais de novo.

## 7.5 Mapa de menu

O mapa segue convenções gerais de metroidvania, com linguagem visual própria de cartografia bizantina: fundo escuro sóbrio, linhas e símbolos inspirados em mapas antigos, contornos legíveis e cores funcionais por região.

- Cada sala recebe um ID e geometria de representação correspondente.
- Mapa revelado à medida que salas são visitadas; transições mostradas quando descobertas.
- Marcadores: posição atual, passagem não explorada conhecida, checkpoint, porta bloqueada conhecida, conexão aberta.
- Um ramal secreto não aparece automaticamente antes de ser descoberto.
- A sala D08 e D01 mostram a ligação de retorno quando o atalho for aberto. O mapa não inventa ligação entre áreas apenas porque os retângulos estão próximos.
- Registros do comboio podem indicar um objetivo temporário na sala V03, sem divulgar a localização de todos os inimigos.
- No MVP, mapa pode ser construído de polígonos e dados de sala; a arte de interface vem depois do grafo validado.

Dados mínimos de cada sala: `room_id`, `region_id`, `map_position`, `map_footprint`, lista de portas/arestas com ID de destino, categoria, descobrimento e condições de abertura. A topologia do mapa deve ser validada contra as portas reais.

## 7.6 Divisão dos sistemas

| Sistema | Responsabilidade |
|---|---|
| RoomManager | Carregar cenas de nível e transferir Niketas entre entradas |
| StoryState | Fase, flags e transições narrativas únicas |
| EncounterController | Spawn, grupos, mortes obrigatórias, conclusão e reinício |
| DialogueManager | Texto, ator, evento, progresso e skip/releitura |
| SaveManager | Checkpoint e snapshot persistente |
| MapSystem | Salas descobertas, conexões e portas |
| TravelAssist | Viagem opcional pós-reencontro, somente se destinos liberados |
| AudioDirector | Ambiência e trilha reativas aos estados |

Não implementar sistemas inteiros fora de ordem: RoomManager e StoryState são requisitos do loop; mapa bonito, viagem assistida e áudio sofisticado podem entrar após o percurso funcionar.

### Portão de aprovação da Etapa 5

- [ ] Dados/portas reais correspondem ao mapa.
- [ ] Transições sobrevivem a recarregar, morrer e voltar uma sala.
- [ ] Entrada E, ramal inferior e entrada W de V03 não permitem pular a emboscada.
- [ ] A prova do guardião é adquirida uma única vez.
- [ ] D08→D01 abre de forma persistente.
- [ ] M02→H01 só abre após reencontro.
- [ ] Mapa representa somente conexões e descobertas válidas.
- [ ] Não há softlock causado por matar inimigo fora da arena, cair em vão ou sair durante cutscene.

---

# 8. Etapa 6 — Áudio, interface e polimento

## 8.1 Som e atmosfera

| Região/estado | Sons ambientais | Ritmo musical |
|---|---|---|
| Porto | Mar, madeira, cordas, conversa baixa, passos | Tranquilo e solene, pequenos motivos |
| Estrada | Vento, folhas, aves, rodas distantes | Espaçado, permitindo silêncio |
| Ponte antes | Água corrente, carga e animais | Contenção e repouso |
| Notícia em V04 | Som distante, gritos inteligíveis e motivo de alerta | Mudança curta de tensão |
| Ponte durante | Impactos de combate, ruídos de carroças e chamados | Intensificação |
| Ponte após | Água, vozes de sobreviventes, silêncio relativo | Recolhimento |
| Montanha | Vento, ecos e pedras | Suspense |
| Catacumbas | Gotejamento, ecos, ruídos ficcionais | Grave e contido, sem poluição sonora |
| Miniboss | Sons de alerta e impactos distinguíveis | Tema original de confronto |
| Povoado | Mercado, passos, animais e conversas | Desaceleração |
| Santa Sofia | Ambiência reverberante, passos, silêncio | Sobriedade respeitosa |

Usar composições originais ou devidamente licenciadas. Não reproduzir trilhas de outros jogos. O som do pedido de socorro tem equivalente textual/visual; nenhum evento depende exclusivamente da percepção auditiva.

## 8.2 Interface e feedback

- HUD simples: vida, recurso de combate se houver e objetivo atual quando útil.
- Texto de objetivo discreto; reaparece quando o jogador abre o registro.
- Janela de diálogo que não cubra inimigos ativos.
- Cartelas de mudança de região, quando necessárias, para indicar a viagem condensada.
- Indicadores de interação consistentes para portas, NPCs e evidências.
- Abrir o mapa sem reiniciar a sala; pausar combate conforme regra definida do jogo.
- Feedback de portão trancado informa a necessidade narrativa sem entregar segredos.
- Primeira vez em uma sala com item secreto não deve gerar marcador automático contraditório.
- Não exagerar em tremor de câmera, clarões ou partículas; oferecer ajuste quando possível.

## 8.3 Revisão de animação e apresentação

- Pivôs consistentes; armas sincronizadas com o ataque.
- Hitbox e enquadramento visual coerentes.
- Impacto e recuperação com leitura clara, evitando golpes instantâneos sem aviso.
- Cutscenes não deixam jogador cair ou sofrer dano enquanto o controle está bloqueado.
- Partículas não ocultam a saída e efeitos pós-combate diminuem naturalmente.
- Rastro da emboscada permanece visível no retorno posterior.
- Mudanças de música não criam cortes abruptos em transições frequentes.

### Portão de aprovação da Etapa 6

- [ ] Game feel consistente em P, V, M e D.
- [ ] Áudio de combate não encobre gritos/feedback necessário.
- [ ] Jogador entende o objetivo de retorno sem depender de som.
- [ ] HUD, mapa e diálogo legíveis na resolução interna e em upscale.
- [ ] Arte e áudio mantêm os estados narrativos coerentes.
- [ ] Nenhum efeito compromete a leitura de colisões e ameaças.

---

# 9. Etapa 7 — Testes, balanceamento e entrega

## 9.1 Testes por cenário

| Teste | Ação | Resultado esperado |
|---|---|---|
| T01 | Novo jogo, ir de P01 a P04 | Caminho claro, encontro desbloqueia saída |
| T02 | Explorar armazém superior | Segredo acessível, sem travar caminho principal |
| T03 | Ir pela estrada evitando todos os opcionais | Chegar à ponte normalmente |
| T04 | Passar por baixo da ponte antes da parada | Voltar ao piso principal; instrução necessária ainda acontece |
| T05 | Investigar V04 e tentar seguir leste | Evento de retorno disparado; W disponível |
| T06 | Voltar pelo caminho normal a V03 | Combate ativo, comboio danificado, sobreviventes presentes |
| T07 | Entrar em V03 pelo ramal baixo | Defesa continua obrigatória; rota segura de subida |
| T08 | Morrer ou recuar durante grupo A/B | Encontro reinicia corretamente ou restaura snapshot válido |
| T09 | Concluir a defesa e retornar outra vez | V03 mantém estado estabilizado, não repete emboscada |
| T10 | Atravessar M01 sem alcançar fugitivo | Rastros e objetivo ainda permitem prosseguir |
| T11 | Tentar sair M02→H01 cedo | Feedback correto e acesso à dungeon disponível |
| T12 | Completar dungeon sem D05 | Progressão continua |
| T13 | Explorar D05 e regressar a D03 | Nenhum salto irreversível |
| T14 | Subir poço D03 pelo caminho inverso | Rotas de retorno funcionam com kit inicial |
| T15 | Morrer em D08 e repetir combate | Recomeço justo; sem duplicar provas |
| T16 | Derrotar guardião, fechar jogo e reabrir | Vitória e atalho preservados |
| T17 | Voltar D08→D01→V03 | Atalho significativamente mais curto que o percurso original |
| T18 | Tentar avançar sem relatório em V03 | Objetivo explícito de reencontro, E bloqueada |
| T19 | Relatório e viagem assistida opcional | Jogador sai na estrada coerentemente, sem teleportar para área inédita |
| T20 | Relatório e caminho manual | Rota completa funciona, sem duplicar partida |
| T21 | Revisitar H02 | Evento do pregador não se repete indevidamente |
| T22 | Chegar a O03 | Reunião e conclusão apenas após progresso válido |
| T23 | Abrir mapa em cada região | Posição, salas descobertas e portas consistentes |
| T24 | Testar camera bounds em todas as portas | Sem personagem fora de tela, vazio ou transição em loop |
| T25 | Comparar graybox com arte final | Nenhum salto obrigatório fica mais difícil por decoração, efeito ou colisão alterada |

## 9.2 Métricas de playtest

Registrar por jogador:

- Tempo de jogo por sala e região.
- Número de tentativas e dano sofrido no primeiro inimigo e no miniboss.
- Saltos obrigatórios falhos repetidamente.
- Onde o jogador não sabe se deve avançar ou voltar.
- Tempo entre o pedido de socorro e a chegada à ponte.
- Entendimento do motivo da investigação subterrânea.
- Tempo de retorno da dungeon pelo atalho.
- Quantos jogadores percebem e usam pelo menos um ramal opcional.
- Casos em que objetos de fundo parecem plataforma.
- Bugs de estado após morte, recarga, retorno e viagem assistida.

Indicativos de revisão: o jogador se perde sem feedback por tempo prolongado; o retorno à ponte é frustrante; o atalho não economiza percurso; o miniboss exige habilidade não ensinada; NPC obrigatório pode passar despercebido; o diálogo atrapalha o combate. Não fixar uma dificuldade ideal sem observar jogadores.

## 9.3 Definition of Done do prólogo

O prólogo pode ser considerado uma vertical slice aprovada quando:

- [ ] Encerrar a sequência completa P01→O03 com 24 salas previstas, incluindo a dungeon e o retorno.
- [ ] Mapa bruto, mapa anotado e mapa do jogo concordam.
- [ ] Jogador aprende o controle, experimenta combate, exploração vertical, segredo e atalho.
- [ ] Comboio visível e narrativamente coerente antes, durante e depois da emboscada.
- [ ] Não há softlocks nas portas, mortes, recargas e transições.
- [ ] Arte autoral e consistente; variações da ponte persistentes.
- [ ] Cinemáticas, diálogos obrigatórios e opcionais não interrompem o fluxo indevidamente.
- [ ] Ócrida encerra o capítulo de forma compreensível sem depender de conteúdo futuro.
- [ ] Build executável testado no ambiente de destino; configurações, controles e instruções de execução documentados.

---

# 10. Backlog e ordem de produção

## 10.1 Prioridade sugerida

| Marco | O que construir | Forma de validação |
|---|---|---|
| M0 | Sala de teste do jogador e medidas J/A/H | Teste de saltos, colisão, ataque, câmera |
| M1 | P01–P04 + V01–V04 brutos | Início percorrível, retorno rápido à ponte |
| M2 | M01/M02 + D01–D08 brutos | Loop de dungeon / atalho testados |
| M3 | H01–H03 + O01–O03 brutos | Percurso completo em graybox |
| M4 | Inimigos de teste + emboscada + miniboss + estados | Vertical slice funcional sem arte final |
| M5 | Tilesets A01–A06 + atores essenciais | Primeiro conjunto de salas com arte consistente |
| M6 | Variantes de V03, arte urbana e religiosa, narrativa, NPCs | Jornada completa com continuidade |
| M7 | Menu de mapa, áudio, UI, polimento e testes | Build do prólogo |

## 10.2 Primeira sprint: menor versão realmente jogável

1. Prototipar P04 ou uma cena de estrada inicial simples em graybox.
2. Construir V03 e V04 com transições de ida e volta.
3. Simular o comboio com dois retângulos grandes.
4. Implementar três estados visuais/persistentes de V03.
5. Implementar um diálogo de batedor, gatilho de pedido de socorro e retorno.
6. Colocar dois inimigos simples e um segundo grupo; ativá-los apenas no estado ATAQUE.
7. Concluir o combate e habilitar relatório.
8. Construir M02 e um corredor provisório da dungeon; provar retorno e desbloqueio.
9. Após validar o núcleo, expandir para a estrutura completa das 24 salas.

Este recorte reduz risco: testa justamente o diferencial narrativo antes de investir em dezenas de sprites, cidades e objetos.

## 10.3 Instruções para implementação por Codex/Claude

Ao usar um agente de código, fornecer este documento junto ao projeto existente e pedir uma única etapa por vez. Não gerar todas as fases finais em uma execução.

- Antes de modificar, ler estrutura, convenções e estado do projeto. Não apagar assets nem reescrever controladores existentes sem necessidade.
- Implementar primeiro a sala de teste e o grafo bruto; não gerar arte junto da lógica.
- Criar IDs de sala e portas estáveis, salvar cenas individualmente e incluir modo de teste das transições.
- Ao implementar inimigos, usar marcadores e grupos de encontro, não posições hardcoded no controlador do jogador.
- Ao implementar V03, usar uma cena-base com variantes locais e um estado narrativo único.
- Ao aplicar assets finais, manter colisão independente e comparar com graybox.
- Ao inserir diálogo, consumir eventos de história e registrar flags idempotentes.
- Testar e documentar cada marco antes de avançar; commits pequenos e revisáveis.
- Se o projeto real já utiliza outra organização, adaptar esta estrutura em vez de duplicar sistemas.

### Pendências de aprovação do design

- [ ] Confirmar se as 24 salas são o escopo desejado ou se haverá redução/expansão.
- [ ] Confirmar kit de combate disponível no prólogo e física de Niketas.
- [ ] Definir nomes, aparência e papéis dos companheiros e autoridades.
- [ ] Revisar roteiro histórico e referências arquitetônicas antes da arte final.
- [ ] Aprovar o conceito e movimentos do miniboss.
- [ ] Decidir entre retorno manual integral e opção de viagem assistida pós-reencontro.
- [ ] Auditar os assets já criados para separar peças prontas de conceitos.
- [ ] Definir se a reunião tem interação jogável, cinemática ou ambas.

---

## Resumo operacional

**Geometria sem conteúdo → posicionamento de gameplay → assets e variantes → narrativa e diálogos → integração de estados/mapa/saves → áudio e polimento → testes.**

A Via Egnatia permanece o eixo coerente do mundo. O comboio não é um objeto que aparece destruído sem explicação: Niketas está ligado à sua viagem, presencia a crise por meio de um retorno jogável e só prossegue para Ócrida depois de reencontrar os sobreviventes. Essa é a referência de continuidade para todas as futuras fases do projeto.
