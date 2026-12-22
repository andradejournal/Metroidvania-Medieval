# Brief reutilizável e uso do ImageGen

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
