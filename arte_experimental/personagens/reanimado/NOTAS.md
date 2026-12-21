# Reanimado: notas das versões

## v00_base_oficial (2026-12-21)
- Cópia do sprite oficial atual (v2, RASCUNHO) como ponto de partida: reanimated_idle.png (8 frames a 6 FPS, ~40 px) e shield_fallen.png.
- Origem: `assets/`, gerado por `tools/sprites/`. Esta cópia é só para comparação; não edite.
- Veredito: referência. Próximas versões entram como `v01_<ideia>`.

## v01_elenco_v2 (2026-12-21) — descartado (substituído pela v02_elenco_v3)
- Fonte: pacote "Castrum Elenco V2" do ChatGPT, guardado inteiro em
  `arte_experimental/referencias/castrum_elenco_v2/`. Copiado pelo Claude Opus 5.5 sem alterar pixels.
- Pixel art nativa, desenhada por código (`Fonte/*.js`: polígonos, linhas e passada de contorno numa
  paleta própria de 26 cores). Não é ilustração reduzida.
- Arquivos: `Reanimado_equipado_D/E.png` e `Reanimado_livre_D/E.png`, células de 96x80, pés na linha 79,
  origem em (48, 80). D olha para a direita e E para a esquerda. "Livre" tira o objeto das mãos.
- Altura visível: 69 px. Objeto: Espada lascada.
- Validado no Godot 4.8 com o projeto de teste do pacote (`verificar.gd`: 40 texturas OK).
- Diverge da direção oficial: tela de 640x360 (oficial: 480x270), ~62–77 px de altura (oficial: 38–50),
  paleta própria fora de `tools/lib/palette.py`. Poses estáticas, sem animação.
- Veredito: **descartado**. O dono pediu a promoção e o pacote V3 chegou antes dela; promoveu-se o V3.

## v02_elenco_v3 (2026-12-21) — promovido
- Fonte: pacote "Castrum Elenco V3" do ChatGPT, guardado inteiro em
  `arte_experimental/referencias/castrum_elenco_v3/`. Copiado pelo Claude Opus 5.5 sem alterar pixels.
- Diferença para o V2: parte de ilustrações em alta resolução (`Fonte/Matrizes/A,B,C.png`) reduzidas
  por amostragem ponderada, com limite de cores, contorno e retoque na grade (`Fonte/raster.js`).
  Tem mais volume, anatomia e cores (até ~50 por sprite) e silhuetas mais distintas.
- Mesmo formato do V2: `Reanimado_equipado_D/E.png` e `Reanimado_livre_D/E.png`, células 96x80, pés na linha 79,
  origem em (48, 80). Os perfis E são espelhados, com a empunhadura invertida.
- Diverge da direção oficial antiga: tela de 640x360, ~62–77 px de altura, paleta própria. Poses estáticas.
- Veredito: **promovido** para `assets/` a pedido do dono (2026-12-21).
