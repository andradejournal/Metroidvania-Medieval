# IMAGO DEI — Direção de Arte

**Protótipo Visual 01: Castrum Sancti Michaelis**
Costa da Apúlia, sul da Itália · 1064 · fim de tarde de outono

## 1. Tese visual

Um império cristão antigo e ainda vivo, mas já corrompido por dentro. A beleza
está **apodrecendo, não em ruínas**: ouro de mosaico que perdeu tesselas, púrpura
desbotada pelo sal, calcário quente rachado pela umidade do mar. A luz é sempre
de fim de tarde: dourada, oblíqua e passageira.

Palavras-chave: melancolia · solenidade · beleza decadente · mistério ·
espiritualidade · solidão.

### O que diferencia a identidade

| Fonte | O que extraímos | O que **não** fazemos |
|---|---|---|
| Mosaicos de Ravena | fundos de ouro, tesselas visíveis, figuras frontais e hieráticas | copiar composições específicas |
| Iluminuras bizantinas | contorno colorido (não preto), dobras de tecido em linhas paralelas | estilização chapada sem volume |
| Tapeçaria de Bayeux | silhuetas normandas: escudo de pipa, elmo nasal, cota longa | traço de bordado |
| Românico da Apúlia | volumes maciços, arcos plenos, pedra clara, poucas aberturas | gótico (arcos ogivais, rosáceas, pináculos) |

## 2. Regras de pixel art

1. **Densidade única.** 1 pixel de arte = 1 pixel interno (480x270). Nada é
   escalado dentro do jogo. Zoom só em inteiros (0.5x é visão geral e perde pixels).
2. **Contorno colorido (*selout*).** Contorno externo no tom mais escuro da rampa
   do próprio material, nunca `#000000`. `#10151D` só em sombra de contato e
   nas cavidades mais profundas.
3. **Luz.** Fonte principal: sol baixo a **oeste (esquerda da tela)**, quente.
   Preenchimento frio vindo do céu, por cima. Contraluz dourada de 1 px na borda
   esquerda das silhuetas, nos planos 4 a 6.
4. **Clusters intencionais.** Sem pixels órfãos e sem *pillow shading*.
   Dithering apenas em transições grandes (céu, água, pedra distante), padrão 2x2
   ordenado e no máximo 2 cores por transição.
5. **Anti-aliasing manual** apenas em curvas longas (arcos, cúpulas, mantos).
6. **Proibido:** gradientes suaves, ruído procedural como textura final, formas
   geométricas puras como asset final, brilho neon, partículas mágicas.

## 3. Escala e proporções

Grade de tiles: **16x16**. Linha de chão padrão: **y = 224** (14 tiles do topo;
os 46 px abaixo são a fundação e o reflexo na água no cais).

| Personagem | Altura (px) | Cabeças | Leitura da silhueta |
|---|---|---|---|
| Eirene | 40 | ~6.5 | véu + painel retangular |
| Theodoros | 42 | ~6 (curvado) | capuz cônico, cajado vertical, barba |
| Anselmo | 42 | ~6.5 | tonsura, hábito reto, livro |
| **Niketas** | **44** | ~7 | elmo cônico + **manto bordô ao vento** + escudo redondo |
| Guillaume | 46 | ~7 | elmo nasal, escudo de pipa longo |
| Rurik | 50 | ~7 | volume largo, machado acima da cabeça |
| Devotano | ~38 (curvado) | — | capuz caído, corrente pendente |
| Kenosiano | ~44 | — | túnica clara em sino, braços abertos |
| Almanasiano | ~44 | — | máscara de bronze, perfil reto, cajado curto |
| Soldado reanimado | ~42 (inclinado) | — | elmo quebrado, espada arrastada |

- A altura inclui o elmo e exclui armas erguidas.
- Origem do sprite: **centro dos pés** (`offset` vertical negativo), para que a posição
  do nó seja o ponto de contato com o chão.
- Cabeça ≈ 6 px (rosto 4–5 px). Olhos raramente visíveis: o rosto é sombra sob o elmo.

## 4. Camadas e perspectiva atmosférica

| Camada | scroll | Contraste | Saturação | Detalhe | Rampas permitidas |
|---|---|---|---|---|---|
| L1 Céu | 0.05 | muito baixo | baixa | formas de nuvem | mar, ouro (horizonte) |
| L2 Horizonte | 0.15 | baixo | baixa | silhuetas sólidas | mar |
| L3 Paisagem | 0.35 | médio-baixo | média-baixa | volumes, sem textura | mar + pedra clara |
| L4 Arquitetura próxima | 0.70 | médio | média | textura leve | todas, um degrau mais claro e frio |
| L5 Jogável | 1.00 | **alto** | **plena** | detalhe total | todas |
| L6 Primeiro plano | 1.15 | silhueta | baixa | só contorno e contraluz | sombra_profunda + 1 tom |

Regra de leitura: **nenhuma camada de fundo pode ter valor tão escuro ou tão claro
quanto os personagens.** Os personagens possuem os extremos de valor da cena.

## 5. Iluminação

- `CanvasModulate` define o período: Dia `#E8E2D4` · **Entardecer `#D9B48C`** (padrão) · Noite `#4A5A78`.
- Braseiros e tochas: `PointLight2D` com textura de pixel art (sem gradiente
  radial liso; anéis em degraus de 3–4 níveis), grupos `dynamic_lights` e `night_lights`.
- `LightOccluder2D` só em arquitetura do plano 5 (muralhas e colunas).
- Névoa marítima: faixas de pixel art semitransparentes entre L2 e L4, sem shader de blur.

## 6. Animação

- Personagens: **6–10 FPS** (idle a 6–8). Peso perceptível: armaduras sobem
  1 px na inspiração, o tecido acompanha com 1 frame de atraso.
- Manto de Niketas: ciclo próprio de 8 frames, independente do corpo.
- Ambiente: bandeiras 8 FPS, fogo 10 FPS, água 6 FPS, nuvens por deslocamento lento
  de subpixel arredondado.

## 7. Anacronismos a evitar

Arco ogival, rosácea, armadura de placas, elmo de chifres, *great helm*, besta de
estribo, heráldica de brasão (escudos com padrões heráldicos formais são posteriores),
águia bicéfala como símbolo dominante, vidro de janela comum, telhado de ardósia.

## 8. Limitações conhecidas do pipeline

A arte é escrita como **mapas de pixel em código** (`tools/`), por um modelo de IA,
sem ferramenta de desenho à mão. Isso garante paleta e escala consistentes, mas
tem um teto de qualidade abaixo de um pixel artist humano em Aseprite, sobretudo
em rostos, mãos, dobras de tecido e animação orgânica. Todo asset que não atingir
o padrão é marcado em `docs/ASSET_LIST.md` com o status **SUBSTITUIR**.
