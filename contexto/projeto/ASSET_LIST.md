# IMAGO DEI — Lista de Assets

Status: `—` não iniciado · `RASCUNHO` em andamento · `OK` aprovado na revisão
visual · `SUBSTITUIR` abaixo do padrão, precisa de pixel artist humano.

Coluna **Modelo**: quem deve produzir (ver `CLAUDE.md`).
**O** = Opus (define o estilo) · **S** = Sonnet (segue um padrão já aprovado).

## Personagens

Elenco V3 (ChatGPT, promovido em 2026-12-21): poses estáticas de perfil, 4 variantes
cada (`equipado`/`livre` × `d`/`e`). Idle equipado/livre e caminhadas equipadas dos personagens principais disponíveis.

| Asset | Pasta | Etapa | Modelo | Status |
|---|---|---|---|---|
| Niketas | assets/characters/niketas | 2 | 26 (anim/) | OK (animado; espelho do lado esquerdo a retocar) |
| Guillaume | assets/characters/guillaume | 2 | idle, idle_free, walk (anim/) | REVISÃO (idle em 6 quadros; caminhada equipada em 8) |
| Theodoros | assets/characters/theodoros | 5 | idle, idle_free, walk (anim/) | REVISÃO (idle em 6 quadros; caminhada equipada em 8) |
| Anselmo | assets/characters/anselmo | 5 | idle, idle_free, walk (anim/) | REVISÃO (idle em 6 quadros; caminhada equipada em 8) |
| Eirene | assets/characters/eirene | 5 | idle, idle_free, walk (anim/) | REVISÃO (idle em 6 quadros; caminhada equipada em 8) |
| Rurik | assets/characters/rurik | 5 | idle, idle_free, walk (anim/) | REVISÃO (idle em 6 quadros; caminhada equipada em 8) |
| Papa (base) | assets/characters/papa | 5 | idle, walk, bless (anim/) | OK (visual e caminhada aprovados; cena reutilizável e integração no trailer conceitual) |
| Patriarca (base) | assets/characters/patriarca | 5 | idle, walk, bless (anim/) | OK (visual e caminhada aprovados; cena reutilizável e integração no trailer conceitual) |
| Soldados imperiais secundários | assets/characters/niketas (variante) | 5 | — | — |

## Inimigos

| Asset | Pasta | Etapa | Modelo | Status |
|---|---|---|---|---|
| Devotano penitente | assets/enemies/devotanos/devotano01 | 2 | 3 (anim/) | OK (idle, walk, ataque equipado) |
| Soldado reanimado | assets/enemies/almanasianos/reanimado01 | 2 | 4 (anim/) | OK (idle, walk, chase, ataque; hurt/stagger/death provisórios) |
| Kenosiano contemplativo | assets/enemies/kenosianos/kenosiano01 | 5 | 3 (anim/) | OK (idle, walk, ataque equipado) |
| Almanasiano | assets/enemies/almanasianos/almanasiano01 | 5 | 3 (anim/) | OK (idle, walk, ataque equipado) |
| Vardan, o Sentinela Morto (boss almanasiano, nome provisório) | assets/enemies/boss/vardan | 11 animações (anim/), movimento cambaleante | ChatGPT/Codex | REVISÃO (11 animações integradas; posto na D08 do Prólogo como B01; revisão visual em jogo pendente) |

## Cenário provisório

| Asset | Pasta | Status |
|---|---|---|
| Cais estático 640x360 (pacote V3) | assets/backgrounds/cais_provisorio.png | **falta gerar** (antigo em `assets/assets_antigos/backgrounds/`; pedido em `assets/backgrounds/FALTA_GERAR.md`) |

## Props do cais V3 (pranchas do dono, convertidas)

Fonte: `assets/source/props_cais/{1,2}.webp` (pranchas enviadas pelo dono, fora do Godot por
`.gdignore`). Gerador: `python3 tools/environment/props_cais_v3.py [--folha]`, que recorta, reduz
por moda de bloco e leva tudo para as cores do cais e do elenco V3. Saída em
`assets/environment/props/cais_v3/`. Folha de revisão: `docs/screenshots/props_cais_v3_folha_x3.png`.

| Asset | Tamanho | No cais jogável | Status |
|---|---|---|---|
| cabeco_ferro, cabeco_madeira, poste_corda | 16–26 x 20–30 | sim | RASCUNHO |
| ancora | 30x40 | sim | RASCUNHO |
| escada_mao | 25x56 | não (a cena já tem escada funcional) | RASCUNHO |
| barraca (águia do toldo trocada por cruz, a pedido do dono) | 85x70 | sim | RASCUNHO |
| carroca_mao | 62x38 | sim | RASCUNHO |
| rampa_tabuas | 70x50 | não | RASCUNHO |
| poste_roldana, lanterna_parede, rede_pendurada | 21–39 x 30–54 | sim | RASCUNHO |
| pilha_tabuas | 50x27 | sim | RASCUNHO |
| guindaste | 107x96 | sim | RASCUNHO |
| barco | 104x41 | não | RASCUNHO |
| barco_quebrado | 100x38 | sim (no abismo) | RASCUNHO |
| escadaria_pedra (**jogável**, declive de ~43°; tom puxado para a cantaria) | 105x68 | sim, no lugar do Degrau 1 | RASCUNHO |
| caixa_pequena, caixa_alta, caixa_pano, caixa_quebrada, caixas_empilhadas | 20–31 x 16–34 | pano e quebrada | RASCUNHO |
| barril, barril_deitado, barril_quebrado | 19–28 x 20–24 | sim | RASCUNHO |
| anfora, anfora_oliveira, anfora_tampada, anfora_quebrada | 15–22 x 13–30 | anfora e quebrada | RASCUNHO |
| saco, saco_graos, sacos_empilhados | 19–27 x 18–20 | grãos e empilhados | RASCUNHO |
| corda_enrolada, corda_solta, rede_enrolada | 18–26 x 12–16 | cordas | RASCUNHO |
| cesto_peixes, cesto_vazio | 21–23 x 16–18 | não | RASCUNHO |

## Interface e efeitos de combate

| Asset | Pasta | Status |
|---|---|---|
| Barra de HP (cabeça e HUD), desenhada em código | scripts/combat/health_bar.gd | RASCUNHO |
| Piscar de dano (shader) | assets/shaders/hit_flash.gdshader | RASCUNHO |
| Números de dano (fonte padrão 8) | scripts/combat/hit_reaction.gd | RASCUNHO (falta fonte bitmap) |

## Fundos (parallax)

> **2026-12-22:** os fundos de parallax do Prólogo (`ceu_mar`, `muralhas`, `fachadas`, `portao_p04/fundo`, `fundo_vale`, `colinas`,
> `bosque`, `fundo_montanha`, `serras`, `pinhal`, `fundo_ocrida`, `casario_o01`, `casario_rural`) foram trocados pelos feitos das pranchas do
> ChatGPT (`tools/sprites/atlas_chatgpt/fundos_chatgpt.py`), mesmo quadro e caminho. Status: RASCUNHO (ChatGPT). Antigos em `assets/assets_antigos/`.
> **2026-12-23:** frestas de 1 px, vãos e pedaços soltos corrigidos no gerador (ver `contexto/arte/DIAGNOSTICO_FUNDOS_PARALLAX.md`). Status segue RASCUNHO.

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

## Áudio

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Música do cais (`cais_kyrie_ison`) | audio/music | S | RASCUNHO (gerada por `tools/audio/gen_music.py`; não ouvida) |
| Música da cisterna (`cisterna_dies_irae`) | audio/music | S | RASCUNHO |
| Música da muralha (`muralha_phos_hilaron`) | audio/music | S | RASCUNHO |
| Música de combate / chefe | audio/music | S | — |
| SFX do jogador: passos em pedra (4), golpes 1–3 e aéreo, acerto, bloqueio, aparo, pulo, aterrissagem, esquiva | audio/sfx | S | RASCUNHO (gerados por `tools/audio/gen_sfx.py`; não ouvidos) |
| SFX do inimigo, portão, chave, interações, passos em madeira/água | audio/sfx | S | — |

## Prólogo: Via Egnatia (graybox)

**Peças do ChatGPT (2026-12-22):** recortadas dos atlas por `tools/sprites/atlas_chatgpt/processa_atlas.py` em `assets/environment/chatgpt/<letra>/` (prancha de conferência em cada pasta). Usadas em D02, D06, D07, D08, M01 e M02; P, V, H e O recortadas e à espera de montagem. Status: RASCUNHO.

**Referências para reforma (2026-12-22):** pranchas e atlas de P, V, M, D, H e O disponíveis em `referencias/chatgpt/`, com índice em `referencias/chatgpt/INDICE_PROLOGO.md`. Status da referência: gerada, em revisão. Os assets integrados conservam seus status individuais até a reforma e validação no Godot.

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Salas P01–P04 e V01–V04 em cinza (`gen_prologo_graybox.py`) | scenes/environments/prologo | S | GRAYBOX (sem arte; sem `Passage`) |
| Arte das salas do Prólogo | environment | O | P01–P04, V01–V04 (V03 só no estado da ida), M01–M02 e H01–H03 com arte (RASCUNHO); demais em graybox |

### P01: Cais de Dirráquio (lista aprovada pelo dono em 2026-12-21)

Reaproveita o cais V3 (chão, céu e mar, pilar, props). Gerador das peças novas:
`node tools/sprites/elenco_v3/cais_p01.js` → `assets/environment/cais_p01/`. Cores do cais V3.
Capturas de revisão: `docs/screenshots/p01_navio_x3.png` e `p01_chegada_x3.png` (navio, prancha, ponta do cais e água juntos) e `p01_saida_x3.png` (tablado, degrau e arco). Montagem da sala inteira (1280 px, não é cena): `python3 tools/sprites/elenco_v3/previa_p01.py` → `p01_montagem_{oeste,leste}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| navio_mercante (vela latina recolhida, popa curva, leme lateral; sem colisão) | 264x124 | O | RASCUNHO |
| prancha (prancha de desembarque com corrimão de corda) | 88x28 | O | RASCUNHO |
| cais_borda (ponta oeste do cais) + agua_frente (4 quadros de 64, 6 FPS, repete em x) | 16x72 + 256x48 | O | RASCUNHO |
| degrau_meio (repete em x), degrau_esq, degrau_dir | 64x24, 16x24 | O | RASCUNHO |
| tabuas (repete em x), estaca, escora | 32x10, 12x72, 32x24 | O | RASCUNHO |
| arco_leste (arco pleno num muro alinhado à cantaria; vão 56x108) | 96x128 | O | RASCUNHO |
| muralhas (trecho de muralha com torres à direita; mar, sol e colinas livres) | 640x64, repete em x | O | RASCUNHO |
| amarra, amarra_longa; muro_quina (borda oeste do muro do arco, repete em y) | 64x16, 112x24, 12x56 | O | RASCUNHO |

### P02: Armazéns (lista aprovada pelo dono em 2026-12-21)

Primeiro interior. Reaproveita a cantaria do cais V3 (paredes das pontas), a escora e a
quina de muro da P01 e os props do cais V3. Gerador das peças novas:
`node tools/sprites/elenco_v3/cais_p02.js` → `assets/environment/cais_p02/`. Cores do cais V3
mais as faixas do céu do ceu_mar. Na cena: `arte_p02()` em `gen_prologo_graybox.py`.
Capturas: `docs/screenshots/p02_cena_{entrada,caixas,mezanino,recesso,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| parede (cascalho com restos de reboco, repete em x e y); parede_base (fiada junto ao piso) | 256x168; 64x24 | O | RASCUNHO |
| forro (repete) e tesoura do telhado (linha, pernas, pendural, escoras, estribo; repete a cada 192) | 64x64; 192x112 | O | RASCUNHO |
| janela (fresta alta de arco pleno, sem vidro, derrame ao sol) | 40x64 | O | RASCUNHO |
| feixe (luz filtrada em pontilhado; cena usa modulate 0.3 e corta a altura na superfície) | 168x340 | O | RASCUNHO |
| piso (tábua, viga, vão escuro e fundação; repete em x) | 64x64 | O | RASCUNHO |
| plataforma (borda de patamar/mezanino, repete em x); esteio (repete em y); sapata; escora_e | 32x12; 10x16; 14x6; 32x24 | O | RASCUNHO |
| guarda_corpo (ripas, repete em x) | 32x20 | O | RASCUNHO |
| prateleira_a (ânforas e sacos), prateleira_b (rolos de pano e caixotes) | 64x60 | O | RASCUNHO |
| talha (roldana, corda e fardo suspenso) | 32x140 | O | RASCUNHO |
| portal (arco pleno com a luz de fora; metade fica fora da sala, usado nas duas pontas) | 112x136 | O | RASCUNHO |

### P03: Praça de Dirráquio

Pavimento, arcada, bancos, estandartes discretos e bagagens; fachadas urbanas e o porto ao fundo (documento, seção 5.4).
Gerador: `node tools/sprites/elenco_v3/praca_p03.js` → `assets/environment/praca_p03/`. Cores do cais V3.
Reaproveita do cais: `ceu_mar`, `cantaria` (corpo do chão), `oratorio`, `lanterna_parede`, `sacos_empilhados`, `caixa_pano`, `carroca_mao`.
Capturas na cena (sem marco miliário: o da P04, fora do portão, é o da estrada): `docs/screenshots/p03_cena_{portal,oratorio,patamar,arcada,leste}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| lajes_topo (lajeado, topo do chão; repete em x) | 64x14 | O | RASCUNHO |
| portal_oeste (muro do armazém, arco com portas abertas; saída para a P02) + muro_oeste (repete em y) | 120x144, 120x56 | O | RASCUNHO |
| arcada_vao (pilar + arco pleno, telhado e cornija; repete em x) + arcada_fim | 96x152, 14x152 | O | RASCUNHO |
| nicho (ícone com fundo de ouro e duas velas) | 28x44 | O | RASCUNHO |
| estandarte (8 quadros de 14, 8 FPS) | 112x42 | O | RASCUNHO |
| banco, patamar (tribuna; o sólido do graybox) | 40x10, 128x32 | O | RASCUNHO |
| bau, fardos (bagagens das delegações) | 30x20, 36x16 | O | RASCUNHO (fardos leem mal em 1x) |
| fachadas (casario L4, abertura para o porto; repete em x) | 640x144 | O | RASCUNHO (chapado) |

### P04: Portão de Dirráquio (2026-12-21)

Muralha em corte: os degraus do graybox viram a escada de cantaria, a plataforma alta é o
adarve sobre o túnel do portão, com a torre atrás. Mesmo padrão e cores da P01 (cais V3 +
céu do ceu_mar + ferro do elenco). Gerador: `node tools/sprites/elenco_v3/portao_p04.js` →
`assets/environment/portao_p04/`. Montagem (não é cena): `python3 tools/sprites/elenco_v3/previa_p04.py <saida.png>`.
Na cena: `arte_p04()` em `gen_prologo_graybox.py`. Capturas: `docs/screenshots/p04_cena_{chegada,escada,adarve,tunel,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| fundo (céu do fim da tarde, sol baixo, cidade com cúpula e torre sineira, serras, colina com ciprestes) | 640x768 | O | RASCUNHO |
| torre (torre do portão atrás do adarve, ameias, seteiras, janela acesa, estandarte) | 176x232 | O | RASCUNHO |
| muralha_portao (parapeito, adarve, túnel, grade levadiça erguida) | 192x160 | O | RASCUNHO |
| escada (três lances de cantaria, um tom abaixo da muralha) | 288x96 | O | RASCUNHO |
| calcada_topo (repete em x); terra_topo e terra (estrada fora da muralha) | 64x14; 64x18, 64x56 | O | RASCUNHO |
| portao_aberto (folha de frente, ferragens e dobradiças); portao_fechado (de lado, reserva para o EV02) | 56x92; 18x96 | O | RASCUNHO (fechado ainda fora da cena) |
| carroca (duas rodas, carga e lona; comboio do EV03) | 104x58 | O | RASCUNHO |
| marco (marco miliário da Via Egnatia) | 14x30 | O | RASCUNHO |

### V01: Estrada florestal: kit do Vale (2026-12-21)

Primeira sala do Vale do Genuso; as peças formam o kit de natureza (A03) para V02–V04. Continua
a saída da P04: fim de tarde, estrada de terra, ciprestes. Cores do cais V3 mais a rampa nova
`folha` (verde-oliva quente do entardecer, aprovada pelo dono). Gerador:
`node tools/sprites/elenco_v3/vale_v.js` → `assets/environment/vale_v/`. Montagem e prancha:
`python3 tools/sprites/elenco_v3/previa_v01.py docs/screenshots/v01_montagem.png`. Na cena:
`arte_v01()` em `gen_prologo_graybox.py`. Capturas: `docs/screenshots/v01_cena_{entrada,outeiro,cruz,tronco,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| fundo_vale (céu do entardecer sem a cidade, serras da Candávia, vale; parallax 0.3) | 640x384 | O | RASCUNHO |
| colinas (duas dobras com bosquetes e ciprestes; parallax 0.5) | 640x204 | O | RASCUNHO |
| bosque (linha de copas e ciprestes escuros, BG_MID; parallax 0.75) | 640x150 | O | RASCUNHO |
| estrada_topo (terra da P04 com sulcos de roda e capim; corpo usa terra.png da P04) | 64x18 | O | RASCUNHO |
| outeiro (rampas e topo do graybox 400..880, pedras e raízes) | 480x42 | O | RASCUNHO |
| tronco (tronco caído sobre o sólido 1280..1472, musgo, ponta serrada) | 200x34 | O | RASCUNHO |
| carvalho; arvore_b; cipreste | 150x190; 112x150; 30x112 | O | RASCUNHO |
| arbusto_a/b, samambaia, tufo_a/b, flores, pedra_a/b/c | 8–40 px | O | RASCUNHO |
| moita_frente (capim escuro na frente, preso à borda de baixo) | 88x60 | O | RASCUNHO |
| cruz (cruz de madeira de beira de estrada com telhadinho) | 24x46 | O | RASCUNHO (pequena, some no escuro) |

### V02: Ruínas da estrada (2026-12-21)

Kit do Vale (fundos, chão, árvores e miúdos da V01) mais as peças de ruína, no mesmo gerador
`vale_v.js`: calcário antigo (rampa `pano`, mais claro que a cantaria bizantina) com musgo. Montagem:
`python3 tools/sprites/elenco_v3/previa_v02.py docs/screenshots/v02_montagem.png`. Na cena: `arte_v02()`.
Capturas: `docs/screenshots/v02_cena_{entrada,portico,terraco,recesso,escadaria}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| mureta (sobre o bloco do graybox 320..416) | 96x38 | O | RASCUNHO |
| portico (entablamento = plataforma U 416..928, colunas até o chão, um pilar remendado) | 512x132 | O | RASCUNHO |
| escadaria (degraus 928..1216, maciços até o chão) | 288x100 | O | RASCUNHO |
| muro_arco (degraus 448/496/544 e recesso 592..784 no topo, arco aberto, ponta leste quebrada) | 336x100 | O | RASCUNHO |
| coluna_quebrada; tambor; capitel | 26x74; 32x18; 30x18 | O | RASCUNHO |

### V04: Ruínas da encosta (2026-12-21)

Posto de vigia romano em ruína, no kit do Vale (`vale_v.js`, mesmas funções de alvenaria da V02).
Montagem: `python3 tools/sprites/elenco_v3/previa_v04.py docs/screenshots/v04_montagem.png`. Na cena:
`arte_v04()`. Capturas: `docs/screenshots/v04_cena_{entrada,escada,muro,mirante,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| escada_sobe (degraus 64..352, maciços até o chão) | 288x100 | S | RASCUNHO |
| muro_passagem (topo = plataforma 352..672, dois arcos no pé) | 320x132 | S | RASCUNHO |
| arco_ligacao (degrau 672..768 entre o muro e a torre) | 96x40 | S | RASCUNHO |
| torre_vigia (topo = mirante 768..992, seteiras, hera, porta em arco) | 224x238 | S | RASCUNHO |

### V03: Ponte do Genuso, estado da ida (2026-12-21)

Só o estado V03_ANTES; emboscada e depois ficam para quando houver o estado narrativo (EV04–EV07).
O piso é o leito seco do rio; a estrada sobe por aterros ao tabuleiro da ponte romana. Peças em
`vale_v.js` (rampas `mar` e `reflexo` do cais V3 para o rio). Montagem:
`python3 tools/sprites/elenco_v3/previa_v03.py docs/screenshots/v03_montagem.png`. Na cena: `arte_v03()`.
Capturas: `docs/screenshots/v03_cena_{entrada,aterro,comboio,leito,comandante,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| ponte (parapeito ao fundo, tabuleiro 512..1408, dois arcos rebaixados, pilar com talha-mar e marca de cheia) | 896x144 | O | RASCUNHO |
| aterro_oeste / aterro_leste (degraus de pedra sobre terra, cabeceira de cantaria) | 384x132 | O | RASCUNHO |
| pedras_secas (fora da cena desde a revisão v1.0: o leito virou rio) | 96x36 | S | SEM USO |
| cascalho_topo (leito de seixos sob a ponte, repete em x) | 64x18 | S | RASCUNHO |
| rio (faixa ao fundo, 4 quadros de 64x40, 4 FPS) | 256x40 | O | RASCUNHO |
| juncos | 40x30 | S | RASCUNHO |
| Variantes da emboscada e do depois (carroças danificadas, entulho, fumaça) | — | O | FALTA |
| rio funda (revisão v1.0): rio.png sem a margem (linhas 7..39) em duas fileiras, 640..1280 | — | — | PROVISÓRIO (reuso) |
| Boca da caverna das catacumbas na margem oeste (544..608), com escada descendo | 64x64+ | O | FALTA (hoje: buraco.png do kit A06) |
| corda.png (kit A06): corda de cânhamo do atalho D08 → D01, repete em y | 8x16 | O | RASCUNHO |
| chave_ponte.png (kit A06): chave de ferro que o Vardan carrega | 16x9 | O | RASCUNHO |
| Portão da ponte (fechado e aberto), na ponta leste do tabuleiro, ~92x96, estilo do vale | ~92x96 | O | FALTA (hoje: postes e folha da P04 + folha_portao do atlas P) |

### M01–M02: Montanhas da Candávia (2026-12-21)

Hora azul e rocha fria (rampa `ferro` do elenco; `longe`, `mar`, `folha` para fundo e vegetação, sem cor nova).
Gerador `node tools/sprites/elenco_v3/montanha_m.js` → `assets/environment/montanha_m/`. Montagem:
`python3 tools/sprites/elenco_v3/previa_m.py docs/screenshots/m_montagem.png`. Na cena: `arte_m01()` e `arte_m02()`.
Capturas: `docs/screenshots/m01_cena_{entrada,terracos,laje,sob_laje,rastros}_x3.png` e
`m02_cena_{entrada,garganta,lanterna,portal,saida}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| fundo_montanha (céu da hora azul, estrelas, três serras com névoa) | 640x384 | O | RASCUNHO |
| serras (encosta próxima com pinheiros em silhueta) | 640x300 | O | RASCUNHO |
| nevoa (fiapos, translúcida na cena) / pinhal (linha de pinheiros atrás da trilha) | 640x40 / 640x170 | S | RASCUNHO |
| trilha_topo / rocha_corpo (chão, repetem) | 64x18 / 64x56 | S | RASCUNHO |
| pinheiro, pinheiro_b, arvore_seca, zimbro, capim_ralo, pedra_fria_a/b | variados | S | RASCUNHO |
| pegadas, farrapo (rastros do EV08), lanterna_caida, pedregulhos | variados | S | RASCUNHO |
| terracos (M01, degraus 128..416) | 288x100 | O | RASCUNHO |
| rochedo (M01, blocos 512..672 e laje saliente 672..928) | 416x164 | O | RASCUNHO |
| paredao (M02, parede da garganta ao longe, lajes em pé, parallax 0.7) | 640x360 | O | RASCUNHO |
| escadaria_rocha (M02, degraus 768..960 e plataforma até 1056) | 288x132 | O | RASCUNHO |
| portal (M02, entrada do poço da D01 em 1056..1120) | 120x262 | O | RASCUNHO |
| Desmoronamento que bloqueia a saída leste da M02 | — | O | FALTA |

### H01–H03: Povoado (2026-12-21)

Montagem em `arte_h01()`, `arte_h02()` e `arte_h03()` do `gen_prologo_graybox.py`, com uma peça
própria (gerador `node tools/sprites/elenco_v3/povoado_h.js` → `assets/environment/povoado_h/`,
cores do cais V3 mais a rampa `folha` do Vale) e o resto reaproveitado. Céu e lago do `ceu_mar` (lido como o lago de Ócrida, com a cidade
do outro lado); madeira da P02 (tablados, esteios, escoras, guarda-corpo como cerca e
balaustrada, prateleiras, parede de cascalho, forro e tesouras); fachadas da P03 (casario em
parallax, trocadas pelo casario rural) e a faixa de telhas do alto da `arcada_vao` como
telhado; terra, escada, porta e carroça da P04; props do cais V3 (barracas, cestos, cacos).
Pregador: sprite do Devotano. Capturas: `docs/screenshots/h0{1,2,3}_cena_*_x3.png`
(`scripts/debug/capture_prologo.gd -- h01 h02 h03`).

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| casario_rural (L4, repete em x: casas de térreo de pedra e sobrado caiado com enxaimel, telha canal, galerias de madeira; igrejinha com abside, fiadas de tijolo e campanário de empena; pomar, ciprestes, meda, cerca de vime, muro seco) | 640x144 | O | RASCUNHO |
| pedra_seca (térreo da casa da H02; pedras irregulares, argamassa grossa; repete em x e y) | 64x64 | O | RASCUNHO |
| sobrado (taipa caiada com enxaimel, esteios a cada 64, mãos-francesas espelhadas, remendo de vime; repete em x) | 128x144 | O | RASCUNHO (o remendo se repete a cada 128) |
| beiral (telha canal de frente, bocas, caibros e frechal; repete em x) | 64x28 | O | RASCUNHO |
| janela_rural (portadas de tábua abertas, peitoril de pedra); porta_rural (tábuas, cintas de ferro, ombreiras de pedra) | 36x34; 44x68 | O | RASCUNHO |

| Falta (para sair do RASCUNHO) | Modelo | Status |
|---|---|---|
| Sprites de civis (morador, civil que reage, comerciante, camponeses) | ChatGPT (V3) | — |
| Imagem danificada (vestígio para a H02; hoje o nicho da P03 está inteiro, com cacos ao lado) | O | — |

### D01–D07: Catacumbas, kit A06 (2026-12-21)

Gerador `python3 tools/environment/catacumbas_a06.py [--folha]` → `assets/environment/catacumbas_a06/`.
**Ambientação "breu e vela"** (escolha do dono): rampas próprias `cripta` e `cripta_fria` em `tools/lib/palette.py`
(pedra verde-musgo fria), `CanvasModulate` quase preto e `PointLight2D` âmbar tremendo em cada vela (`luz_vela.png`,
`scripts/level/flicker_light.gd`), luz fraca e fria seguindo o Niketas (`scripts/level/follow_node.gd`).
Montagem em `tools/levels/arte_catacumbas.py` (ligado ao `gen_prologo_graybox.py` por `instala`): uma
função veste a sala a partir da colisão; cada sala só lista faixas e props. Prancha: `docs/screenshots/a06_kit_x3.png`.
Capturas: `scripts/debug/capture_prologo.gd [-- d02]` → `docs/screenshots/d0{1..7}_*_x3.png`.
A **D08 (arena)** tem só a casca de arte (2026-12-22); o guardião B01 continua provisório.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| parede (pedra úmida, fiadas irregulares, escorridos, musgo; repete) | 128x112 | O | RASCUNHO |
| nichos (lóculos com ossos, lajes seladas/quebradas; repete) | 256x112 | O | RASCUNHO |
| ossos (parede de ossuário: crânios e pontas de ossos; repete) | 64x56 | O | RASCUNHO |
| teto, abertura, abertura_luz, feixe, buraco | 128x40 … 64x64 | O | RASCUNHO |
| piso_topo, piso, plataforma (+ pontas), degrau, pilar_baixo, pilastra | vários | O | RASCUNHO |
| arco (saída), arcada_fundo (galeria recuada), nicho, portao_atalho (grade fechada) | vários | O | RASCUNHO |
| cela, cela_porta, corrente, argola, trapo, palha | vários | O | RASCUNHO |
| vela (4 q.), candela (4 q.), luz_vela (máscara das PointLight2D, anéis de alfa em degraus) | vários | O | RASCUNHO |
| ossario, cranios, fissura, deposito | vários | O | RASCUNHO |
| mesa_ritual, manuscritos, estandarte (símbolo fictício dos almanasianos), pilar, capitel, base_coluna | vários | O | RASCUNHO |

| Falta (para sair do RASCUNHO) | Modelo | Status |
|---|---|---|
| D08: casca de arte (colunas, arcos cegos, candelas, velas na plataforma do atalho), feita em 2026-12-22 a partir da referência do Codex; falta o guardião B01 e a arte própria de arena (portas, piso) | O | RASCUNHO |
| Inimigos E05/E06 e itens (D03 22%T, D05 78%F) | — | — |
| Som de gotejamento e eco (a luz já está; falta o áudio do ambiente) | S | — |
| Mais variação na parede (a repetição de 128 px aparece em salas largas) e no ossuário (lê como textura fina em 1x) | S | — |


### O01: Portão urbano de Ócrida (lista aprovada pelo dono em 2026-12-21)

Pesquisa e lista das três salas de Ócrida: `contexto/arte/ARTE_OCRIDA.md`. Mesmas cores do cais V3 (nenhuma cor nova);
Ócrida se distingue pela **alvenaria mista** (fiadas de pedra com faixas de tijolo da rampa `casco`) e pelos
arcos de aduelas alternadas. Gerador: `node tools/sprites/elenco_v3/ocrida_o01.js` → `assets/environment/ocrida_o01/`.
Na cena: `arte_o01()` em `tools/levels/arte_ocrida.py` (ligado por `instala`, como as catacumbas).
Capturas: `scripts/debug/capture_prologo.gd -- o01` → `docs/screenshots/o01_cena_{portao,escadaria,guarita,rua,saida}_x3.png`.
Reuso: céu e lago da H03 (`ceu_mar`), calçada da P04, cantaria, estandarte, banco, fardos e dois vãos da arcada
da P03 (começo do pórtico do pátio), lanternas e props do cais V3.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| muralha_o01 (face de dentro: torre do portão com o arco da entrada e janela acesa, cortina com ameias e seteiras, porta da escada da muralha, quina) | 480x300 | O | RASCUNHO |
| escadaria_o01 (quatro lances com faixas de tijolo, mureta no patamar) | 384x128 | O | RASCUNHO |
| casario_o01 (colina com a fortaleza, casas em socalcos, igreja com cúpula, ciprestes; abre para o lago a leste; parallax, repete) | 640x220 | O | RASCUNHO |
| guarita (telheiro, banco, escudo, lanças, lanterna) | 64x76 | O | RASCUNHO |


### O02: Pátio de Santa Sofia (2026-12-21)

Gerador: `node tools/sprites/elenco_v3/ocrida_o02.js` → `assets/environment/ocrida_o02/` (cores do cais V3 + `azul` e `pele`
de raster.js para o mosaico). Na cena: `arte_o02()` em `tools/levels/arte_ocrida.py`.
Capturas: `scripts/debug/capture_prologo.gd -- o02` → `docs/screenshots/o02_cena_{portico,fonte,ciprestes,catedral,portal}_x3.png`.
Reuso: arcada, nicho, banco e lajes da P03; cipreste e flores do Vale; casario da O01; céu e lago da H03.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| fachada_o02 (flanco sul da catedral: arcadas cegas de tijolo em dois registros, bíforas das galerias, tambor e cúpula de chumbo, nártex com o portal aberto e a Virgem em mosaico no tímpano) | 400x280 | O | RASCUNHO |
| fiale_o02 (fonte de ablução: bacia de mármore com cruzes no bloco do graybox, colunas, cupulim, dois jorros) | 128x136 | O | RASCUNHO |


### Fundo de Ócrida (2026-12-21)

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| fundo_ocrida (céu do fim da tarde, serra da Galičica na outra margem, sol no vale entre os montes, lago com reflexo, barcos de pesca, mosteiro pequeno; repete em x; horizonte na linha 205, como o ceu_mar) | 640x360 | O | RASCUNHO |

Gerado em `tools/sprites/elenco_v3/ocrida_o01.js` → `assets/environment/ocrida_o01/fundo_ocrida.png`. Substitui o `ceu_mar` do cais
nas salas O (função `fundo_ocrida()` em `tools/levels/arte_ocrida.py`).


### O03: Santa Sofia por dentro, kit A07 (2026-12-21)

Gerador da nave e candelabro frontal: `python3 tools/sprites/atlas_chatgpt/nave_santa_sofia.py` (pranchas em `referencias/chatgpt/O/`). Kit original: `node tools/sprites/elenco_v3/ocrida_o03.js`. Releitura
autoral do programa de afrescos do arcebispo Leão: afresco com fundo azul, não mosaico. Na cena: `arte_o03()` em
`tools/levels/arte_ocrida.py`. Capturas: `scripts/debug/capture_prologo.gd -- o03` →
`docs/screenshots/o03_cena_{entrada,descanso,galeria,abside,galeria_leste,leste}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| nave_o03 (a igreja inteira alinhada com a colisão: abside com a Virgem entronizada e o Menino no medalhão, Comunhão dos Apóstolos, nove santos bispos e sintrono; São Basílio e São João Crisóstomo dos lados; pilares; galerias com parapeito, colunas e arcos; escadas; Hospitalidade de Abraão; Três Jovens na fornalha; santos guerreiros; arco triunfal com medalhões; chão de opus sectile, com faixa pisável em y 704 e arcadas laterais profundas) | 1280x768 | O | EM REVISÃO |
| templon_o03 (placas com cruzes, colunelos, epistílio com ícones, porta aberta) | 300x104 | O | RASCUNHO |
| polykandelon (4 quadros de chama) + corrente_o03 | 4× 44x30; 3x8 | O | RASCUNHO |
| candelabro; proskynetarion | 14x58; 26x52 | O | RASCUNHO |
| candelabro_frente (parallax 1.12, à frente do jogador) | 28x100 | O | EM REVISÃO |
| feixe_o03 (luz da cúpula, alfa 0.1); tapete_o03 (repete em x) | 120x340; 64x6 | O | RASCUNHO |
