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
| Devotano penitente | assets/enemies/devotanos | 2 | — | OK (estático) |
| Soldado reanimado | assets/enemies/reanimated | 2 | — | OK (estático) |
| Kenosiano contemplativo | assets/enemies/kenosianos | 5 | — | OK (estático) |
| Almanasiano | assets/enemies/almanasianos | 5 | — | OK (estático) |

## Cenário provisório

| Asset | Pasta | Status |
|---|---|---|
| Cais estático 640x360 (pacote V3) | assets/backgrounds/cais_provisorio.png | provisório |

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

| Asset | Pasta | Modelo | Status |
|---|---|---|---|
| Salas P01–P04 e V01–V04 em cinza (`gen_prologo_graybox.py`) | scenes/environments/prologo | S | GRAYBOX (sem arte; sem `Passage`) |
| Arte das salas do Prólogo | environment | O | P01, P02, P03 e P04 com arte (RASCUNHO); demais em graybox |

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

### O01: Portão urbano de Ócrida (lista aprovada pelo dono em 2026-12-21)

Pesquisa e lista das três salas de Ócrida: `docs/ARTE_OCRIDA.md`. Mesmas cores do cais V3 (nenhuma cor nova);
Ócrida se distingue pela **alvenaria mista** (fiadas de pedra com faixas de tijolo da rampa `casco`) e pelos
arcos de aduelas alternadas. Gerador: `node tools/sprites/elenco_v3/ocrida_o01.js` → `assets/environment/ocrida_o01/`.
Na cena: `arte_o01()` em `tools/levels/arte_ocrida.py` (ligado por `instala`, como as catacumbas).
Capturas: `scripts/debug/capture_prologo_o01.gd` → `docs/screenshots/o01_cena_{portao,escadaria,guarita,rua,saida}_x3.png`.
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
Capturas: `scripts/debug/capture_prologo_o02.gd` → `docs/screenshots/o02_cena_{portico,fonte,ciprestes,catedral,portal}_x3.png`.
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

Gerador: `node tools/sprites/elenco_v3/ocrida_o03.js` → `assets/environment/ocrida_o03/` (cores do cais V3 e do elenco). Releitura
autoral do programa de afrescos do arcebispo Leão: afresco com fundo azul, não mosaico. Na cena: `arte_o03()` em
`tools/levels/arte_ocrida.py`. Capturas: `scripts/debug/capture_prologo_o03.gd` →
`docs/screenshots/o03_cena_{entrada,descanso,galeria,abside,galeria_leste,leste}_x3.png`.

| Asset | Tamanho | Modelo | Status |
|---|---|---|---|
| nave_o03 (a igreja inteira alinhada com a colisão: abside com a Virgem entronizada e o Menino no medalhão, Comunhão dos Apóstolos, nove santos bispos e sintrono; São Basílio e São João Crisóstomo dos lados; pilares; galerias com parapeito, colunas e arcos; escadas; Hospitalidade de Abraão; Três Jovens na fornalha; santos guerreiros; arco triunfal com medalhões; chão de opus sectile) | 1280x768 | O | RASCUNHO |
| templon_o03 (placas com cruzes, colunelos, epistílio com ícones, porta aberta) | 300x104 | O | RASCUNHO |
| polykandelon (4 quadros de chama) + corrente_o03 | 4× 44x30; 3x8 | O | RASCUNHO |
| candelabro; proskynetarion | 14x58; 26x52 | O | RASCUNHO |
| feixe_o03 (luz da cúpula, alfa 0.1); tapete_o03 (repete em x) | 120x340; 64x6 | O | RASCUNHO |
