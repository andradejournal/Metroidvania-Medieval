# Prompt para animações do Niketas (gerador de imagens)

Fluxo: o dono cola o prompt no chat de imagens, **anexando** `assets/characters/niketas/niketas_equipado_d.png`
(e `niketas_livre_d.png` para as animações "livre"). Gera **uma animação por imagem**, e manda
as imagens para o Claude Code, que recorta, alinha, quantiza na paleta, gera a folha `_e` e valida no Godot.

Dica: gere 1 animação, confira e só então siga com as outras. Se o gerador desandar o estilo,
anexe de novo a referência e a animação já aprovada (`idle`).

## Prompt mestre (colar sempre no começo)

```
Anexei a referência do personagem: Niketas, soldado bizantino do século XI, em pixel art
lateral, olhando para a direita. Elmo de aço com faixa dourada, manto vermelho escuro,
lorica de bronze, saiote de placas azul-acinzentadas, botas de couro, escudo vermelho com
monograma Chi-Rho dourado, espada reta. Tem 70 px de altura em pé.

Crie uma FOLHA DE ANIMAÇÃO (sprite sheet) deste MESMO personagem, mantendo exatamente
o mesmo desenho, proporções, cores, contorno escuro de 1 px e nível de detalhe da referência.
Não mude o design, o elmo, o escudo nem a espada.

Regras técnicas:
- Pixel art de verdade: pixels nítidos, sem antialiasing, sem desfoque, sem gradiente suave,
  sem 3D, sem sombra projetada no chão, sem efeitos mágicos, sem texto nem moldura.
- Paleta limitada, a mesma da referência (vermelhos escuros, bronze, aço azul-acinzentado,
  ouro, contorno quase preto).
- Vista de lado, olhando para a DIREITA em todos os quadros (exceto onde eu disser).
- Fundo de cor única magenta chapada (#FF00FF), sem nada mais.
- Os quadros em UMA FAIXA HORIZONTAL, da esquerda para a direita, em ordem de tempo,
  todos do mesmo tamanho, em grade regular, sem sobreposição e sem espaço extra
  entre eles. Cada célula tem proporção 96:80 (mais larga que alta).
- O personagem tem o mesmo tamanho em todos os quadros. O pé de apoio toca sempre a
  mesma linha do chão (a base da célula), e o corpo fica centrado na célula
  (centro entre os pés no meio). Nada pode cortar na borda da célula.
- Animação em loop deve fechar: o último quadro leva suavemente ao primeiro.

Animação pedida: <COLE AQUI UMA LINHA DA LISTA ABAIXO>
```

## Lista de animações

Para cada uma, escreva no fim do prompt: `Animação pedida: <nome>, <N> quadros, <descrição>`.
"Referência" diz qual PNG anexar. Os tempos de golpe mandam no jogo: respeite a divisão
preparação / ativo / recuperação (o quadro de golpe ativo é o de maior alcance da lâmina).

| Nome | Quadros | Loop | Referência | Descrição |
|---|---|---|---|---|
| idle | 8 | sim | equipado | prontidão: respiração sutil, peso alternando, manto e tecidos discretos, espada em posição natural |
| walk | 8 | sim | equipado | passo militar firme, braços coordenados; pés em contato com o chão nos quadros 1 e 5 |
| run | 10 | sim | equipado | tronco inclinado à frente, passadas longas, manto voando para trás |
| turn | 3 | não | equipado | troca de peso e de orientação; o quadro 1 ainda olha para a direita, o 3 para a esquerda |
| jump_start | 2 | não | equipado | preparação curta, joelhos flexionam |
| jump_rise | 2 | sim | equipado | subida, pernas recolhidas, manto para baixo |
| jump_apex | 2 | sim | equipado | ápice, corpo suspenso, manto flutuando (pés no ar, fora da linha do chão) |
| fall | 2 | sim | equipado | queda, pernas estendidas, manto sobe (pés no ar) |
| land | 3 | não | equipado | aterrissagem com peso: joelhos dobram e voltam |
| crouch | 2 | sim | equipado | agachado, no máximo 44 px de altura, espada recolhida junto ao corpo |
| crouch_walk | 6 | sim | equipado | avanço agachado, lento, no máximo 44 px |
| attack_01 | 7 | não | equipado | corte horizontal. Q1-2 preparação (arma recuada), Q3 golpe (lâmina esticada à frente), Q4-7 recuperação |
| attack_02 | 8 | não | equipado | corte diagonal reverso. Q1-2 preparação, Q3-4 golpe, Q5-8 recuperação |
| attack_03 | 10 | não | equipado | golpe descendente pesado. Q1-3 preparação (espada alta), Q4 golpe, Q5-10 recuperação |
| air_attack | 6 | não | equipado | corte aéreo horizontal, pés no ar. Q1-2 preparação, Q3-4 golpe, Q5-6 recuperação |
| dash | 4 | não | equipado | esquiva rasteira, corpo baixo (até 44 px) e projetado à frente, sem rastro mágico |
| block | 2 | sim | equipado | escudo à frente do tronco, peso no pé de trás |
| parry | 4 | não | equipado | escudo e lâmina desviam um golpe e abrem para o contra-ataque |
| hurt | 3 | não | equipado | recuo com o impacto, tronco para trás |
| death | 10 | não | equipado | cai de joelhos e tomba; o último quadro (caído) é o que fica parado. Largura pode passar de 96 px: mantenha o corpo caído dentro da célula |
| interact | 4 | sim | livre | conversa: postura relaxada, uma mão livre gesticulando |
| kneel | 6 | não | livre | ajoelha diante de um ícone, espada deposta ao lado |
| pray | 12 | não | livre | ajoelhado, sinal da cruz bizantino: testa, peito, ombro direito, ombro esquerdo (polegar, indicador e médio unidos). Sóbrio, sem brilho |
| climb | 6 | sim | livre | subida de escada, de lado ou de costas |
| ledge_hang | 4 | sim | livre | pendurado pelas mãos na borda; mãos 52 px acima dos pés, pés soltos |
| ledge_climb | 5 | não | livre | ergue o corpo sobre a borda |

Ordem sugerida (do que mais aparece para o que menos aparece):
idle, walk, run, jump_start/rise/apex, fall, land, attack_01/02/03, dash, block, parry, hurt,
air_attack, crouch, crouch_walk, death, turn, e por último as "livre".

## O que o Claude Code faz com as imagens

1. Recorta a faixa em N células, troca o magenta por transparência e alinha o pé na linha 79.
2. Reduz para células de 96x80 sem suavizar e quantiza na paleta do elenco V3.
3. Gera a folha `_e` espelhando à mão (na ferramenta, não com `flip_h` no jogo).
4. Salva em `assets/characters/niketas/anim/niketas_<anim>_{d,e}.png`, abre no Godot e confere
   no painel F1 que a animação deixou de ser PROVISÓRIA.

Se o gerador devolver o número errado de quadros, sem grade regular ou com o personagem
trocando de tamanho, peça de novo antes de mandar: é mais barato do que consertar.
