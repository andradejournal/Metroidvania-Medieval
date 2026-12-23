# Fundos que faltam gerar (pedido para o Codex)

Em 2026-12-23 `assets/backgrounds/` passou a guardar só os fundos novos de parallax (pranchas do ChatGPT), em
subpastas por região: `porto/`, `vale/`, `montanha/`, `povoado/` e `ocrida/`. Os cinco fundos antigos que
ficavam na raiz desta pasta foram para `assets/assets_antigos/backgrounds/`. Essa pasta tem `.gdignore`, então
o Godot não os enxerga mais e **quatro cenas abrem sem fundo** (com erro "Resource file not found" no log) até que cada arquivo abaixo seja gerado de novo,
**no mesmo caminho e com o mesmo nome**. Assim as cenas voltam a funcionar sem nenhuma edição.

Use os antigos em `assets/assets_antigos/backgrounds/` como referência de enquadramento e tamanho, não de estilo.

## O que gerar

| Arquivo a gerar | Tamanho (px) | Usado por | Papel na cena |
|---|---|---|---|
| `assets/backgrounds/cais_provisorio.png` | 640x360, opaco | `scenes/test/teste_hp.tscn`, `scenes/environments/cais_provisorio.tscn`, `scenes/environments/cais_provisorio_jogavel.tscn` | Fundo estático do cais, tela inteira. `Sprite2D` com `centered = false` em (0, 0). Na `cais_provisorio_jogavel` ele se repete lado a lado (x = 0 e x = 640) |
| `assets/backgrounds/l1_ceu_mar.png` | 544x270, opaco | `scenes/environments/castrum_sancti_michaelis.tscn` | L1 céu, mar distante e sol. `Parallax2D` com `scroll_scale` 0.05, sprite em (-8, 0) |
| `assets/backgrounds/l2_horizonte.png` | 640x270, transparente acima da linha 138 | idem | L2 horizonte (ilhas, montes, barcos). `scroll_scale` 0.15, sprite em (-8, 0) |
| `assets/backgrounds/l3_paisagem.png` | 832x270, transparente acima da linha 96 | idem | L3 paisagem distante (promontório, cidade, aqueduto, colinas). `scroll_scale` 0.35, sprite em (-8, 0) |
| `assets/backgrounds/l3_nevoa.png` | 832x30, alfa até ~70 (27%) | idem | Faixa de névoa marítima sobre a L3, sprite em (-8, 198) |

## Regras

- **`cais_provisorio.png` é a prioridade.** As cenas que o usam estão em uso: `teste_hp.tscn` é a cena de teste
  de HP e `cais_provisorio.tscn` é o visualizador do elenco. O chão fica em y = 288 (pés dos personagens),
  então o piso do cais precisa aparecer da linha 288 para baixo. Use as cores do cais V3
  (`tools/sprites/elenco_v3/`, as rampas que o `cais_jogavel.js` usa) e veja `assets/backgrounds/porto/ceu_mar.png`
  para o céu e o mar atuais.
- **As camadas `l1`–`l3` são do Castrum Sancti Michaelis** (Cais Imperial v1, posto de lado até ser refeito).
  Elas ainda estão na escala antiga de 480x270. Só gere essas se o Castrum voltar a ser usado; ao refazê-lo,
  a altura passa a ser 360 e as larguras seguem a fórmula de `tools/environment/backgrounds.py`
  (`largura = 960 * scroll + 480`, mais margens).
- **Não rode `tools/environment/backgrounds.py`** esperando a arte nova: ele regrava as quatro camadas antigas
  do Castrum neste mesmo caminho.
- Pixel art em 1:1, sem antialiasing nem filtro. Siga `contexto/arte/ART_DIRECTION.md`.
- Depois de gerar, abra o projeto no Godot (ou rode `godot --headless --path . --import`) para criar os
  `.import`, e confira com `scripts/debug/capture_hp.gd` (teste_hp), `scripts/debug/capture_sectors.gd` (cais_provisorio) ou abrindo
  cada cena no editor.
- Quando um arquivo for entregue, risque a linha dele aqui. Quando todos estiverem prontos, apague este arquivo.
