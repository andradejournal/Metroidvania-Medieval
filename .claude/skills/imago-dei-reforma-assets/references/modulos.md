# Módulos de reforma

Cada módulo é uma receita. Leia só os que o pedido usa. Todos obedecem à regra central e ao contrato do `SKILL.md`.

## `auditar-e-priorizar`

**Use quando** a solicitação é ampla, o asset parece desatualizado ou a sala ainda é rascunho.

**Entrada:** pasta/sala/família a reformar, versão atual e ativos consumidores.

1. Leia `AGENTS.md`, `CLAUDE.md`, `contexto/arte/ART_DIRECTION.md`, a seção relevante de `contexto/projeto/ASSET_LIST.md` e a parte mais recente de `contexto/projeto/PROGRESS.md`.
2. Faça inventário por função: piso jogável, parede de fundo, arquitetura, prop, faixa de parallax, foreground, efeito e interface. Identifique os arquivos realmente carregados pelo Godot e os geradores; marque assets antigos ou fora de cena. Verifique `git status` para evitar misturar trabalhos em andamento.
3. Observe a sala em 1× e 3× e escolha de uma a três referências locais que ensinem algo pertinente. Registre três decisões: o que chama atenção na referência, qual princípio aproveitar e como ele será original na sala atual.
4. Escolha o lote pelo impacto e dependências. Um piso comum pode exigir revisão de várias cenas; uma janela decorativa pode ser isolada. Se nenhuma mudança concreta melhora a cena, preserve a peça.

**Saída:** lista curta por asset/família com função, problemas observáveis, referências, regra estética abstraída, contexto da adaptação, gerador, impacto e ordem sugerida. Quando o pedido autorizar execução, use essa lista como entrada para a próxima skill e prossiga.

## `reformar-alvenaria`

**Use quando** a pedra, muro, piso, coluna, escadaria ou ruína estiver repetitivo ou plano.

**Inspiração:** `stony_tiles/` para conectividade e faces de pedras; castelos Ansimuz para hierarquia superfície/fundo e profundidade de vãos.

**Alvos:** `environment/tilesets/`, `environment/architecture/`, `cais_jogavel/`, P02–P04, `vale_v/`, `catacumbas_a06/`, `ocrida_o01/`.

- Levante o módulo real, direção de luz, função física e tipo de material. Separe juntas, face superior, face vertical, recessos e cantos.
- Crie um padrão original de blocos com dimensões variadas dentro do módulo do jogo. Para cantaria portuária use blocos trabalhados e desgaste salino; para ruína, quebras assimétricas e vegetação em juntas; para catacumba, pedras úmidas escuras; para Ócrida, fiadas de pedra alternadas com tijolo conforme a pesquisa local.
- Em elementos repetíveis, use cantos, terminações e duas ou três variantes discretas quando a repetição aparecer no enquadramento. Evite material uniforme com remendo periódico de alto contraste. A textura do interior deve ser mais calma que a superfície de apoio.
- Renderize uma prancha com encaixes lado a lado, rampas/esquinas e um exemplo dentro da sala. Teste repetição horizontal/vertical conforme o uso, áreas transparentes e encaixe da borda de colisão.

**Saída:** PNGs próprios, gerador atualizado, prova de encaixe e comparação no mapa.

## `reformar-parallax`

**Use quando** um fundo parece chapado, pequeno, excessivamente geométrico ou compete com a ação jogável.

**Inspiração:** cidade noturna Ansimuz para ritmos de fachada e luzes, Woods/Forest Pass para silhuetas sobrepostas, Mountains para volume das serras.

**Alvos:** `assets/backgrounds/`, fundos de `cais_jogavel/`, `vale_v/`, `montanha_m/`, `povoado_h/`, `ocrida_o02/` e outros fundos referenciados.

- Determine horizonte, horário e localização (mar de Dirráquio, vale, serra da Candávia, lago de Ócrida). Desenhe uma composição própria com massas grandes e intervalos de respiro; não reutilize o horizonte do pack.
- Separe planos por distância e função. L1 céu, L2 horizonte, L3 paisagem, L4 arquitetura/vegetação distante, L5 jogável, L6 primeiro plano. Use os fatores existentes da sala ou, como referência inicial, 0,05 / 0,25 / 0,50 / 0,70 / 1,00 / 1,15 da direção de arte. Ajuste ao contexto e mantenha a continuidade em transições.
- Contraste e complexidade aumentam na aproximação. Use poucas faces de luz em serras distantes; silhuetas assimétricas em árvores; pequenas aberturas quentes em cidade. Evite faixas de repetição claramente perceptíveis ou detalhes pequenos que cintilem ao scroll.
- Teste costuras em X e cobertura vertical durante a câmera da sala. A composição deve continuar legível em vistas oeste, leste e nas alturas jogáveis.

**Saída:** camadas originais separadas, configuração de parallax compatível, prévia empilhada e capturas de várias posições da câmera.

## `reformar-vegetacao-terreno`

**Use quando** o caminho, floresta, encosta, rocha, árvores ou vegetação são visualmente repetitivos.

**Inspiração:** Woods para espaço negativo e raízes, Mountains para estratos e inclinações, Forest Pass para silhuetas econômicas.

**Alvos:** `environment/vale_v/`, `montanha_m/`, `vegetation/`, `povoado_h/` e piso natural das salas.

- Divida o terreno em estrato de contato legível, borda irregular e núcleo menos contrastado. Distinga solo pisado, rocha, musgo, raiz e margem úmida. Preserve a altura e o perfil físico original das inclinações e bordas (incluindo pontes e plataformas).
- Modele árvores próprias pela espécie e local: troncos ramificados e assimétricos de carvalho/oliveira, forma esguia de cipreste, pinheiros da Candávia, mato ralo em rocha alta. Varie copa, altura, ramificação e luminosidade; repita o princípio, não uma forma específica do pack.
- Agrupe capim e ervas junto a raízes, fissuras e contra pedras. Use áreas de descanso visual entre clusters. Evite distribuir folhas, rachaduras e pedrinhas homogeneamente por toda a tela.
- Prepare peças conectáveis (plano, encosta e canto) e versões de árvores para cada plano quando necessário. Mockup com as dimensões do cenário e sprites existentes como régua; valide travessia se a arte estiver sobre plataformas.

**Saída:** kit de terreno e vegetação coerente com bioma, variantes e revisão em trechos jogáveis.

## `reformar-arquitetura-liturgica`

**Use quando** um edifício, templo, oratório, arco, janela, mural, mosaico ou interior for visualmente simplificado.

**Inspiração:** Church Pack para foco litúrgico, massas de arquitetura e luz; castelos para espessura e recessos; cidade noturna para fachadas hierarquizadas.

**Alvos:** P02–P04, H01–H03, D01–D07, O01–O03, props religiosos e `environment/architecture/`.

- Leia a função histórica e narrativa da sala. Em P02 a madeira de carga e o espaço útil importam; em O01 o arco e a alvenaria mista identificam o portão; em O03 a cúpula, o templon e o programa litúrgico orientam a composição. Nas catacumbas, a arquitetura funerária se revela pela luz e pelo recuo dos nichos.
- Crie arcos, aduelas, bases, capitéis, ombreiras, recessos, vigas e pisos com espessura e material coerentes. Use luz lateral sobre superfícies e sombra de contato entre elementos. O repertório é bizantino/românico de 1064; preserve os arcos plenos, o santuário, o programa iconográfico e demais escolhas da pesquisa local.
- Desenvolva ornamentos e mosaicos próprios, com agrupamentos de pixels que sugiram tesselas e hierarquia por área, reduzindo detalhe à distância. Reserve dourado e marfim para focos relevantes; a arquitetura deve continuar enquadrando ação e percurso.
- Revise a composição como arquitetura real em corte lateral e como espaço jogável: portas, escadas, passagens e objetos interativos devem continuar reconhecíveis. Teste recortes e continuidade em toda a sala.

**Saída:** módulos arquitetônicos originais, assets litúrgicos próprios, montagem da sala e capturas em 1×/3×.

## `reformar-props-em-lote`

**Use quando** caixas, ânforas, barris, sacos, cordas, mobiliário, equipamentos, vegetação pequena ou destroços precisam da mesma elevação de acabamento.

**Inspiração:** decoração de Mountains/Woods para variedade de tamanhos, silhuetas e colocação; castelos/igreja para objetos que interagem com paredes e luz.

**Alvos:** `environment/props/`, `cais_p01/`, `cais_p02/`, `praca_p03/`, `portao_p04/`, `povoado_h/`, `ocrida_o0*/` e props de catacumba.

- Agrupe por material e uso (madeira, cerâmica, ferro, tecido, pedra, plantas, objetos litúrgicos). Identifique o exemplar já aprovado do próprio jogo e os tamanhos/âncoras atuais.
- Desenhe um pequeno conjunto representativo de materiais com silhuetas e desgaste próprios. Repita o tratamento de cor e luz nas variantes de estado: inteiro, gasto, aberto, fechado, quebrado. A forma e os detalhes de cada objeto devem decorrer de seu uso e local (barril de azeite no porto, cesto de grãos rural, lamparina de vidro no templo).
- Para produção em série, reutilize primitivas e rampas do gerador real. Em matrizes ilustradas originais, use separação clara, transparência, altura relativa e recortes estáveis, depois quantize para a paleta local. Confirme que objetos delicados continuam legíveis na dimensão final.
- Gere os PNGs mantendo nomes e pivôs quando possível. Monte a prancha sobre fundo neutro e em escala com a cena; avalie cada variante, colisão se existente e legibilidade do item interativo.

**Saída:** conjunto coerente e reproduzível de props, matriz original ou gerador, prancha de revisão e assets integrados quando autorizados.

## `reformar-luz-e-efeitos`

**Use quando** a sala precisa de mais vida, profundidade ou leitura de clima: água, reflexo, braseiro, vela, estandarte, fumaça, poeira, folhas, névoa e luz.

**Inspiração:** luz concentrada em Old Dark Castle e Church Pack; camadas atmosféricas de Woods e Mountains. As animações e texturas devem ser originais e responder à cena específica.

**Alvos:** `assets/effects/`, folhas ambientais dentro de `environment/`, `scripts/level/flicker_light.gd`, `frame_cycler.gd`, `scripts/environment/animated_prop.gd` e `CanvasModulate` da sala.

- Determine fonte e alcance em relação ao espaço. Desenhe máscara em degraus de alfa para luz e reflexo, núcleo quente e sombra fria quando pertinente. Luz de vela revela apenas a área próxima; neblina mantém o horizonte; água reflete a luz dominante sem brilho uniforme.
- Faça 4–8 poses de animação para efeitos curtos conforme gesto e leitura. Inicie com as cadências do projeto: água 6 FPS, estandarte 8 FPS, fogo 10 FPS, deslocamento lento para névoa/nuvens. Nas velas das catacumbas, mantenha o ciclo e o `flicker_light.gd` existentes, ajustando só o efeito necessário.
- Preserve célula, origem e duração do ciclo dos assets usados. Utilize `FrameCycler` e `metadata/frame_offset` para fases distintas em objetos vizinhos, ou `AnimatedProp` para ciclos individuais. Relacione luminosidade visual e iluminação real sem duplicar o efeito.
- Revise em movimento e com o personagem em diferentes posições; confira costuras, ausência de cintilação excessiva, legibilidade da plataforma e custo de luzes/partículas. Evite que clima comprometa sinais de ameaça ou gatilhos.

**Saída:** folhas de animação, máscaras/texturas originais, parâmetros de FPS e luz, prévia em loop e capturas integradas.

## `reformar-interface-e-feedback`

**Use quando** HUD, barras, ícones de inventário, mapas, indicadores, texto e feedback visual solicitados precisarem de identidade mais coerente.

**Alvos:** `assets/fonts/`, `assets/shaders/`, `scripts/ui/`, `scripts/combat/health_bar.gd` e fluxos de inventário/HUD atuais.

- Derive materialidade de Imago Dei: marfim envelhecido, metal escuro, bordô, ouro discreto. Ornamentação pequena e funcional. O título e a interface dos packs não servem de modelo estrutural.
- Preserve a fonte Imago Pixel e tamanho 8 do projeto. Se faltar glifo, edite `tools/fonts/gen_pixel_font.py`. Ícones próprios devem ser reconhecíveis em tamanho real e ter estado ativo/inativo ou seleção conforme a função.
- Examine interação atual em 640×360, escalonamento inteiro, toque quando aplicável, rótulos e estados de combate. Preserve bindings, vida, inventário e ações do jogador. Use cores e contraste para sinalizar estados sem transformar todo o HUD em foco luminoso.
- Se o pedido incluir `hit_flash.gdshader` ou outro feedback, confirme tempo e intensidade em jogo. Evite reintroduzir flashes prolongados, ruídos visuais ou efeitos que obscureçam inimigos.

**Saída:** elementos originais e consistentes, integração nos controles atuais e revisão funcional nos estados relevantes.

## `reformar-audio-ambiente` (opcional)

**Use apenas em uma solicitação que abranja áudio.** As referências analisadas são imagens, portanto não fornecem exemplos sonoros. A intenção musical e ambiental deve ser derivada do projeto, da região e da situação narrativa.

- Inspecione `assets/audio/music/`, `assets/audio/sfx/`, `tools/audio/gen_music.py`, `tools/audio/gen_sfx.py`, `scripts/core/music_player.gd` e os sons/inventário registrados em `contexto/projeto/ASSET_LIST.md`.
- Defina textura sonora apropriada ao local (água e madeira do porto, vento e folhagem do vale, vento seco da montanha, gotejamento reverberante de catacumbas). Preserve a faixa musical e a identidade litúrgica quando já definidas.
- Produza sons originais com duração, loops, níveis e sincronização apropriados. Compare em jogo o equilíbrio entre ambiente, música e ações; valide entradas, transições, ausência de clipping e repetições incômodas.

**Saída:** áudio editável/reproduzível, arquivo final no formato da família, integração e teste auditivo.

