# Especificação das imagens do ChatGPT (padrão do jogo)

Tudo que o ChatGPT gerar para virar asset deve seguir esta página. Ela tem duas partes:
**A**, o que o ChatGPT precisa entregar (cole o bloco no pedido), e **B**, o que o Claude faz depois com a imagem.
O ChatGPT não consegue pixel exato, então a regra é: **entregar o mais próximo possível deste padrão**; o resto se corrige no processamento.

## A. Padrão que a imagem deve cumprir

### 1. Escala e tamanho
- Tela do jogo: **640x360 px**, mostrada em 3x (1920x1080). **1 pixel de arte = 3x3 pixels da imagem.**
- Personagem de referência: **62–77 px de altura de arte** (≈ 190–230 px na imagem). O Niketas tem 70 px, e é a régua de proporção de portas, degraus e colunas. Porta de passagem: ~**96 px** de altura de arte (≈ 290 na imagem); degrau: **32 px**.
- Chão de cada sala fica **64 px de arte acima da base** da sala.
- Tamanhos de sala (arte): **O01 1280x768, O02 1280x384, O03 1280x768**. O ChatGPT só gera ~1536x1024, então **peça uma peça por vez** (ver §5), não a sala inteira.

### 2. Estilo
- **Pixel art de grade visível**: pixels quadrados nítidos, **sem antialiasing, sem desfoque, sem gradiente suave, sem ruído de pintura**. Degradê só por dithering ou faixas de cor.
- **Paleta curta: no máximo 24 cores por peça**, com rampas de 4–6 tons por material (pedra, tijolo, mármore, madeira, metal).
- **Tratamento tipo Blasphemous (só o tratamento, nada copiado):** contraste forte, grande massa em sombra, poucos focos de luz quente (vela, vitral, fresta) e textura de desgaste na pedra. A arquitetura é **bizantina de 1064** (arco pleno, alvenaria mista de pedra e tijolo, mármore, telha canal), não gótica.
- Luz principal vinda de **oeste (esquerda)**; aresta de cima e lado esquerdo mais claros, lado direito em sombra.

### 3. Vista e composição
- **Vista lateral ortográfica pura**, câmera na altura do chão, sem perspectiva, sem inclinação, sem vista de cima.
- Elementos de profundidade só como **cenário**, nunca como plataforma ambígua. A parte pisável é **horizontal e inequívoca**.
- **Sem personagens, texto, interface, moldura, marca d'água, sombra projetada no fundo.**

### 4. Fundo da imagem e recorte
- Peças soltas (arco, coluna, escada, prop): **fundo magenta chapado #FF00FF**, sem sombra no chão, sem reflexo, sem cor parecida com magenta dentro da peça.
- Peça que repete (parede, piso, friso): **sem emenda** nas bordas esquerda e direita, largura múltipla de **16 px de arte** (48 px na imagem). Se não conseguir, diga.
- Cenas de fundo largas (casario, lago, nave): **céu ou fundo opaco** até as bordas, sem moldura.

### 5. O que pedir em cada imagem
- **Uma peça (ou uma camada) por imagem.** Camadas separadas: *fundo distante*, *fundo médio*, *arquitetura jogável*, *props*, *primeiro plano* e *luz* (feixes, névoa).
- Informe sempre: **nome da peça, sala, tamanho alvo em px de arte** e **uso** (atrás do jogador, repete, único).
- Para atlas de peças: uma **grade com espaço de sobra** entre as peças, **fundo magenta**, **sem sobreposição**, e a lista de nomes na ordem.

### 6. Bloco para colar no ChatGPT
```text
Gere uma peça de cenário para um jogo 2D de plataforma, em PIXEL ART de grade visível.
Escala: cada pixel de arte tem 3x3 pixels na imagem; personagem de referência = 70 px de arte (210 na imagem).
Vista lateral ortográfica pura. Sem personagem, texto, moldura ou interface.
Pixels nítidos, SEM antialiasing, SEM gradiente suave, no máximo 24 cores, rampas de 4–6 tons por material.
Luz principal vinda da esquerda. Contraste forte, grande massa em sombra, poucos focos de luz quente.
Arquitetura bizantina de 1064 (arco pleno, alvenaria mista de pedra e tijolo, mármore, telha canal).
Fundo magenta chapado #FF00FF (peça solta) ou opaco até as bordas (cena de fundo).
Peça: <NOME> · Sala: <O01/O02/O03> · Tamanho alvo: <L>x<A> px de arte · Uso: <atrás do jogador | repete | único>
```

## B. O que o Claude faz com a imagem (processamento)

1. **Conferir** o padrão acima e anotar o que ficou fora (cor, escala, emenda).
2. **Recortar** a peça e remover o magenta (transparência real); limpar halos de borda.
3. **Reduzir para a grade de arte** (÷3 com vizinho mais próximo, ou ajustando ao tamanho alvo) e **alinhar à grade de pixels**; consertar pixels soltos e contornos.
4. **Quantizar** para as rampas do gerador de Ócrida (`ocrida_o01.js`/`ocrida_o02.js`, sem cor nova sem justificar) e ajustar o contraste ao personagem, que deve continuar sendo o ponto mais claro.
5. **Refazer no gerador** o que precisar de tile sem emenda, animação ou colisão, usando a imagem como referência de forma e luz.
6. **Montar a cena** a partir do gerador (nada de editar o PNG nem o `.tscn` à mão), regenerar, **capturar** (`capture_prologo.gd`) e comparar com a referência.
7. Guardar o **original** em `referencias/chatgpt/<letra da área>/` e o PNG final em `assets/environment/ocrida_oNN/`.

**Regras do projeto que se mantêm:** nunca esticar, deformar nem espelhar imagem para simular animação; colisão, entradas e progressão não mudam.

**Limites que ficam para o Claude (o ChatGPT não garante):** pixel exato, paleta fechada, tile sem emenda, proporção correta da sala inteira, continuidade entre salas, época histórica.
