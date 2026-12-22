---
name: imago-dei-reforma-assets
description: Reforma estética de assets não personagens de Imago Dei, com inspiração visual abstraída das referências abertas e adaptada ao contexto de cada peça e sala.
---

# IMAGO DEI — Skills para reforma estética dos assets

Guia operacional para Codex e Claude. Aplique uma ou mais skills deste documento a uma solicitação concreta de reforma visual. A finalidade é elevar o acabamento do projeto e reduzir retrabalho, preservando a identidade de Imago Dei, a época (1064), a função de cada asset e a legibilidade do metroidvania.

## 1. Regra central — inspiração estética contextual

**Estas skills são instrumentos de inspiração, interpretação e direção de arte. Não servem para converter o visual de um pack de referência literalmente em assets de Imago Dei.** Cada asset deve ser concebido de novo a partir de sua função, da região, do material, da iluminação, da escala e da composição da sala em que será utilizado.

O procedimento é observar uma qualidade estética, abstrair o princípio que a produz e criar uma solução original adequada ao contexto do jogo. Uma janela gótica pode ensinar como uma abertura iluminada cria profundidade e concentra o olhar. Em Santa Sofia de Ócrida, essa observação pode resultar em uma janela de arco pleno com aduelas, luz discreta e uma composição bizantina própria. A forma, proporção, desenho e distribuição de pixels pertencem à nova peça. Para as catacumbas, o mesmo princípio pode resultar em um nicho funerário parcialmente iluminado. Para uma montanha, pode resultar numa abertura atmosférica entre duas serras.

- Use `referencias_abertas/` somente para observação. A pasta permanece como acervo de estudo, com seu `.gdignore` e seus créditos.
- É vedada a cópia de pixels, contornos reconhecíveis, composição específica, tiles, padrões de textura, ornamentos, títulos ou recortes dos packs. Recolorir, redimensionar, espelhar ou retexturizar uma peça de referência também constitui uma transferência literal, que esta skill não autoriza.
- Traduza cada princípio para os materiais e a história locais. Madeira salgada do porto, tufo e calcário de ruína, solo do vale, rocha fria da montanha, pedra úmida das catacumbas e alvenaria mista de Ócrida exigem soluções visualmente diferentes.
- Os assets de cenário aprovados do próprio jogo e a sala real são as referências de continuidade. Use os sprites de personagens existentes como régua para escala, contraste e leitura espacial.
- O escopo inclui ambientes, fundos, terreno, arquitetura, props, luz, efeitos e interface em `assets/`. Sprites de personagens e inimigos permanecem fora da reforma. Áudio tem um módulo opcional próprio, caso solicitado.

## 2. Como invocar

Exemplos de pedido para qualquer agente:

> Leia `docs/SKILLS_REFORMA_ASSETS.md` e aplique `reformar-alvenaria` e `integrar-revisar-sala` ao portão P04. Faça uma reforma original da cantaria, mantendo a arquitetura de 1064 e o layout jogável.

> Aplique `reformar-parallax` e `reformar-vegetacao-terreno` a V01 e V02. Use as referências florestais para estudar profundidade e bordas, adaptando o resultado ao Vale do Genuso.

> Aplique `auditar-e-priorizar` ao conjunto inteiro do Prólogo e execute a reforma por famílias, começando pelas peças de maior impacto visual.

O agente deve identificar a skill pelo nome mesmo que este arquivo tenha sido aberto manualmente. Para instalação automática posterior como skill, o conteúdo pode ser colocado em uma pasta de skill com o nome acima e arquivo `SKILL.md`. O arquivo atual é deliberadamente autocontido e funciona também como instrução de projeto para Claude.

## 3. O que as referências realmente ensinam

Análise das imagens locais (prévia e tiles de igreja/castelo/cidade, conjuntos de pedra, camadas e terreno de bosques e montanhas). A aplicação abaixo é uma leitura de qualidades visuais transferíveis, não uma receita de reprodução.

| Referência local | Observação estética | Princípio aproveitável | Adaptação a Imago Dei |
|---|---|---|---|
| `ansimuz_igreja/tileset.png`, `backgrounds.png`, `column.png` | Pedra violeta escura, arcos e colunas destacados por volumes, velas quentes concentradas, grandes áreas de sombra | Hierarquia entre arquitetura estrutural, recessos e focos litúrgicos; iluminação seletiva | Colunas bizantinas, arcos plenos, cúpulas, lamparinas e mármore. O03 e oratórios; a iconografia deriva do contexto histórico e do roteiro |
| `ansimuz_colecao/Gothic-Castle-Files/PNG/gothic-castle-preview.png` | Piso elevado com borda clara, paredes recuadas de baixo contraste; ritmo de pilares e vãos | Separação entre superfícies jogáveis e arquitetura de fundo, variedade de módulos | P02, P03, P04, O01: cantaria, arcadas e estruturas de madeira com espessura visível |
| `ansimuz_colecao/Old-dark-Castle-tileset-Files/PNG/preview-old-dark-castle-interior-tileset.png` | Luz sobre os blocos, massas de breu, recortes de portas e janelas, arquitetura emergindo da penumbra | Profundidade por valor, iluminação localizada, contraste de materiais | D01–D07: pedra úmida, nichos, ossuários, focos de vela e galerias legíveis; P02 para interiores sombreados |
| `ansimuz_colecao/night-town-background-files/night-town-background-previewx1.png` | Cidade em planos, casas de silhuetas diversas, janelas pontuais, serras e copas entre fachadas | Ritmo de massas edificadas, hierarquia fria/quente, parallax e uso de silhueta | Dirráquio, povoado e Ócrida com telha canal, campanários e cúpulas apropriados, céu conforme hora da região |
| `stony_tiles/Tileset_Stones_32x32.png` e `Tileset_Stones_16x16.png` | Pedras de contornos variados, clusters claros e escuros, cantos internos/externos e corpo com menos luminosidade | Pedra construída por planos de volume, conectividade modular e irregularidade intencional | Cais, muralhas, ruínas romanas, muros secos, fundações e catacumbas com padrões e dimensão próprios |
| `karsiori_mountains/…/Tiles/Pixel Art Tiles and Backgrounds - Mountains.png` e `Backgrounds/Mountains 1–4.png` | Terreno com borda gramada e núcleo escuro, inclinações conectáveis, montanhas com faces iluminadas e capas sobrepostas | Superfície de contato compacta, stratificação do solo, profundidade atmosférica e leitura da topografia | V01–V04 e M01–M02: estrada sulcada, capim ralo, pedra da Candávia, faces de calcário e serras em hora azul |
| `karsiori_woods/Backgrounds/WOODS - First.png` até `Fourth.png`, `BACKGROUND.png`, `VINES - Second.png` e `Tiles/Tilesheet - WOODS.png` | Árvores grandes em silhueta enquadram clareiras; camadas perdem contraste à distância; raízes e vegetação definem a borda do piso | Profundidade por silhueta, espaço negativo, vegetação organizada por planos e bioma | Vale do Genuso: carvalhos, oliveiras, ciprestes, arbustos e raízes com formas específicas da região e iluminação do entardecer |
| `forest_pass/PNG/Tlayer1.png`, `Tlayer2.png`, `Tlayer3.png`, `Textures&trees.png`, `bgcolor.png` | Bandas de mata simplificadas, árvores reconhecíveis com pouquíssimos tons, relevo escuro com borda de luz | Economia visual à distância, variedade de alturas, contraste simples | Pinhal da Candávia, bosques secundários, neblina e primeiro plano moderado; preservar a leitura da estrada |

Origem registrada em [`CREDITOS.md`](../referencias_abertas/CREDITOS.md) e em `FONTE_E_LICENCA.md` de cada pack. O registro local declara CC0; a regra estética de originalidade aplica-se independentemente da licença. A análise não depende de novas consultas à internet.

## 4. Diagnóstico do projeto e prioridades

As capturas existentes mostram um projeto com boa identidade cromática, horizonte dourado, iluminação pontual e personagens já detalhados. A diferença de acabamento aparece sobretudo na precisão geométrica e na repetição de algumas texturas do cenário. Este diagnóstico usa as capturas disponíveis; confirme o estado atual da sala antes da reforma.

| Família | Evidência de revisão | Oportunidade | Prioridade sugerida |
|---|---|---|---|
| Porto P01–P04 | `p01_cena_chegada.png`, `p02_cena_mezanino.png`, `p03_cena_portal.png`, `p04_cena_chegada.png` | Muros de tijolos muito regulares, faces de madeira planas, fachadas distantes com poucos relevos. Enriquecer bordas, materiais, vãos e iluminação sem enfraquecer o pôr do sol | 1 |
| Vale V01–V04 | `v01_cena_tronco.png`, `v02_cena_portico.png`, `v03_cena_comboio.png` | Solo escuro com pontos dispersos, árvores com massas arredondadas semelhantes, ruínas com encaixes rígidos. Introduzir perfis vegetais diferentes, estratos e cantaria quebrada com intenção | 1 |
| Candávia M01–M02 | `m01_cena_terracos.png`, `m02_cena_portal.png` | Grandes polígonos de rocha com textura reduzida; valor semelhante entre alguns maciços. Estruturar fraturas, planos, pinhal e névoa, mantendo a hora azul | 2 |
| Povoado H01–H03 | `h02_cena_mercado.png` | Enxaimel regular, variação limitada da pedra/plaster e borda do terreno compartilhada com o porto. Dar materialidade rural, reparos pontuais e detalhes cotidianos | 2 |
| Catacumbas D01–D07 | `d02_fundo.png` | Atmosfera de breu e vela forte, mas áreas extensas de alvenaria desaparecem e motivos repetem. Melhorar nichos, estratos úmidos, luz e bordas da plataforma dentro da estética escura aprovada | 1 |
| Ócrida O01–O03 | `o01_cena_portao.png`, `o03_cena_entrada.png` | Alvenaria mista e ícones já individualizam a cidade. Aprofundar aduelas, colunas, mármore, mosaicos e recessos, preservando o desenho litúrgico e a pesquisa de Ócrida | 2 |
| Assets compartilhados | `props_cais_v3_folha_x3.png`, `assets/environment/props/`, `assets/effects/` | Props e efeitos reaproveitados em várias áreas. Uma boa revisão por família multiplica a qualidade das salas | 1, em paralelo com a família correspondente |

Priorize a peça que aparece em muitas salas antes de uma peça rara, desde que a revisão respeite a identidade e as condições de uso em todas elas. Em pedidos menores, execute apenas a família solicitada. Os números são uma sugestão de ordem de trabalho, não um requisito de sequência.

## 5. Contrato técnico e artístico comum

- **Escala atual:** 640×360 internos, zoom inteiro de 3× em 1080p, densidade 1 pixel de arte por pixel interno, filtro nearest. Personagens de 62–77 px servem de régua visual. Os tiles antigos de 16 px e fundos 480×270 documentados no projeto pertencem à escala anterior. Consulte a geometria e a dimensão do asset real; a grade de terreno de 32 px citada em `CREDITOS.md` é uma referência de módulo e não exige que todas as texturas tenham esse tamanho.
- **Paleta:** use as rampas reais da família. Catacumbas e cenário legado usam `tools/lib/palette.py` (`pedra`, `cripta`, `cripta_fria`, `fogo`, etc.). O porto, Vale, povoado, montanha e Ócrida utilizam rampas V3 registradas nos respectivos geradores JS (`cantaria`, `pano`, `casco`, `longe`, `madeira`, `folha`, `frio`/`ferro` e outras locais). Essa diferença já existe; preserve a fonte de verdade do gerador em uso. Novas rampas requerem justificativa artística e devem ser centralizadas na família adequada. Se mudar a paleta mestre, rode `python3 tools/build_palette.py`.
- **Materiais:** clusters de 2–8 px como ponto de partida, tornando-os menores ou maiores conforme distância e escala. Use sombras de contato, volumes e irregularidades agrupadas. Reserve contorno mais escuro à borda que realmente pede separação; as luzes e sombras devem acompanhar a estrutura física do objeto.
- **Iluminação:** entardecer dourado no Adriático e no vale, hora azul nas montanhas, breu frio com velas âmbar nas catacumbas. A arquitetura, objetos e relevo recebem a mesma direção de luz da sala. Preserve valores de pico dos personagens e dos elementos interativos. Gradientes suaves, ruído aleatório aparente, antialias difuso, cores neon e excessos de partículas contrariam a direção de arte.
- **História:** consulte `docs/ART_DIRECTION.md`, `docs/Metroidvania_Medieval_Prologo_Level_Design.md` e, em Ócrida, `docs/ARTE_OCRIDA.md`. Use arco pleno, alvenaria mista, telha canal, vãos pequenos e mobiliário compatível com o período, respeitando as especificidades de cada região. O Gótico dos packs não é transferível literalmente.
- **Integração:** mantenha a área pisável, colisões, altura de plataformas, âncoras, recortes de atlas, nomes, tamanho das células e posição dos ports/entradas equivalentes. Se alguma dimensão precisar evoluir, adapte os consumidores em conjunto. Toda mudança de layout jogável, progressão ou narrativa fica sujeita ao escopo solicitado pelo dono.
- **Fonte editável:** encontre o gerador dono do PNG por `rg -n 'nome_do_asset|nome_da_pasta' tools scenes scripts`. Edite o gerador correspondente quando existir, regenere o PNG e verifique os consumidores. Use `assets/source/` para matrizes originais quando houver necessidade concreta, sob a organização vigente; o arquivo final deve continuar reproduzível. A pasta `arte_experimental/` é protegida por `AGENTS.md`.
- **Escopo:** não modificar personagens, inimigos, física, entradas, HUD ou áudio como consequência automática de uma reforma de cenário. HUD, efeitos e áudio têm skills próprias; aplique-as quando fizerem parte da solicitação.

## 6. Skills executáveis

### `auditar-e-priorizar`

**Use quando** a solicitação é ampla, o asset parece desatualizado ou a sala ainda é rascunho.

**Entrada:** pasta/sala/família a reformar, versão atual e ativos consumidores.

1. Leia `AGENTS.md`, `CLAUDE.md`, `docs/ART_DIRECTION.md`, a seção relevante de `docs/ASSET_LIST.md` e a parte mais recente de `docs/PROGRESS.md`.
2. Faça inventário por função: piso jogável, parede de fundo, arquitetura, prop, faixa de parallax, foreground, efeito e interface. Identifique os arquivos realmente carregados pelo Godot e os geradores; marque assets antigos ou fora de cena. Verifique `git status` para evitar misturar trabalhos em andamento.
3. Observe a sala em 1× e 3× e escolha de uma a três referências locais que ensinem algo pertinente. Registre três decisões: o que chama atenção na referência, qual princípio aproveitar e como ele será original na sala atual.
4. Escolha o lote pelo impacto e dependências. Um piso comum pode exigir revisão de várias cenas; uma janela decorativa pode ser isolada. Se nenhuma mudança concreta melhora a cena, preserve a peça.

**Saída:** lista curta por asset/família com função, problemas observáveis, referências, regra estética abstraída, contexto da adaptação, gerador, impacto e ordem sugerida. Quando o pedido autorizar execução, use essa lista como entrada para a próxima skill e prossiga.

### `reformar-alvenaria`

**Use quando** a pedra, muro, piso, coluna, escadaria ou ruína estiver repetitivo ou plano.

**Inspiração:** `stony_tiles/` para conectividade e faces de pedras; castelos Ansimuz para hierarquia superfície/fundo e profundidade de vãos.

**Alvos:** `environment/tilesets/`, `environment/architecture/`, `cais_jogavel/`, P02–P04, `vale_v/`, `catacumbas_a06/`, `ocrida_o01/`.

- Levante o módulo real, direção de luz, função física e tipo de material. Separe juntas, face superior, face vertical, recessos e cantos.
- Crie um padrão original de blocos com dimensões variadas dentro do módulo do jogo. Para cantaria portuária use blocos trabalhados e desgaste salino; para ruína, quebras assimétricas e vegetação em juntas; para catacumba, pedras úmidas escuras; para Ócrida, fiadas de pedra alternadas com tijolo conforme a pesquisa local.
- Em elementos repetíveis, use cantos, terminações e duas ou três variantes discretas quando a repetição aparecer no enquadramento. Evite material uniforme com remendo periódico de alto contraste. A textura do interior deve ser mais calma que a superfície de apoio.
- Renderize uma prancha com encaixes lado a lado, rampas/esquinas e um exemplo dentro da sala. Teste repetição horizontal/vertical conforme o uso, áreas transparentes e encaixe da borda de colisão.

**Saída:** PNGs próprios, gerador atualizado, prova de encaixe e comparação no mapa.

### `reformar-parallax`

**Use quando** um fundo parece chapado, pequeno, excessivamente geométrico ou compete com a ação jogável.

**Inspiração:** cidade noturna Ansimuz para ritmos de fachada e luzes, Woods/Forest Pass para silhuetas sobrepostas, Mountains para volume das serras.

**Alvos:** `assets/backgrounds/`, fundos de `cais_jogavel/`, `vale_v/`, `montanha_m/`, `povoado_h/`, `ocrida_o02/` e outros fundos referenciados.

- Determine horizonte, horário e localização (mar de Dirráquio, vale, serra da Candávia, lago de Ócrida). Desenhe uma composição própria com massas grandes e intervalos de respiro; não reutilize o horizonte do pack.
- Separe planos por distância e função. L1 céu, L2 horizonte, L3 paisagem, L4 arquitetura/vegetação distante, L5 jogável, L6 primeiro plano. Use os fatores existentes da sala ou, como referência inicial, 0,05 / 0,25 / 0,50 / 0,70 / 1,00 / 1,15 da direção de arte. Ajuste ao contexto e mantenha a continuidade em transições.
- Contraste e complexidade aumentam na aproximação. Use poucas faces de luz em serras distantes; silhuetas assimétricas em árvores; pequenas aberturas quentes em cidade. Evite faixas de repetição claramente perceptíveis ou detalhes pequenos que cintilem ao scroll.
- Teste costuras em X e cobertura vertical durante a câmera da sala. A composição deve continuar legível em vistas oeste, leste e nas alturas jogáveis.

**Saída:** camadas originais separadas, configuração de parallax compatível, prévia empilhada e capturas de várias posições da câmera.

### `reformar-vegetacao-terreno`

**Use quando** o caminho, floresta, encosta, rocha, árvores ou vegetação são visualmente repetitivos.

**Inspiração:** Woods para espaço negativo e raízes, Mountains para estratos e inclinações, Forest Pass para silhuetas econômicas.

**Alvos:** `environment/vale_v/`, `montanha_m/`, `vegetation/`, `povoado_h/` e piso natural das salas.

- Divida o terreno em estrato de contato legível, borda irregular e núcleo menos contrastado. Distinga solo pisado, rocha, musgo, raiz e margem úmida. Preserve a altura e o perfil físico original das inclinações e bordas (incluindo pontes e plataformas).
- Modele árvores próprias pela espécie e local: troncos ramificados e assimétricos de carvalho/oliveira, forma esguia de cipreste, pinheiros da Candávia, mato ralo em rocha alta. Varie copa, altura, ramificação e luminosidade; repita o princípio, não uma forma específica do pack.
- Agrupe capim e ervas junto a raízes, fissuras e contra pedras. Use áreas de descanso visual entre clusters. Evite distribuir folhas, rachaduras e pedrinhas homogeneamente por toda a tela.
- Prepare peças conectáveis (plano, encosta e canto) e versões de árvores para cada plano quando necessário. Mockup com as dimensões do cenário e sprites existentes como régua; valide travessia se a arte estiver sobre plataformas.

**Saída:** kit de terreno e vegetação coerente com bioma, variantes e revisão em trechos jogáveis.

### `reformar-arquitetura-liturgica`

**Use quando** um edifício, templo, oratório, arco, janela, mural, mosaico ou interior for visualmente simplificado.

**Inspiração:** Church Pack para foco litúrgico, massas de arquitetura e luz; castelos para espessura e recessos; cidade noturna para fachadas hierarquizadas.

**Alvos:** P02–P04, H01–H03, D01–D07, O01–O03, props religiosos e `environment/architecture/`.

- Leia a função histórica e narrativa da sala. Em P02 a madeira de carga e o espaço útil importam; em O01 o arco e a alvenaria mista identificam o portão; em O03 a cúpula, o templon e o programa litúrgico orientam a composição. Nas catacumbas, a arquitetura funerária se revela pela luz e pelo recuo dos nichos.
- Crie arcos, aduelas, bases, capitéis, ombreiras, recessos, vigas e pisos com espessura e material coerentes. Use luz lateral sobre superfícies e sombra de contato entre elementos. O repertório é bizantino/românico de 1064; preserve os arcos plenos, o santuário, o programa iconográfico e demais escolhas da pesquisa local.
- Desenvolva ornamentos e mosaicos próprios, com agrupamentos de pixels que sugiram tesselas e hierarquia por área, reduzindo detalhe à distância. Reserve dourado e marfim para focos relevantes; a arquitetura deve continuar enquadrando ação e percurso.
- Revise a composição como arquitetura real em corte lateral e como espaço jogável: portas, escadas, passagens e objetos interativos devem continuar reconhecíveis. Teste recortes e continuidade em toda a sala.

**Saída:** módulos arquitetônicos originais, assets litúrgicos próprios, montagem da sala e capturas em 1×/3×.

### `reformar-props-em-lote`

**Use quando** caixas, ânforas, barris, sacos, cordas, mobiliário, equipamentos, vegetação pequena ou destroços precisam da mesma elevação de acabamento.

**Inspiração:** decoração de Mountains/Woods para variedade de tamanhos, silhuetas e colocação; castelos/igreja para objetos que interagem com paredes e luz.

**Alvos:** `environment/props/`, `cais_p01/`, `cais_p02/`, `praca_p03/`, `portao_p04/`, `povoado_h/`, `ocrida_o0*/` e props de catacumba.

- Agrupe por material e uso (madeira, cerâmica, ferro, tecido, pedra, plantas, objetos litúrgicos). Identifique o exemplar já aprovado do próprio jogo e os tamanhos/âncoras atuais.
- Desenhe um pequeno conjunto representativo de materiais com silhuetas e desgaste próprios. Repita o tratamento de cor e luz nas variantes de estado: inteiro, gasto, aberto, fechado, quebrado. A forma e os detalhes de cada objeto devem decorrer de seu uso e local (barril de azeite no porto, cesto de grãos rural, lamparina de vidro no templo).
- Para produção em série, reutilize primitivas e rampas do gerador real. Em matrizes ilustradas originais, use separação clara, transparência, altura relativa e recortes estáveis, depois quantize para a paleta local. Confirme que objetos delicados continuam legíveis na dimensão final.
- Gere os PNGs mantendo nomes e pivôs quando possível. Monte a prancha sobre fundo neutro e em escala com a cena; avalie cada variante, colisão se existente e legibilidade do item interativo.

**Saída:** conjunto coerente e reproduzível de props, matriz original ou gerador, prancha de revisão e assets integrados quando autorizados.

### `reformar-luz-e-efeitos`

**Use quando** a sala precisa de mais vida, profundidade ou leitura de clima: água, reflexo, braseiro, vela, estandarte, fumaça, poeira, folhas, névoa e luz.

**Inspiração:** luz concentrada em Old Dark Castle e Church Pack; camadas atmosféricas de Woods e Mountains. As animações e texturas devem ser originais e responder à cena específica.

**Alvos:** `assets/effects/`, folhas ambientais dentro de `environment/`, `scripts/level/flicker_light.gd`, `frame_cycler.gd`, `scripts/environment/animated_prop.gd` e `CanvasModulate` da sala.

- Determine fonte e alcance em relação ao espaço. Desenhe máscara em degraus de alfa para luz e reflexo, núcleo quente e sombra fria quando pertinente. Luz de vela revela apenas a área próxima; neblina mantém o horizonte; água reflete a luz dominante sem brilho uniforme.
- Faça 4–8 poses de animação para efeitos curtos conforme gesto e leitura. Inicie com as cadências do projeto: água 6 FPS, estandarte 8 FPS, fogo 10 FPS, deslocamento lento para névoa/nuvens. Nas velas das catacumbas, mantenha o ciclo e o `flicker_light.gd` existentes, ajustando só o efeito necessário.
- Preserve célula, origem e duração do ciclo dos assets usados. Utilize `FrameCycler` e `metadata/frame_offset` para fases distintas em objetos vizinhos, ou `AnimatedProp` para ciclos individuais. Relacione luminosidade visual e iluminação real sem duplicar o efeito.
- Revise em movimento e com o personagem em diferentes posições; confira costuras, ausência de cintilação excessiva, legibilidade da plataforma e custo de luzes/partículas. Evite que clima comprometa sinais de ameaça ou gatilhos.

**Saída:** folhas de animação, máscaras/texturas originais, parâmetros de FPS e luz, prévia em loop e capturas integradas.

### `reformar-interface-e-feedback`

**Use quando** HUD, barras, ícones de inventário, mapas, indicadores, texto e feedback visual solicitados precisarem de identidade mais coerente.

**Alvos:** `assets/fonts/`, `assets/shaders/`, `scripts/ui/`, `scripts/combat/health_bar.gd` e fluxos de inventário/HUD atuais.

- Derive materialidade de Imago Dei: marfim envelhecido, metal escuro, bordô, ouro discreto. Ornamentação pequena e funcional. O título e a interface dos packs não servem de modelo estrutural.
- Preserve a fonte Imago Pixel e tamanho 8 do projeto. Se faltar glifo, edite `tools/fonts/gen_pixel_font.py`. Ícones próprios devem ser reconhecíveis em tamanho real e ter estado ativo/inativo ou seleção conforme a função.
- Examine interação atual em 640×360, escalonamento inteiro, toque quando aplicável, rótulos e estados de combate. Preserve bindings, vida, inventário e ações do jogador. Use cores e contraste para sinalizar estados sem transformar todo o HUD em foco luminoso.
- Se o pedido incluir `hit_flash.gdshader` ou outro feedback, confirme tempo e intensidade em jogo. Evite reintroduzir flashes prolongados, ruídos visuais ou efeitos que obscureçam inimigos.

**Saída:** elementos originais e consistentes, integração nos controles atuais e revisão funcional nos estados relevantes.

### `reformar-audio-ambiente` (opcional)

**Use apenas em uma solicitação que abranja áudio.** As referências analisadas são imagens, portanto não fornecem exemplos sonoros. A intenção musical e ambiental deve ser derivada do projeto, da região e da situação narrativa.

- Inspecione `assets/audio/music/`, `assets/audio/sfx/`, `tools/audio/gen_music.py`, `tools/audio/gen_sfx.py`, `scripts/core/music_player.gd` e os sons/inventário registrados em `docs/ASSET_LIST.md`.
- Defina textura sonora apropriada ao local (água e madeira do porto, vento e folhagem do vale, vento seco da montanha, gotejamento reverberante de catacumbas). Preserve a faixa musical e a identidade litúrgica quando já definidas.
- Produza sons originais com duração, loops, níveis e sincronização apropriados. Compare em jogo o equilíbrio entre ambiente, música e ações; valide entradas, transições, ausência de clipping e repetições incômodas.

**Saída:** áudio editável/reproduzível, arquivo final no formato da família, integração e teste auditivo.

## 7. Integração e revisão de sala

### `integrar-revisar-sala`

**Use quando** um lote de assets estiver pronto para uso em jogo. É a etapa que confirma a reforma visual em escala real e evita que melhorias individuais prejudiquem a sala.

1. Localize o gerador e consumidor (matriz abaixo). Regenere a saída da família. Para um `.tscn` gerado, faça mudanças de montagem na fonte, não diretamente no arquivo gerado. Verifique alterações de terceiros antes de regenerar qualquer família grande. `gen_prologo_graybox.py` recria todas as salas; não rode indiscriminadamente se o pedido apenas substitui PNGs nas mesmas dimensões ou se há alterações manuais concorrentes.
2. Registre tamanho, alfa, células/frames e rampas usadas. Para tiles que repetem, compare lados vizinhos como seriam montados; para fundos, revise extremos de câmera e continuidade; para props, verifique pontos de apoio; para animações, veja todos os quadros e o loop.
3. Importe os PNGs novos no Godot. Use o projeto real e as vistas de `data/captures/prologo_views.json` para obter comparação de posições equivalentes. Headless confirma carga e testes lógicos, enquanto a captura visual requer renderizador. Não declare resultado visual sem ter examinado a saída.
4. Compare três escalas de leitura: **asset ampliado** (clusters/contornos), **640×360** (silhuetas e ação) e **1920×1080** (nearest 3×, sem borrão). Se a cena ficou mais detalhada e a jogabilidade menos legível, redistribua contraste/detalhe de fundo.
5. Valide colisões e travessia quando a montagem, dimensões ou deslocamentos do terreno mudarem. Verifique que o novo desenho continua apoiado, que as bordas visuais coincidem com o caminho e que as saídas, itens e perigos continuam legíveis.
6. Atualize somente as entradas correspondentes em `docs/ASSET_LIST.md` e `docs/PROGRESS.md`; registre o asset, gerador, sala, diferença estética, testes e limitações observadas. Uma reforma técnica/visual concluída pode ficar em revisão até a avaliação estética do dono. Commits e envios só fazem parte do trabalho quando autorizados pelo pedido.

### Mapa de geradores e consumidores

| Área | Gerador de arte | Montagem/consumo principal |
|---|---|---|
| Fundos e cais legado | `tools/environment/backgrounds.py`, `tools/environment/cais.py` | cena do cais legado, `assets/backgrounds/`, `assets/environment/tilesets/` |
| Cais V3 e props | `tools/sprites/elenco_v3/cais_jogavel.js`, `tools/environment/props_cais_v3.py` | `assets/environment/cais_jogavel/`, `props/cais_v3/`, cais jogável e salas que reutilizam |
| P01–P04 | `cais_p01.js`, `cais_p02.js`, `praca_p03.js`, `portao_p04.js` em `tools/sprites/elenco_v3/` | `arte_p01`…`arte_p04` em `tools/levels/gen_prologo_graybox.py` |
| V01–V04 | `tools/sprites/elenco_v3/vale_v.js` | `arte_v01`…`arte_v04`, kit `environment/vale_v/` |
| M01–M02 | `tools/sprites/elenco_v3/montanha_m.js` | `arte_m01/m02`, `environment/montanha_m/` |
| H01–H03 | `tools/sprites/elenco_v3/povoado_h.js` + kits compartilhados | `arte_h01`…`arte_h03`, `environment/povoado_h/` |
| D01–D07 | `tools/environment/catacumbas_a06.py` | `tools/levels/arte_catacumbas.py`, `environment/catacumbas_a06/` |
| O01–O03 | `tools/sprites/elenco_v3/ocrida_o01.js`, `ocrida_o02.js`, `ocrida_o03.js` | `tools/levels/arte_ocrida.py`, pastas `environment/ocrida_o0*/` |
| Efeitos | gerador da família, `tools/environment/cais.py` para efeitos antigos | `FrameCycler`, `AnimatedProp`, `FlickerLight`, luzes e máscaras da sala |
| Fonte e UI | `tools/fonts/gen_pixel_font.py`, `scripts/ui/`, scripts de combate | HUD, inventário, diálogos e shaders do projeto |
| Áudio | `tools/audio/gen_music.py`, `tools/audio/gen_sfx.py` | `scripts/core/music_player.gd` e consumidores SFX |

### Comandos comprovados no repositório

Execute a partir da raiz do projeto e adapte aos assets selecionados. Cada gerador tem seu próprio contrato; leia seu cabeçalho antes de invocá-lo.

```bash
# Exemplo: regenerar o kit do Vale
node tools/sprites/elenco_v3/vale_v.js

# Exemplo: regenerar o kit das catacumbas e sua prancha
python3 tools/environment/catacumbas_a06.py --folha

# Exemplo: regenerar as salas quando o gerador de montagem foi alterado
python3 tools/levels/gen_prologo_graybox.py

# Importar recursos novos (Godot 4.8 instalado no projeto)
~/.local/bin/godot --headless --path . --editor --import --quit

# Capturas das vistas predefinidas da área alterada (com renderização X11)
~/.local/bin/godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- v01 v02

# Testes relevantes quando a montagem/colisão/travessia mudou
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_travessia_test.gd
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_caminhada_test.gd
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_dungeon_test.gd
~/.local/bin/godot --headless --path . -s res://scripts/debug/movement_test.gd
```

Para revisões apenas cosméticas com nenhuma mudança de montagem ou física, selecione as capturas e verificações de recursos pertinentes. Se a interface ou outra funcionalidade mudar, rode o teste do fluxo correspondente. Em ambiente sem X11, use um renderizador/browser disponível ou informe que a validação visual integrada continua pendente.

## 8. Aceleração com Codex e Claude

| Etapa | Codex | Claude |
|---|---|---|
| Diagnóstico e asset-piloto | Análise visual das capturas e referências; modelagem do brief; geração de matriz original com ImageGen quando fizer sentido | Opus para decisões de arte e composição; leitura das referências e do contexto da sala |
| Produção pixel art | Gerador existente ou matriz original criada por ImageGen e convertida à paleta e dimensões; ajuste determinístico da saída | Código de desenho com primitivas existentes e rampas locais; Opus no primeiro módulo e Sonnet nas variantes conforme `CLAUDE.md` |
| Lotes repetitivos | Automatize inventário, máscaras, recortes de matrizes próprias, quantização, nomes, validação e pranchas | Sonnet para variantes, recolocação de props e ajustes de gerador a partir de um exemplar aprovado |
| Montagem e QA | Edite fonte geradora, regenere, compare capturas e execute testes da área | Mesma revisão contextual, testes do Godot e registro das decisões |

**Escolha o método pelo asset.** Tiles, paredes repetíveis, bordas, módulos de arquitetura e efeitos exigem encaixe determinístico, geralmente adequado ao gerador de pixel art. Props complexos, árvores isoladas, relevos e ornamentos podem se beneficiar de uma matriz ilustrada original, desde que o pipeline leve a peça ao pixel final, à paleta e às dimensões reais. Use a skill `imagegen` quando a ferramenta estiver disponível e trouxer benefício. Claude pode executar a mesma especificação com os geradores Python/JS existentes sem depender de geração de imagens.

### Brief reutilizável para uma peça nova

Preencha apenas os campos relevantes, com os dados obtidos do projeto.

```text
Asset e localização: [arquivo e sala/bioma]
Função: [piso, parede, parallax, decoração, interativo, efeito]
Contexto: [época 1064, região, material, uso e condição]
Princípio estético observado: [observação abstrata de luz, textura, profundidade ou silhueta]
Adaptação original: [como criar uma solução própria, adequada à função e à sala]
Escala e dados técnicos: [dimensões, pivô, camada, pixel interno, repetição, frames/FPS]
Paleta: [rampas já existentes no gerador da área]
Restrições de continuidade: [geometria, entradas, colisão, contraste, iluminação]
Resultado esperado: [PNG/folha original, fonte editável, prova em contexto]
Critérios visuais: [três características verificáveis no zoom 1× e na sala]
```

Para ImageGen, transforme esse brief em uma descrição visual **original**, dando preferência à imagem do asset/cenário do próprio Imago Dei como referência de continuidade. Descreva os princípios abstraídos dos packs em palavras, em vez de pedir uma versão do próprio tile de referência. Uma matriz produzida para o jogo continua sujeita à verificação de forma, recorte, transparência, paleta e integração. Em código, reaproveite `tools/lib/draw.py`, `tools/lib/sprite.py` ou as primitivas/rampas dos geradores JS da família conforme o caso.

### Fluxo recomendado para reformas amplas

1. Audite e agrupe assets por material e família compartilhada.
2. Defina um módulo representativo (um piso, uma parede, uma árvore, um prop) e compare-o no próprio cenário. Use a comparação como critério de qualidade do lote.
3. Reaproveite o tratamento original aprovado ou já coerente nas variantes. Diferencie detalhes decorrentes do local; o acabamento comum não justifica uma identidade visual homogênea em todas as regiões.
4. Integre e capture a sala em 1×/3×, corrija os problemas observados. Depois expanda para os demais consumidores do mesmo kit.
5. Registre e entregue o lote concluído com fontes reproduzíveis e resultados de validação. Quando o dono solicitar uma revisão mais ampla de uma identidade, ajuste o piloto antes de propagar a direção para dezenas de peças.

## 9. Critério final de qualidade

Uma peça reformada deve parecer produzida originalmente para Imago Dei, com material, uso e ambiente inteligíveis em escala real. A referência deve ser reconhecível apenas como uma influência abstrata de técnica ou composição, não como a origem identificável da forma final.

Antes de concluir, confirme:

- A identidade medieval/bizantina da região e o horário da sala são respeitados.
- O asset resolve o problema visual observado e seu volume resulta de iluminação, materiais e clusters coerentes.
- A leitura dos personagens, superfícies de apoio, entradas e elementos interativos permanece clara.
- Os PNGs, tiles e folhas têm dimensões, pivôs, alfa, costuras e paleta adequados ao consumidor real.
- A edição está reproduzível a partir de fonte própria do projeto e a versão integrada foi examinada.
- A documentação registra o que foi reformado, onde, quais referências inspiraram o princípio e quais verificações foram feitas.

O objetivo é uma linguagem artística consistente ao longo de toda a Via Egnatia, com personalidade visual própria e diversidade regional. O contexto de cada asset decide como a influência estética se manifesta.
