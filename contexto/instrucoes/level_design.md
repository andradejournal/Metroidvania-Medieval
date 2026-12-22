# IMAGO DEI — Auditoria de level design

**Agente:** `level_designer` · **Data:** 22/12/2026 · **Estado:** diagnóstico, correções pendentes.

## Escopo e método

Auditoria das 24 salas geradas do prólogo (16 de superfície + 8 subterrâneas), da Fase Beta 1 e, em nível de inspeção, do cais jogável de teste. Comparação entre o documento `contexto/level_design/Metroidvania_Medieval_Prologo_Level_Design.md` (principalmente §§ 2, 3, 7, 9), a geometria de `tools/levels/gen_prologo_graybox.py`, as cenas `.tscn` existentes e o controlador real. Coordenadas locais em pixels, origem no canto superior esquerdo e Y crescente para baixo. A altura de colisão em pé mede 58 px, salto máximo medido 51,3 px e alcance horizontal 89,4 px; o design recomenda 0,7 desses valores para saltos intermediários e 1,5 × altura de colisão (87 px) para corredores e áreas de aterrissagem.

**Confirmado** indica divergência verificável de geometria, estado ou execução. **Risco** indica situação ainda não demonstrada como falha do jogador. **Pendente** indica sistema necessário ao design ainda ausente do estágio atual. A validação gráfica detalhada e o playtest humano ainda precisam confirmar a legibilidade das rotas. O código e as cenas foram preservados, inclusive as alterações locais em andamento.

## Resumo de prioridades

| ID     | Prioridade | Estado         | Problema                                                                                                |
| ------ | ---------- | -------------- | ------------------------------------------------------------------------------------------------------- |
| LD-001 | Alta       | Confirmado     | Portas de progressão e atalho da arena abertos sem as condições narrativas.                             |
| LD-002 | Alta       | Confirmado     | Conexões verticais D03↔D04, D06↔D07, D07↔D08 exigem cair nos dois sentidos.                             |
| LD-003 | Alta       | Confirmado     | O acesso M02↔D01 muda de altura no retorno e não representa a mesma escada de entrada.                  |
| LD-004 | Média      | Risco de ritmo | D03 exige 28 saltos no retorno; subida integral passou, mas a duração e repetição precisam de playtest. |
| LD-005 | Média      | Confirmado     | D05 tem entrada baixa e retorna ao nível elevado de D03, sem correspondência física de alturas.         |
| LD-006 | Alta       | Pendente       | Checkpoints narrativos e reabertura de portas não integrados ao prólogo.                                |
| LD-007 | Média      | Confirmado     | Plataformas finas na camada incorreta, BUG-004, comprometem retorno pelas rotas elevadas.               |
| LD-008 | Média      | Risco          | Portas laterais ocupam toda a altura das salas, inclusive acima de portais visuais.                     |
| LD-009 | Média      | Risco          | Caminhos estreitos, repetição de degraus e rotas secundárias pouco diferenciadas.                       |
| LD-010 | Média      | Confirmado     | Recarregar a sala recria o jogador e inimigos, sem persistência do inventário/estado narrativo.         |

## Achados e propostas

### LD-001 — Progressão pode ser ignorada

A cadeia de superfície é sempre conectada em `LIGACOES_H`, e o gerador instancia `Passage` para cada conexão sem condição (§ `build_room`, aprox. linhas 1270–1280). `scripts/level/passage.gd` chama `SceneTransition.go_to()` ao tocar o volume. A caminhada automatizada P01→O03→P01 completou as 30 passagens sem realizar eventos de reunião, emboscada, investigação ou reencontro. Isso é suficiente para validar o graybox, mas contradiz a matriz de travas para a versão narrativa. P04→V01 deveria depender de EV02/03, V03→V04 e V04→M01 de EV07, M02→H01 de EV16, D07→D08 de EV12, D08→D01 de EV14. O03 também precisa de interação final autorizada por EV18. D08 contém atualmente um guardião provisório B01 (vida 120, dano 22) em x768, mas o atalho em x1120–1184 y416–448 está sempre habilitado. O teste existente atravessou o atalho sem registrar vitória. D08→D01 é explicitamente de mão única no gerador, enquanto o documento especifica acesso físico fechado em D01 e atalho liberado do lado da arena. A unilateralidade pode ser uma decisão intencional de saída única, desde que permaneça sinalizada; o retorno manual anterior precisa funcionar e o desbloqueio deve depender da vitória.

**Correção proposta:** modelar condições com estado persistente, placas/portões físicos alinhados às colisões e volumes que bloqueiem os níveis alternativos. Após cumprir a condição, testar ida, volta, morte e recarga. Fechar o atalho antes de derrotar B01 e sinalizar visualmente a saída superior após a vitória.

### LD-002 — Poços incoerentes de ida e volta

`POCOS` (linhas 148–154 do gerador) registra três conexões com `nivel=None` nos dois lados. `geom_passagem()` coloca os dois gatilhos abaixo da superfície do piso. Logo, para retornar ao piso superior, o jogador precisa cair novamente. Para um metroidvania isso prejudica a orientação espacial, mesmo quando a transição funciona tecnicamente.

| Ligação | Gatilho A | Gatilho B | Retorno comprovado |
|---|---|---|---|
| D03↔D04 | D03 x288–352 y1104–1152 | D04 x256–320 y720–768 | D04→D03 caiu e reapareceu em (384,1088). |
| D06↔D07 | D06 x1024–1088 y336–384 | D07 x256–320 y720–768 | D07→D06 caiu e reapareceu em (1120,320). |
| D07↔D08 | D07 x1024–1088 y720–768 | D08 x256–320 y720–768 | D08→D07 caiu e reapareceu em (1120,704). |

O documento descreve D06→D07 e D07→D08 como subidas, com entrada inferior na arena D08. São atualmente quedas. O teste oficial comprova a conectividade da ida e o teste auxiliar comprova as inversas, não a coerência arquitetônica.

**Correção proposta:** definir a altura relativa real de cada par de salas. Em cada ligação vertical, o lado alto deve ter a boca descendente e o lado baixo um acesso de subida reconhecível, preferencialmente uma escada `Ladder` com apoio seguro no desembarque (ou degraus/ziguezague, se a altura exigir). A transição deve ocorrer na extremidade da escada exigindo intenção de subir/descer. Em D04, saída superior de volta a D03; em D06 e D07, saídas elevadas para D07 e D08; os acessos inversos devem conduzir para baixo. Reposicionar marcadores para a borda segura do mesmo acesso. Manter a topologia da dungeon e não criar atalhos gratuitos para pular o guardião.

### LD-003 — Entrada da dungeon M02↔D01

M02 possui escada de plataformas finas (x768–1056) que sobe do piso y704 até y576, com gatilho x1056–1120 y576–608. D01 recebe o jogador em (352,512), no alto, e tem gatilho de subida x320–384 y416–448. Teste auxiliar: M02→D01 chega ao marcador alto; pular em D01 sobre esse marcador permite D01→M02, mas chega a (960,704), no piso 128 px abaixo da boca. Não há `Ladder` no prólogo. A transição automática em D01 pode ocorrer ao pular perto da entrada, sem comando de saída.

**Correção proposta:** alinhar portal, plataforma de chegada e passagem. Retornar em apoio elevado y576 e a uma distância segura do gatilho. Representar acesso como escada nas duas pontas, ou exigir comando de subir próximo ao portal em D01, mantendo o acesso leste à estrada. Preservar a porta do evento em M02→H01. O teste de retorno deve iniciar no piso inferior de D01 e subir todo o percurso, seguido de travessia ao lado correto de M02 sem teleporte auxiliar.

### LD-004 — D03, o poço vertical

D03 mede 640×1152. O gerador `zigzag(32,512,192,28)` cria 28 patamares com largura 96 px, desníveis de 32 px e bordas adjacentes, variando x32–512. O primeiro fica em y192, o último em y1056, e o piso em y1088. O desnível de cada salto está abaixo de 35,9 px (70% da altura medida), com largura superior à referência de 87 px, mas um retorno completo exige repetição de saltos. O teste oficial começa a passagem inferior em um ponto diretamente no fundo e o teste auxiliar confirma somente o salto do patamar superior para D02 (4 quadros, a partir do marcador em x80 y192). `valida()` aprova as superfícies por distância/desnível, porém não considera volume inteiro de personagem, contato com teto, direção, deslizamento, inimigos nem gatilho de passagem. Uma verificação física adicional, com robô que se aproxima da borda de cada patamar, saltou todos os 28 degraus desde (384,1088), alcançou o patamar y192 e saiu para D02. A geometria de subida passou com o kit inicial (corrida e pulo). A repetição permanece como risco de ritmo e a apresentação visual precisa comunicar o percurso. A queda ao sair de uma plataforma pode também aproximar o jogador da passagem inferior involuntariamente.

**Correção proposta:** medir a duração da subida em playtest humano e repetir o retorno D04→D03→D02 como uma sequência completa. Se ficar longo ou frustrante, usar uma escada segmentada na parede ou patamares de descanso que evitem repetir a mesma manobra. Reservar espaço para circulação lateral e tornar as entradas superior e inferior claramente distintas. A passagem para D05 deve conservar a sua altura intermediária y352.

### LD-005 — Ramal D05

Saída leste de D03 tem abertura x624–640 y256–352; chega-se em D05 pelo marcador `(64,704)`. O inverso volta a D03 em `(576,352)`; as duas transições passaram no teste auxiliar. D05 possui escadas internas e um nicho (grade de plataformas x128–384 até y576), mas sua entrada fica 352 px abaixo da altura local da abertura do poço. Como o ramal é horizontal, a descontinuidade funciona por teleporte, sem indicar a descida/esforço físico de retornar. Consequência: o jogador não entende se percorreu uma galeria lateral ou caiu a outro nível. A sala permanece opcional e há retorno pelo mesmo lado, portanto não se trata de softlock.

**Correção proposta:** desenhar a entrada de D05 na altura equivalente à galeria intermediária, com descida curta para o nicho e escada de retorno à mesma porta, ou representar claramente a passagem inclinada/escadaria oculta. Testar a exploração do nicho e o retorno desde o ponto mais baixo.

### LD-006 — Checkpoints e recuperação

O documento exige CP_P03, CP_V03, CP_D01 e CP_O03, com checkpoints narrativos e snapshots antes/depois da emboscada e guardião. Em `build_room` o gerador instala apenas marcador de entrada, jogador, NPCs, inimigos, HUD e passagens, além da arte. Os oratórios P03 e O03 são `Sprite2D`; a cena P03 possui interação de conversa, mas não o `Descanso` que existe na Beta 1. `SceneTransition` atualiza `player.checkpoint` para o marcador de chegada, sem guardar estado narrativo. Não há comprovação de recuperação integral após derrota na emboscada ou na arena. D03 possui poço inferior válido, não um abismo punitivo. O risco é o jogador reiniciar em um contexto incorreto quando a narrativa for implementada.

**Correção proposta:** instalar pontos de descanso funcionais nos locais planejados e associar a cada um snapshot de inventário, flags, combate e portas. Validar os seis casos de recarga de §7.4 do documento. Registrar o percurso de retorno da dungeon em segundos; só adicionar descanso interno antes de D08 se a duração justificar.

### LD-007 — Plataformas finas: dependência de física já registrada

O BUG-004 em `contexto/instrucoes/bugs.md` confirmou que plataformas `one_way_collision` estão na camada 1, mas a lógica de `Player.fits_at` só deveria tratar camada 1 como sólido. Em consequência, esquiva sob plataformas finas pode terminar em CROUCH involuntário. `drop_through()` também desativa a máscara 2, que não corresponde às plataformas colocadas na camada 1. Isso afeta principalmente salas de mezanino e dungeon de múltiplas alturas. A análise acima foi realizada sem esquiva no percurso principal. A correção desse bug é pré-requisito para validar retorno por plataformas, descer uma plataforma de mão única sob demanda e distinguir defeito de layout de defeito da física.

### LD-008 — Volumes horizontais grandes demais para portas visuais

As passagens W/E são por padrão volumes de 16 px que abrangem toda a altura da sala (`monta_todas`, linhas 259–268), mesmo quando a representação visual é um arco à altura do chão. Nas salas com plataformas elevadas junto ao extremo (P04, H03, O03, D01), uma saída horizontal pode desviar a rota de exploração se o jogador atingir a borda em altura. D03 E é exceção, com abertura limitada a y256–352. A caminhada comprovou as entradas pelo piso, não o disparo indevido em alturas alternativas.

**Correção proposta:** restringir gatilhos a portas reais quando o terreno permitir tocar bordas elevadas; fechar a parede acima/abaixo da abertura. Para saídas de paisagem abertas, manter a conexão ampla quando a altura não for relevante. Acrescentar teste que caminhe por cada beirada superior sem mudar de sala involuntariamente.

### LD-009 — Espaçamento e clareza de rotas

O gerador reportou zero superfícies fora dos limites de seu próprio teste. Entretanto, diversos degraus usam largura 32 ou 48 px (M01/M02, H02/H03, O03, D01/D02/D04/D05/D07/D08), menor que o alvo de aterrissagem confortável de 87 px. Degraus contíguos podem funcionar em conjunto, devendo ser avaliados com o envelope real do salto. V03 tem ponte plana x512–1408 a y576 e corredor inferior de 96 px de altura, reduzido para 64 px sobre as pedras x640–736 e x1184–1280. Isso é maior que a colisão em pé (58 px), mas menor que a referência de 87 px, criando margem de apenas 6 px nesses locais. O caminho inferior é dividido pelo pilar x832–1088; os bolsões devem retornar pelas próprias margens. O02/P03/H01 são corredores simples, com patamar baixo e sem risco geométrico aparente.

**Correção proposta:** medir saltos e aterrissagem sem rastejo forçado, alargar áreas obrigatórias onde o teste humano mostrar falha, manter bolsões opcionais claramente sinalizados. Em V03, preservar a ponte principal e fazer o retorno de cada bolsão. Não usar degraus cenográficos como indicação de um percurso que não existe na colisão. Ajustar leitura da entrada M02, galerias O03 e pisos D03 com a revisão visual das capturas atuais.

### LD-010 — Persistência e retorno do jogador

O BUG-002 confirmou perda de inventário durante transições. Além disso, a criação de cada sala instancia inimigos diretamente de `INIMIGOS`, sem flag persistente de combate, e `SceneTransition` preserva vida mas não o inventário. No prólogo, o desenho de chave/atalho, emboscada e investigação depende de flags estáveis. A recriação pode fazer uma sala voltar a seu estado inicial depois do retorno. Não há uma reprodução narrativa completa disponível para comprovar a totalidade desses efeitos.

**Correção proposta:** associar o inventário e flags narrativas ao estado persistente da sessão e diferenciar inimigos de exploração que podem reaparecer dos encontros únicos que devem manter resultado. Testar ida, volta e recarga em chaves, provas e guardião. Vincular ao BUG-002.

## Revisão sala a sala

Dimensões e pisos vieram de `monta_todas()`. A coluna Evidência descreve o que foi verificado. A caminhada percorreu todo o caminho B das 16 salas externas, ida e volta, com corrida e saltos ao travar. Nas salas subterrâneas, os testes de passagem partem de marcadores ou posições específicas. Nenhum teste automatizado equivale a exploração completa de todos os recantos.

| Sala | Evidência | Diagnóstico e ação |
|---|---|---|
| P01 — Cais | 1280×384; piso y320, patamar de 24 px; ida/volta OK | Caminho B simples e adequado ao começo. Validar interação de chegada e o quão clara é a margem não transitável. |
| P02 — Armazéns | 1280×768; degraus x64–352, plataformas a y576 e y480; ida/volta B OK | Confirmar ida ao recesso superior e retorno ao B após correção de BUG-004. Teste de superfície não escala ambos os mezaninos. |
| P03 — Praça | 1280×384; bloco x448–576 sobe 32 px; ida/volta OK | CP_P03 pendente apesar do oratório visual. Validar transição narrativa sem interromper retorno (LD-001/006). |
| P04 — Portão | 640×768; escada x96–384 e plataforma x384–576 a y576; ida/volta OK | Portão para V01 sempre aberto; verificar saída a partir do nível elevado e restringir volume se a passagem visual for apenas no piso (LD-001/008). |
| V01 — Estrada | 1920×384; rampas e obstáculos de 24 px; ida/volta OK | Percurso B funcionou. Trecho tutorial de combate precisa confirmar margem para recuar e retornar. Tempos de teste automatizado não equivalem à dificuldade humana. |
| V02 — Ruínas baixas | 1280×768; plataforma x416–928 y576, recesso y480; ida/volta B OK | Testar a subida ao recesso e retorno por ambas as escadarias, inclusive sob plataformas (LD-007). |
| V03 — Ponte | 1920×768; deck y576, bolsões baixos y704, pilar central; ida/volta OK | Falta emboscada em seus três estados, travas de saída e checkpoint. Confirmar saída dos bolsões pela margem e clearance de 64 px sobre pedras (LD-001/006/009). |
| V04 — Ruínas elevadas | 1280×768; mirante x768–992 a y512; ida/volta B OK | Volta automatizada à ponte em 498 quadros (~8,3 s, partindo da chegada leste), abaixo do alvo de 30–50 s. Não mede volta desde o mirante em combate. Confirmar esse trajeto e a trava V04→M01. |
| M01 — Subida | 1280×768; degraus x512–672 até y544; ida/volta B OK | Verificar rota U com degraus estreitos de 32 px e o retorno B; atualmente B contínuo permite evitar a escalada. Validar se duas rotas alternativas têm motivos de exploração. |
| M02 — Desfiladeiro | 1280×768; acesso D01 a y576, piso y704; ida/volta e conexão com D01 OK | Retorno ao piso abaixo do portal confirmado. Harmonizar acesso de entrada/saída e travar H01 até EV16 (LD-001/003). |
| D01 — Vestíbulo | 640×768; entrada M02 x352 y512, saída E; gatilho alto y416 | Ida D01→D02 e salto de volta a M02 funcionaram. Subida do piso até a entrada, recuperação e acesso/indicação do atalho ainda pendem (LD-003/006). |
| D02 — Cripta | 1280×384; abertura x960–1024 y320; patamares de 32 px | D02→D03 e retorno do topo de D03→D02 passaram. Testar volta até D01 desde o ponto de retorno x864, sem se aproximar novamente do poço. |
| D03 — Poço | 640×1152; 28 patamares e abertura E y256–352 | Subida integral y1088→y192 e saída D02 passaram; descida inferior e entrada/saída lateral passaram em testes isolados. Ritmo repetitivo é risco e retorno D04 cai de novo (LD-002/004). |
| D04 — Ossuário | 1280×768; piso com buraco x256–320, plataformas intermediárias | D03→D04→D06 e D04→D03 passaram, mas inverso exige queda; projetar escada de volta ao poço (LD-002). |
| D05 — Fosso lateral | 640×768; entrada W y704; nicho x256–384 y576 | D03↔D05 passou, porém nível de entrada não corresponde à galeria de D03 e o teste não explora nicho (LD-005). |
| D06 — Celas | 1280×384; abertura x1024–1088 no chão; patamares 32 px | D04→D06→D07 passou; D07→D06 também. Subida prevista para D07 foi trocada por queda (LD-002). |
| D07 — Câmara ritual | 1280×768; dois buracos no piso, x256–320 e x1024–1088; plataforma y512 | D06→D07→D08 e inversas testadas. As duas conexões têm quedas em ambas direções; acesso a D08 também pode ocorrer sem prova EV12 (LD-001/002). |
| D08 — Arena | 1280×768; guardião B01 x768, escada x880–1072; saída superior x1120 | Atalho oficial passou partindo do nível superior. Robô adicional também subiu os seis degraus desde o piso y704 até y512 e saiu por D01, com invencibilidade e B01 não derrotado. Trava, desbloqueio e retorno narrativo pendentes (LD-001/002/006). |
| H01 — Entrada rural | 1280×384; patamar 24 px; ida/volta OK | Acesso M02 deve ser gating narrativo antes do reencontro. A área é coerente para alívio depois da dungeon. |
| H02 — Praça do povoado | 1280×768; patamares e varanda y576; ida/volta B OK | Validar acesso voluntário à varanda, retorno ao piso e espaço para interações. Pregador/diálogo são provisórios; EV17 precisa de contexto narrativo. |
| H03 — Casas e saída | 1280×768; duas plataformas de 128 px acima do piso; ida/volta B OK | Testar os recuos e os dois percursos elevados. Volumes das bordas vão do chão ao teto (LD-008). |
| O01 — Portão urbano | 1280×768; degraus x64–448; ida/volta OK | Percurso inferior funciona e escadaria pode ser explorada. Testar retorno alto e entrada do guarda com passagem narrativamente proporcional. |
| O02 — Pátio | 1280×384; fiale sobre patamar x448–576 de 32 px; ida/volta OK | Geometria simples. Confirmar que o caminho até a entrada de Santa Sofia se distingue dos arcos decorativos. |
| O03 — Santa Sofia | 1280×768; duas galerias a y544 e escadas nas extremidades, retorno W OK | Testar ambas as galerias pela escadaria e retorno à nave. CP_O03 e interação final EV19 não estão implementados; passagem W elevada potencialmente ampla (LD-006/008). |

## Fase Beta 1 e cais jogável de teste

A cena `fase_beta1.tscn` é um mundo contínuo (3840×920), não parte da cadeia canônica do prólogo. O documento `contexto/level_design/LEVEL_DESIGN_BETA1.md` especifica hub H, escadas para muralha e cisterna, poço de retorno na Sala da Chave, portão-chavado e arena. A cena efetivamente contém `EscadaMuralha`, `EscadaCisterna`, `EscadaPoco`, 3 áreas de descanso, `Abismo`, `RetornoAbismo` e `PortaoPoterna`. O teste `fase_beta1_test.gd` confirmou descida à cisterna, travessia baixa, retorno pelo poço, porta bloqueada sem chave, coleta e abertura, passagem para arena, punição/retorno do abismo e oratório. Resultado 16/16. A estrutura de retorno por escadas do próprio jogo é uma referência prática para resolver as conexões LD-002/003. Pontos pendentes: confirmar a escalada inversa por cada acesso, retorno do Relicário C4, batalha e saída integral da arena sob condições de morte, e persistência ao voltar ao cais (BUG-002). O cais jogável contém escada, passagem baixa, oratório, abismo e marcador de retorno, além da passagem leste para Beta 1. O tester anterior comprovou passagem e movimento, mas nesta rodada não foi executada caminhada completa do cais; a revisão é parcial.

## Testes e limites

| Verificação | Resultado | O que demonstra |
|---|---|---|
| Validação geométrica `valida()` | 24/24 salas, 0 superfícies sinalizadas | Alcance teórico segundo limite de vão e desnível. |
| `prologo_caminhada_test.gd` | **30 passagens OK** | P01→O03→P01 por percurso B, com saltos ao travar. |
| `prologo_dungeon_test.gd` | **7 passagens OK** | Rota estrutural e atalho, começando algumas passagens em posição específica. |
| `fase_beta1_test.gd` | **16/16** | Mecânica de cisterna, poço, chave, porta, abismo e cura. |
| Teste auxiliar de transições | **8 reproduções positivas** | M02→D01 e inverso desde patamar alto, D03 topo→D02, D03↔D05, D04→D03, D07→D06, D08→D07. |
| Subida completa de D03 | **28/28 patamares + saída D02 OK** | Robô aproxima-se da borda de cada patamar e usa corrida e pulo. |
| Subida completa de D08 | **6/6 degraus + saída D01 OK** | Robô subiu cada degrau desde o piso e entrou no atalho sem derrotar o guardião, confirmando LD-001. |

Todos os testes foram executados em Godot 4.8 headless com `--fixed-fps 60`. Os registros temporários estão em `/tmp/imago-ld-caminhada.log`, `/tmp/imago-ld-dungeon.log`, `/tmp/imago-ld-beta1.log` e `/tmp/imago-ld-reverse2.log`, `/tmp/imago-ld-climb.log` e `/tmp/imago-ld-climb-d08.log`. Alguns testes emitiram avisos de recursos/instâncias retidos na saída do Godot. O teste auxiliar usou invencibilidade de debug para isolar a geometria, posicionou o jogador no marcador e produziu entradas horizontais/pulo. Retorno desde nichos e galerias, exploração completa de V03 inferior, dificuldade dos saltos em playtest humano e teste visual da arte permanecem abertos. As transições do gameplay foram testadas na versão atual; a validação de progressão depende da futura implementação das travas e dos estados narrativos.

## Critérios de aprovação após a reforma

1. Para cada conexão ordinária A↔B, entrar por A, sair por B, retornar pelo acesso correspondente e chegar a marcador seguro. Cada ligação vertical deve representar subida e descida coerentes e reconhecer a intenção do jogador.
2. Completar o prólogo e dungeon com o kit inicial, incluindo o retorno manual pelo poço D03 e o retorno do ramal D05. Repetir sem usar F10 ou teleporte de teste.
3. Validar os percursos elevados de P02/P04/V02/V04/M01/M02/H02/H03/O03 e os bolsões de V03. Confirmar espaço para salto, aterrissagem e retorno em ambos sentidos.
4. Validar todos os estados narrativos de portas, incluindo morte, abandono e reentrada do encontro. A passagem especial D08→D01 deve ser liberada por vitória.
5. Em revisão visual de todas as salas, usar os limites físicos como fonte da arte e avaliar se a abertura de um portal, escada ou plataforma comunica o trajeto que de fato existe.

## Fontes do projeto

- [Documento de level design do prólogo](../level_design/Metroidvania_Medieval_Prologo_Level_Design.md)
- [Documento da Fase Beta 1](../level_design/LEVEL_DESIGN_BETA1.md)
- [Gerador do graybox](../../tools/levels/gen_prologo_graybox.py)
- [Passagem de sala](../../scripts/level/passage.gd)
- [Transições](../../scripts/core/scene_transition.gd)
- [Controlador de Niketas](../../scripts/player/player.gd)
- [Registro de bugs do tester](bugs.md)

## Resumo dos erros — leitura rápida

### Erros confirmados

- **D03–D04, D06–D07 e D07–D08:** para voltar, o jogador precisa cair novamente. Deve existir um caminho de subida, como uma escada.
- **M02–D01:** ao sair das catacumbas, o jogador aparece abaixo da entrada original.
- **D03–D05:** a altura da entrada não corresponde à da passagem de retorno.
- **D08:** o atalho da arena pode ser usado antes de derrotar o guardião.
- **Prólogo:** portas que deveriam depender de eventos já estão abertas.
- **Plataformas finas:** algumas impedem o jogador de levantar após uma esquiva e podem prejudicar a descida pela plataforma.
- **Trocas de sala:** o inventário pode desaparecer, e encontros podem voltar ao estado inicial.

### Pontos que ainda precisam ser verificados ou concluídos

- **D03:** a subida funciona, mas exige 28 saltos e pode ficar cansativa. Avaliar o ritmo e a possibilidade de uma escada.
- **P02, P04, V02, V04, M01, M02, H02, H03 e O03:** testar os caminhos elevados e o retorno ao chão.
- **Algumas salas:** certos gatilhos de saída podem trocar de sala fora da porta visível.
- **V03:** conferir o espaço de passagem e o retorno dos trechos sob a ponte.
- **Checkpoints:** implementar os pontos de descanso e a recuperação dos estados narrativos previstos.
