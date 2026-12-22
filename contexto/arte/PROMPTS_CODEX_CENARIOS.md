# Prompts para o Codex: cenários do Prólogo, por letra

Um prompt por área (letra do ID das salas). Cada um explica as salas com o que o level design
(`contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md`, seções 3.3 e 5.4) e o
`ASSET_LIST.md` já definem. Todos os assets de cenário estão em **RASCUNHO**: o trabalho do Codex é
revisar e refinar, não recomeçar.

## Bloco comum (cole no início de qualquer prompt abaixo)

```text
Projeto: Imago Dei (Godot 4, GDScript, pixel art 640x360, 3x em 1080p). Leia antes: CLAUDE.md, AGENTS.md,
contexto/projeto/PROGRESS.md, contexto/arte/ART_DIRECTION.md e contexto/projeto/ASSET_LIST.md.
Regras:
- Não edite PNG nem .tscn à mão: edite o gerador (.js/.py) e regenere.
- Colisão, entradas e progressão do graybox NÃO mudam; arte não substitui colisão.
- Niketas (70 px) é a régua: porta ~96 px, degrau 32 px. Ele deve continuar sendo o ponto mais claro.
- Luz principal vinda de oeste (esquerda). Sem antialiasing, sem cor nova sem justificar, sem espelhar/esticar para animar.
- Fundo nunca parece piso; primeiro plano nunca esconde inimigo nem finge plataforma.
- Arquitetura bizantina de 1064 (arco pleno, alvenaria mista, telha canal). Nada de gótico.
Entrega: rode o gerador, olhe o PNG ampliado, rode scripts/debug/capture_prologo.gd -- <salas> e confira
docs/screenshots/<sala>_*_x3.png. Rode os testes (movement_test.gd, passage_test.gd). Atualize PROGRESS.md e
o status no ASSET_LIST.md. Liste o que ainda destoa em vez de dar por perfeito.
```

---

## P — Porto de Dirráquio (P01–P04)

Gerador: `tools/sprites/elenco_v3/` (`cais_p01`, `cais_p02`, `praca_p03.js`, `portao_p04.js`), cores do cais V3.
Montagem: `tools/levels/gen_prologo_graybox.py` (`arte_p04()` etc.).

```text
[bloco comum]
Tarefa: revisão de arte da área P, na ordem de jogo. Critério de gameplay: entrar no porto e chegar à estrada sem
combate; explorar o mezanino da P02 e voltar ao piso sem ficar preso.
- P01 Cais (2x1, saída E): piso longo, um desnível baixo, água não transitável, chegada marcada. Fundo: Mar
  Adriático, barcos, muralhas distantes. Props pequenos (cordas, redes, cestos de 12-16 px) estão ruidosos: simplificar.
- P02 Armazéns (2x2, W<->E): piso B, mezanino U, escada/plataformas, recesso acima do corredor. Interior com janelas
  altas e luz filtrada; reaproveita A02 (madeira e comércio). O mezanino precisa ler como plataforma.
- P03 Praça (2x1): espaço amplo e plano, patamar baixo, nichos que não travam a rota. Arcada, bancos, estandartes
  discretos, bagagens (fardos leem mal em 1x), fachadas com abertura para o porto (hoje chapadas: dar profundidade).
- P04 Portão (1x2): subida curta até o muro, adarve opcional, saída E. Portão aberto/fechado (o fechado ainda está
  fora da cena, reservado ao EV02), carroça do comboio (EV03), marco miliário.
Entregue capturas das quatro salas e a lista do que continua RASCUNHO.
```

## V — Vale do Genuso (V01–V04)

Gerador: `node tools/sprites/elenco_v3/vale_v.js` → `assets/environment/vale_v/` (kit A03 natureza + ruínas de calcário
com musgo, rio com as rampas `mar`/`reflexo`).

```text
[bloco comum]
Tarefa: consolidar o kit do Vale e revisar V01-V04 em sequência.
- V01 Estrada florestal (3x1): rampas suaves, solo firme, obstáculo baixo, dois trechos abertos. Bosque, colinas e
  caminhos distantes (parallax 0.3).
- V02 Ruínas da estrada (2x2): corredor B e plataforma U por degraus, recesso opcional no alto. Colunas quebradas e
  muretas (A01 com desgaste), árvores atrás das ruínas.
- V03 Ponte do Genuso (3x2): a sala mais importante. Ponte plana para carroças, margens largas, camada baixa opcional
  de pedras secas sob a ponte. Rio e barranco ao fundo. A ARTE TEM TRÊS ESTADOS (ida / emboscada / após) sobre a MESMA
  colisão: carroças A/B intactas -> danificadas -> danos permanecem; props deslocados; fumaça e poeira pontuais.
  Faça as variantes como grupos/subcenas, nunca três imagens inteiras da sala. Dano é persistente.
- V04 Ruínas da encosta (2x2): subida B/U com saltos seguros e mirante interno; vigia romano em ruína; vale ao fundo.
  Voltar à ponte deve levar menos de 30-50 s.
Entregue capturas dos três estados da V03.
```

## M — Montanhas da Candávia (M01–M02)

Gerador: `node tools/sprites/elenco_v3/montanha_m.js` → `assets/environment/montanha_m/` (céu da hora azul, estrelas,
três serras com névoa).

```text
[bloco comum]
Tarefa: revisar M01 e M02.
- M01 Subida (2x2): terraços rochosos, duas rotas locais (baixa e alta) que se reencontram; saltos intermediários.
  A03 com variante de altitude: vegetação rala, trilha, montanhas sobrepostas e névoa.
- M02 Desfiladeiro (2x2): encontro de rotas, saída E para H01 (volume fechável) e acesso F, por escadaria/poço, à D01.
  Fenda, portal antigo, escadaria, obstáculo na estrada. A entrada da dungeon deve ser identificável do caminho
  principal, sem símbolos explícitos demais. O retorno do subterrâneo cai na mesma sala, sem salto impossível.
Cuidado: névoa e primeiro plano não podem esconder a borda das plataformas.
```

## D — Catacumbas almanasianas (D01–D08)

Gerador: `python3 tools/environment/catacumbas_a06.py [--folha]`; montagem em `tools/levels/arte_catacumbas.py`.
Ambientação "breu e vela" (decisão do dono): rampas `cripta`/`cripta_fria` em `tools/lib/palette.py`, CanvasModulate
quase preto, PointLight2D âmbar tremendo nas velas, luz fria seguindo o Niketas.

```text
[bloco comum]
Tarefa: revisar D01-D07 e fazer a D08. Rota estrutural: D01->D02->D03->D04->D06->D07->D08->D01; D05 é ramal opcional.
- D01 Vestíbulo (1x2): entrada pelo topo, corredor E, portão de atalho (grade fechada) legível.
- D02 Cripta (2x1): corredor baixo, dois patamares, recuo lateral; nichos funerários, candelas.
- D03 Poço (1x3): vertical, plataformas alternadas, saída inferior para D04 e lateral E para D05; pouca distração.
- D04 Ossuário (2x2): galeria larga, plataformas intermediárias; ossos leem como textura fina em 1x: dar contraste.
- D05 Fosso lateral (1x2): ramal opcional com depósito/item discreto; visual de segredo, legível.
- D06 Celas (2x1): reentrâncias rasas, portas de cela interativas, indícios de vítimas.
- D07 Câmara ritual (2x2): pé-direito alto, plataforma de observação, mesa ritual e manuscritos; símbolo fictício dos
  almanasianos, sem confundir com culto cristão real.
- D08 Arena (2x2): continua graybox. Piso central largo, duas pontas de recuo, acesso superior ao atalho para D01.
  Piso de arena, portas e saída superior, em escala de grande câmara. O guardião B01 fica fora desta tarefa.
Também: variar a parede (a repetição de 128 px aparece) e propor o som de gotejamento só como nota, sem gerar áudio.
```

## H — Povoado (H01–H03)

Gerador: `node tools/sprites/elenco_v3/povoado_h.js` → `assets/environment/povoado_h/` (cores do cais V3 + rampa `folha`
do Vale; céu e lago reaproveitados).

```text
[bloco comum]
Tarefa: revisar H01-H03.
- H01 Entrada rural (2x1): estrada e pátio, transição gradual da montanha para a zona habitada; cercas, cestos,
  vegetação cultivada, lago ao longe.
- H02 Praça (2x2): piso público largo, varanda/escada secundária, trajeto principal livre. Mercado, bancas, bancos e
  vestígios de imagem danificada; o NPC pregador (EV17) precisa de espaço legível.
- H03 Casas e saída (2x2): interiores como reentrâncias exploráveis na própria sala, plataforma superior opcional,
  saída E para Ócrida. Sem criar novas salas.
Mantenha A02/A03/A05 coerentes entre as três salas.
```

## O — Ócrida (O01–O03)

Referência: `contexto/arte/ARTE_OCRIDA.md` e `contexto/referencias/ocrida_kit_chatgpt/` (só inspiração).
Geradores: `ocrida_o01.js`, `ocrida_o02.js`, `ocrida_o03.js` em `tools/sprites/elenco_v3/`; montagem em
`tools/levels/arte_ocrida.py`. Assinatura: **alvenaria mista** (pedra com faixas de tijolo `casco`) e arcos de aduelas
alternadas; fundo `fundo_ocrida` (lago, Galičica, mosteiro).

```text
[bloco comum]
Tarefa: revisar O01-O03 (os PNGs de O01/O02 já têm mudanças locais não commitadas: verifique antes com git diff).
- O01 Portão urbano (2x2): acesso murado, escadas amplas e caminho em nível; muralha, portão, cidade em relevo.
- O02 Pátio (2x1): praça plana, acesso claro à igreja; muros, arcadas, mosaico (rampas `azul`/`pele`), exterior da
  catedral contextualizado; reaproveita arcada/nicho da P03 e cipreste do Vale.
- O03 Santa Sofia (2x2): ponto final de progressão. Nave ampla e galeria superior opcional por escada; pilares,
  luminárias, mosaicos/afrescos, mobiliário litúrgico. Releitura autoral do contexto de Ócrida, não reconstrução exata;
  pesquisar antes de criar qualquer motivo religioso. É a sala de maior acabamento (kit A07).
Confira a continuidade O01->O02->O03 (mesma luz e mesma alvenaria) e o contraste do Niketas no fundo claro.
```
