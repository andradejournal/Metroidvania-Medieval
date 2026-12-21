# Niketas: notas das versões

## v00_base_oficial (2026-12-21)
- Cópia do sprite oficial atual (v2, RASCUNHO) como ponto de partida: niketas_idle.png (sheet, 8 frames a 8 FPS, 44 px).
- Origem: `assets/`, gerado por `tools/sprites/`. Esta cópia é só para comparação; não edite.
- Veredito: referência. Próximas versões entram como `v01_<ideia>`.

## v01_alta_fidelidade (2026-12-21) — testando
- Ferramenta: `v01_alta_fidelidade/gerar.py` (Python + Pillow), gerado pelo Claude Sonnet 5.5.
  Não é desenho à mão: formas em volume (cápsulas, elipses, seções) sombreadas por uma luz
  a oeste e quantizadas nas rampas oficiais. A fonte é editável, mas o teto continua sendo procedural.
- Saídas: `niketas_v01_idle.png` (8 frames de 80x76), `_idle_f0.png`, `_preview_x8.png`, `_sheet_x3.png`.
- O que mudou em relação ao v00: ~64 px de altura (v00: 44), proporção de ~7 cabeças e rosto com olho e nasal,
  lamelas e malha em volume, ombreiras e pteruges de couro com bordas douradas, cruz peitoral,
  escudo em cúpula, braço e espada com guarda e pomo, manto maior com barra dourada e crina do elmo que balança.
- Diverge da direção oficial: altura e resolução maiores que as 44 px da tabela. A paleta é a oficial (nenhuma cor nova).
- Animação: idle de 8 frames só com respiração (1 px), ondulação do manto e crina. Sem antecipação nem peso.
- Pontos fracos conhecidos:
  - o rosto ainda é pequeno e pouco legível;
  - a lamela parece tijolo, não placas sobrepostas;
  - os braços são bonecos de cápsula, sem anatomia;
  - o escudo esconde boa parte do tronco.
- Próximo passo sugerido: retocar a mão no Aseprite a partir de `niketas_v01_idle_f0.png`
  (rosto, lamelas, mãos) e só então animar. Veredito: **testando**.

## v02_referencia_chatgpt (2026-12-21) — testando
- Fonte: pranchas do ChatGPT em `arte_experimental/referencias/castrum_chatgpt/01_Niketas/`
  (perfil olhando à direita, `01_Niketas_03_olha_direita.png`). Processado pelo Claude Opus 5.5.
- A prancha não tem grade de pixel real (é ilustração com cara de pixel art), então não há
  "resolução nativa" para recuperar.
- `gerar.py`: conversão automática. Remove o fundo índigo, reduz por média de área até 96 e 128 px
  e quantiza em duas paletas: `oficial` (só cores de `tools/lib/palette.py`) e `livre` (32 cores
  tiradas da referência). Limpa pixels órfãos. Saída: `niketas_v02_{96,128}px_{oficial,livre}.png`
  e `niketas_v02_comparacao_x3.png`.
- `desenhar.py` + `niketas_v02_mao.txt`: tentativa desenhada à mão em ASCII, com 64 px e paleta oficial.
  O dono achou o resultado reduzido demais; fica só como registro.
- Diverge da direção oficial: 96–128 px de altura (oficial: 44), na versão `livre` cores fora da paleta,
  sem escudo nem spathion (o perfil da referência não os mostra), pose parada sem animação.
  Num viewport de 480x270, 128 px ocupam quase metade da altura da tela.
- Pontos fracos: rosto pouco legível, ruído de redução no manto e na lamela, falta contorno (selout).
- Veredito: **testando**. O 128px_livre é o mais fiel à referência.

## v03_escala_640x360 (2026-12-21) — testando
- Ideia: escala inspirada no Blasphemous 2. Tela interna de 640x360 (hoje é 480x270) e personagem
  com ~70 px, cerca de 1/5 da altura da tela. Processado pelo Claude Opus 5.5.
- Fonte: a mesma prancha do v02 (`01_Niketas_03_olha_direita.png`).
- `gerar.py`: paleta própria de 40 cores tirada da referência; redução até 70 px por **média** (borrada)
  e por **moda** (cor mais frequente de cada bloco, mais nítida); selout com contraluz à esquerda.
  Saída: `niketas_v03_{media,moda,moda_bruta}.png` e `niketas_v03_comparacao_x6.png`.
  Conclusão: mesmo a moda deixa o rosto e as mãos como ruído, então a redução serve só de guia.
- `desenhar.py` + `niketas_v03_mao.txt`: versão redesenhada em clusters limpos (ASCII, 70 px),
  com 31 cores próprias e selout. É a principal: `niketas_v03.png` e `niketas_v03_preview_x8.png`.
- `maquete.py`: `maquete_atual_vs_proposta.png` compara a tela atual com a proposta.
  `maquete_640x360.png` (e `_x3`) usa o cenário atual ampliado 4/3 só para julgar a escala; o fundo
  fica com pixels desiguais e já traz o Niketas oficial antigo.
- Diverge da direção oficial: resolução da tela, altura (70 px; oficial: 44), paleta própria fora
  de `tools/lib/palette.py`, sem escudo nem spathion, pose parada sem animação.
- Pontos fracos: pose dura, rosto ainda simples, malha do elmo pouco legível, mão grande demais,
  pernas sem volume. Animar nesse nível de detalhe é o gargalo.
- Veredito: **testando**.

## v04_elenco_v2 (2026-12-21) — descartado (substituído pela v05_elenco_v3)
- Fonte: pacote "Castrum Elenco V2" do ChatGPT, guardado inteiro em
  `arte_experimental/referencias/castrum_elenco_v2/`. Copiado pelo Claude Opus 5.5 sem alterar pixels.
- Pixel art nativa, desenhada por código (`Fonte/*.js`: polígonos, linhas e passada de contorno numa
  paleta própria de 26 cores). Não é ilustração reduzida.
- Arquivos: `Niketas_equipado_D/E.png` e `Niketas_livre_D/E.png`, células de 96x80, pés na linha 79,
  origem em (48, 80). D olha para a direita e E para a esquerda. "Livre" tira o objeto das mãos.
- Altura visível: 70 px. Objeto: Spathion e escudo com cristograma.
- Validado no Godot 4.8 com o projeto de teste do pacote (`verificar.gd`: 40 texturas OK).
- Diverge da direção oficial: tela de 640x360 (oficial: 480x270), ~62–77 px de altura (oficial: 38–50),
  paleta própria fora de `tools/lib/palette.py`. Poses estáticas, sem animação.
- Veredito: **descartado**. O dono pediu a promoção e o pacote V3 chegou antes dela; promoveu-se o V3.

## v05_elenco_v3 (2026-12-21) — promovido
- Fonte: pacote "Castrum Elenco V3" do ChatGPT, guardado inteiro em
  `arte_experimental/referencias/castrum_elenco_v3/`. Copiado pelo Claude Opus 5.5 sem alterar pixels.
- Diferença para o V2: parte de ilustrações em alta resolução (`Fonte/Matrizes/A,B,C.png`) reduzidas
  por amostragem ponderada, com limite de cores, contorno e retoque na grade (`Fonte/raster.js`).
  Tem mais volume, anatomia e cores (até ~50 por sprite) e silhuetas mais distintas.
- Mesmo formato do V2: `Niketas_equipado_D/E.png` e `Niketas_livre_D/E.png`, células 96x80, pés na linha 79,
  origem em (48, 80). Os perfis E são espelhados, com a empunhadura invertida.
- Diverge da direção oficial antiga: tela de 640x360, ~62–77 px de altura, paleta própria. Poses estáticas.
- Veredito: **promovido** para `assets/` a pedido do dono (2026-12-21).
