# Ócrida (O01–O03): pesquisa e lista de peças

Status: **lista aprovada pelo dono (2026-12-21).** O01, O02 e O03 feitas (RASCUNHO), mais o fundo próprio de Ócrida. Ver PROGRESS.md.

Ordem: O01 → O02 → O03. As duas primeiras reaproveitam peças da P04 e da P03; a O03 é a peça cara.
Mesmo padrão das salas P01–P04: um gerador Node por sala em `tools/sprites/elenco_v3/`
(cores do cais V3 via `raster.js`, nada fora das rampas), uma prévia `previa_oNN.py` e `arte_oNN()` em
`tools/levels/gen_prologo_graybox.py`. **A colisão do graybox não muda.**

## 1. Pesquisa histórica (Santa Sofia de Ócrida em 1064)

O que dá para afirmar, com fonte:
- A catedral foi reconstruída pelo arcebispo **Leão de Ócrida (1037–1056)** como basílica de três naves
  com nártex: nave central e duas laterais, cada uma com abside, transepto, **cúpula** e **galerias sobre as
  naves laterais**. As galerias da sala O03 têm base histórica, e a escada até elas é permitida.
- Os afrescos são do tempo de Leão. A data é discutida (1040–45 ou 1052–56). Em 1064 eles têm
  entre 10 e 25 anos: **cores vivas, nada desbotado**.
- Abside: a **Virgem entronizada** com o Menino no alto e, embaixo, a **Comunhão dos Apóstolos**.
  Na parede norte junto à abside, a **Missa de São Basílio**. É um programa eucarístico com
  **muitos santos bispos em fila** no santuário.
- Gancho narrativo forte: Leão é o autor da carta contra os costumes latinos que levou à crise de 1054.
  A reunião das duas delegações acontece justamente na igreja dele. Basta uma fala, sem exposição.

O que **não** entra, por ser posterior:
- O **exonártex de dois andares com galeria aberta**, a fachada oeste que aparece nas fotos de hoje.
  É do arcebispo Gregório, no séc. XIV.
- O minarete, o mimbar e a cal sobre os afrescos são do período otomano. O telhado atual também não serve.

A confirmar (memória, sem fonte achada nesta rodada):
- Se entre os bispos do santuário há **papas de Roma**. Se houver, é um detalhe perfeito para o tema;
  sem confirmação, os bispos ficam genéricos.
- O arcebispo de 1064 (Teódulo, c. 1056–1065?), caso a "autoridade presente" do EV19 vá ter nome.

Regra de arte: **releitura autoral, não reconstrução** (doc. do Prólogo, §A07). Em 640x360, os afrescos
são campos de cor com figuras de 10–20 px: halos de ouro, vestes brancas com cruzes pretas (omofórios) e
faixas vermelhas de moldura. Nada de rostos detalhados nem cópias de cenas reais quadro a quadro.

## 2. Lista de peças

### O01 – Portão urbano (1280x768; 4 degraus a partir de x 64, depois rua em nível)
Reuso da P04: `calcada_topo`, `cantaria`, a lanterna e a lógica da escada de cantaria.
Novas:
1. `muralha_ocrida`: trecho de muralha urbana com o **portão visto de dentro**, a oeste (a chegada vem do povoado).
   Pedra mais clara e cinza do que Dirráquio (calcário do lago), com fiadas de tijolo (opus mixtum).
2. `escadaria_larga`: os 4 degraus do graybox como escadaria pública com muretas (o "escadas amplas" do doc).
3. `casario_ocrida`: fundo em parallax com casas subindo a colina, telhados de telha-canal e, no alto,
   a **fortaleza de Samuel** como silhueta.
4. `lago`: não precisou de peça; o `ceu_mar` da H03 já faz o lago, e o casario abre a leste para ele aparecer.
5. `guarita`: posto da guarda junto ao portão (Guarda a 32%B, EV18).
Props reaproveitados: barril, sacos, lanterna de parede.

### O02 – Pátio (1280x384; bloco baixo em 448..576)
Reuso da P03: `arcada_vao`/`arcada_fim` (pórtico de um lado do pátio), `lajes_topo` e `banco`.
Novas:
6. `fachada_sofia_leste`: a leste, **o exterior da catedral** (alvenaria mista, absides com nichos
   cegos em tijolo e um tambor de cúpula baixo) com a **porta de entrada**, que é a saída para a O03.
   Peça grande, o "acesso claro à igreja".
7. `fiale`: fonte de ablução no meio do pátio, no lugar do bloco do graybox (448..576, 32 px de altura).
8. `ciprestes`: reaproveitados do Vale (`vale_v/cipreste.png`); não precisou de peça nova.

### O03 – Santa Sofia (1280x768; escadas laterais de 5 degraus e duas galerias a f-160)
Kit A07 novo, com o maior acabamento do Prólogo:
9. `nave_fundo`: parede do fundo da nave, faixas de afresco em três registros (bispos em fila embaixo,
   cenas no meio, faixa ornamental), em módulos de 64 que repetem com variação.
10. `abside`: o centro da sala, com a **Virgem entronizada** em fundo azul-escuro e a **Comunhão dos
    Apóstolos** numa faixa abaixo. Peça única e o ponto focal da reunião.
11. `pilar` e `arco`: pilares com capitel e os arcos que separam a nave das laterais. As **galerias**
    (192..416 e 864..1088, f-160) ficam sobre esses arcos, com parapeito de mármore (pluteus) na frente.
12. `escada_galeria`: os 5 degraus de cada lado como escada de pedra encostada na parede.
13. `templon`: a barreira baixa de mármore com colunetas na frente da abside (em 1064 ainda não é a
    iconóstase alta). Fica atrás dos personagens.
14. `cupula_luz`: feixes de luz descendo do alto, como os feixes das janelas da P02.
15. `polykandelon`: lustre de bronze com lamparinas de vidro, pendurado (2 ou 3), com chama em 4 quadros.
16. Props: candelabros de chão, ícone em suporte (proskynetarion), estante, tapete. O descanso a 16%B
    reaproveita o oratório.

Luz: a O03 é a primeira sala que pede `CanvasModulate` (interior escuro, luz quente das lamparinas).
Fica como opcional e é decidida na revisão.

## 3. Perguntas ao dono

1. A lista está boa? Algo a cortar ou acrescentar?
2. Pedra de Ócrida mais clara (calcário com tijolo) ou o mesmo tom do cais V3 por coerência?
3. Os papas no santuário: vale eu pesquisar a fundo antes da O03?
