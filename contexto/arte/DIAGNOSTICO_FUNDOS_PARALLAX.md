# Diagnóstico: bugs visuais nos fundos de parallax do Prólogo

Data: 2026-12-23. Status: **resolvido** em 2026-12-23 (ver "Correção aplicada" no fim). Itens 1 a 3
corrigidos; o item 4 é estético e segue para decisão do dono.
Origem: revisão dos prints `docs/screenshots/toque_p01_cais.png` e `toque_v01_estrada.png`
(22/12), mais uma varredura automática de todas as texturas usadas em nós `Parallax2D` das
cenas `scenes/environments/prologo/*.tscn`.

## Resumo

| # | Defeito | Onde aparece | Gravidade |
|---|---|---|---|
| 1 | Frestas verticais de 1 px, totalmente transparentes, no meio do desenho | P01, M01, M02, H01–H03, O01, O02, V01–V04 | Alta: visível na tela (o céu aparece pela fresta) |
| 2 | Pedaço solto (ilha) cortado na emenda da repetição | V01–V04 (`bosque.png`) | Média: lasca amarela nas duas bordas da tela |
| 3 | Ilhas pequenas soltas na faixa | M01 (`pinhal.png`, `serras.png`), V (`colinas.png`) | Baixa: conferir na tela |
| 4 | Silhueta escura de capim sobre a estrada | V01 (primeiro plano) | Estética, não é bug |

## 1. Frestas verticais de 1 px

**Sintoma.** No P01 um risco laranja atravessa a muralha da cidade ao longe (tela x ≈ 166,
y ≈ 178–198), e as faixas da margem logo abaixo ficam desalinhadas dos dois lados do risco.
O laranja é o céu do pôr do sol (`ceu_mar.png`) aparecendo atrás da muralha.

**Causa direta.** As faixas têm colunas de 1 px com alfa 0 entre colunas opacas, na mesma
altura. Medição: coluna `x` com alfa 0 e as colunas `x-1` e `x+1` opacas nas mesmas linhas.

Frestas com 8 linhas ou mais (as visíveis):

| Textura | Salas | Coluna: linhas transparentes (y inicial–final) |
|---|---|---|
| `assets/environment/cais_p01/muralhas.png` (640x64) | P01 | 40: 8 (46–53) · 166: 18 (31–48) · 313: 9 (32–40) · 432: 21 (36–56) · 465: 19 (28–46) · 570: 23 (41–63) |
| `assets/environment/montanha_m/pinhal.png` (640x170) | M01 | 42: 21 · 279: 9 · 347: 10 · 355: 23 · 357: 22 · 399: 21 · 465: 22 · 468: 21 · 525: 8 |
| `assets/environment/montanha_m/serras.png` (640x300) | M01, M02 | 205: 9 · 280: 11 · 295: 6 (159–212, salteado) · 511: 4 (151–209, salteado) · 582: 11 · 583: 7 |
| `assets/environment/povoado_h/casario_rural.png` (640x144) | H01–H03 | 166: 16 (108–123) · 624: 8 (124–131) |
| `assets/environment/ocrida_o01/casario_o01.png` (640x220) | O01, O02 | 320: 13 (128–140) |
| `assets/environment/vale_v/bosque.png` (640x150) | V01–V04 | 248: 21 (129–149) |

Há também frestas curtas (3 a 6 linhas) em `muralhas.png` (29, 35, 66, 174, 276, 303, 330,
384, 408, 489, 568, 612), `casario_rural.png` (6, 154, 256, 317, 386), `casario_o01.png`
(181, 353, 495, 506, 623), `serras.png` (46, 69, 151, 181, 245, 310, 364, 383, 455, 501, 504,
520) e `colinas.png` (11, 219, 617).

Sem frestas: `fundo_ocrida.png`, `fundo_montanha.png`, `nevoa.png`, `paredao.png`,
`ceu_mar.png`, `fundo_vale.png`.

**Causa provável.** O defeito aparece em quase todas as faixas que saem do mesmo pipeline
(`tools/sprites/atlas_chatgpt/fundos_chatgpt.py`, promovidas com `--promove`). Ou seja, não é
erro de desenho de uma peça só. Suspeitas, ainda **não confirmadas**:
- a classificação de profundidade (`mapa` / `prof_*`) joga para o nível 0 (céu, transparente)
  uma coluna clara do original, como uma linha divisória ou uma borda iluminada da prancha do
  ChatGPT;
- `sem_hastes` ou `desoculta` alteram o perfil coluna a coluna e deixam um "vale" de 1 px;
- a junção de recortes em `junta` mistura um lado transparente com outro opaco
  (`mistura` com `seco`).

**Correção proposta.**
1. Achar a etapa que abre a fresta: gerar uma faixa (ex.: `fundos_chatgpt.py p`) e comparar o
   alfa da coluna 166 da muralha antes e depois de cada etapa.
2. Corrigir na origem. Como rede de segurança, acrescentar uma passada final em `grava`, antes
   de `quantiza`: toda coluna com alfa 0 entre duas opacas nas mesmas linhas recebe a cor de
   uma vizinha (sem mistura, para não criar cor fora da paleta da faixa).
3. Regenerar, rodar `--promove` e repetir a varredura (critério: nenhuma fresta com 3 linhas
   ou mais).

## 2. Pedaço solto na emenda (`bosque.png`)

**Sintoma.** No V01 aparece uma lasca amarela de cerca de 9 px na borda esquerda da tela e
outra de cerca de 4 px na direita, em y ≈ 243–248 (com a câmera deslocada ~24 px para cima no
quadro de 384).

**Causa.** Em `vale_v/bosque.png` há um bloco amarelo de ~13x6 px, solto no céu
(y ≈ 76–82), partido ao meio entre a coluna 0 (ilha de 55 px) e a coluna 639 (ilha de 20 px).
Como o `Parallax2D` repete a cada 640 px, as duas metades se juntam na emenda e formam um
objeto flutuando. `sem_ilhas` não o apagou, porque ou roda antes de `ladrilho` (quando o bloco
ainda estava ligado a alguma coisa) ou não roda nessa camada.

**Correção proposta.** Rodar `sem_ilhas` **depois** de `ladrilho`, tratando a faixa como
circular (a coluna 639 vizinha da 0) para não apagar o que de fato se liga do outro lado da
emenda.

## 3. Ilhas pequenas (conferir)

A varredura achou pedaços desligados do resto:
- `montanha_m/pinhal.png`: (29,70) 17 px, (34,149) 42 px, (490,38) 12 px, (545,149) 21 px e
  três de 3 px;
- `montanha_m/serras.png`: (296,159) 4 px, (315,158) 9 px, (322,164) 3 px;
- `vale_v/colinas.png`: (66,79) 7 px, (74,76) 21 px, (84,74) 33 px, (110,74) 36 px.

Parte delas pode ser proposital (galho, telhado distante, pássaro). Conferir na tela antes de
apagar. Com a correção do item 2, as que estão no céu somem sozinhas.

## 4. Primeiro plano escuro no V01 (estético)

A silhueta escura de capim na parte de baixo da tela (x ≈ 250–330) fica pesada sobre a estrada
e a terra lisa. Não é bug: decidir com o dono se fica, clareia ou sai.

## Como reproduzir a varredura

Para cada `Sprite2D` filho de `Parallax2D` nas cenas do Prólogo, abra a textura em RGBA e:
- **frestas:** para cada coluna `x`, conte as linhas `y` com `A[x,y] = 0` e
  `A[x-1,y] > 0` e `A[x+1,y] > 0`; 3 linhas ou mais é fresta;
- **ilhas:** componentes conexos (4 vizinhos) de pixels opacos com menos de 200 px.

## Depois de corrigir

- `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd` e olhar
  `docs/screenshots/*_x3.png` de P01, V01, M01, H01 e O01;
- `scripts/debug/capture_salas_inteiras.gd` para as pranchas por área;
- atualizar `PROGRESS.md`, `ASSET_LIST.md` e o status deste documento.

## Correção aplicada (2026-12-23)

Em `tools/sprites/atlas_chatgpt/fundos_chatgpt.py`, na função `grava`, **depois** da quantização (a correção só copia
cores que já estão na paleta da faixa) e só para as camadas com silhueta (céu e mar opacos não passam por aqui):

1. `sem_frestas`: pixel transparente com as colunas vizinhas opacas na mesma linha recebe a cor da vizinha da
   esquerda. Circular em x, como o `Parallax2D`.
2. `sem_vaos`, em duas passadas: tapa (a) todo vão transparente que não se liga à linha de cima por vizinhos
   transparentes e (b) a fenda de até 6 px que desce até a linha de baixo. Cada trecho recebe metade da cor de cada
   vizinha. A segunda passada fecha o pé de uma fenda larga cujo meio a primeira tapou.
3. `sem_ilhas_circular`: apaga o que não se liga à linha de baixo, com a coluna 639 vizinha da 0 (o bloco amarelo
   do `bosque` sumiu; o que atravessa a emenda e chega ao chão fica).

A causa de origem não foi mexida: os recortes por coluna (`perfil`, `limpa`, `camada`) às vezes tratam uma coluna
clara da prancha como céu. A rede de segurança no fim cobre todos os casos medidos.

**Resultado** (pixels tapados / apagados): `muralhas` 187/0, `serras` 577/15, `pinhal` ~2200/32, `colinas` 114/97,
`bosque` 203/75, `fachadas` 52/0, `casario_o01` 109/0, `casario_rural` 359/0. Nenhuma cor de pixel existente mudou.
Promovidas com `--promove`. A varredura nos oficiais não acha mais frestas, vãos presos nem ilhas (o único alerta é a
`montanha_m/nevoa.png`, névoa pontilhada de propósito, de outro gerador). Capturas refeitas e conferidas:
`p01_cena_chegada`, `v01_cena_entrada`, `m01_cena_entrada` (sem o risco na muralha e sem a lasca amarela).

**Fica:** um degrau de 1 px na linha da margem sob a muralha do P01 (x ≈ 163 da textura), que vem da própria
pintura; e o item 4 (capim escuro do V01).

