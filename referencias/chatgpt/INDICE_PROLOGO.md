# Referências de arte do Prólogo — 2026-12-22

Geradas com ImageGen integrado, na ordem P → V → M → D → H → O, a partir de `contexto/arte/PROMPTS_CODEX_CENARIOS.md`, da direção de arte e das capturas em `docs/capturas_prologo/por_letra/`. Os prompts pediram vista lateral, pixel art, escala de 70 px para Niketas, luz à esquerda, arquitetura de 1064 e atlas de peças isoladas sobre magenta.

| Área | Prancha de cenários | Atlas | Conteúdo |
|---|---|---|---|
| P | [P01-P04_porto.png](P/P01-P04_porto.png) | [P01-P04_atlas.png](P/P01-P04_atlas.png) | Porto: cais, armazéns, praça e portão; arcos, madeira, navio e miúdos de comércio. |
| V | [V01-V04_vale.png](V/V01-V04_vale.png) | [V01-V04_atlas.png](V/V01-V04_atlas.png) | Vale: estrada, ruínas, ponte e vigia; carroças intactas, danificadas e queimadas, fumaça e poeira em peças. |
| M | [M01-M02_montanhas.png](M/M01-M02_montanhas.png) | [M01-M02_atlas.png](M/M01-M02_atlas.png) | Montanhas: hora azul, rocha, pinhal, portal subterrâneo e desmoronamento. |
| D | [D01-D08_catacumbas.png](D/D01-D08_catacumbas.png) | [D01-D08_atlas.png](D/D01-D08_atlas.png) | Catacumbas: breu e vela, ossuário, celas, câmara ritual e proposta de arena D08. |
| H | [H01-H03_povoado.png](H/H01-H03_povoado.png) | [H01-H03_atlas.png](H/H01-H03_atlas.png) | Povoado: cercas, casas, mercado, madeira, iconografia danificada. |
| O | [O01-O03_ocrida.png](O/O01-O03_ocrida.png) | [O01-O03_atlas.png](O/O01-O03_atlas.png) | Ócrida: alvenaria mista, pátio e igreja; arquivo adicional O03_santa_sofia.png. |

## Revisão

- P: simplificar a escala dos objetos pequenos durante a implementação.
- V: estados da ponte sugeridos por carroças e detritos no atlas. Persistência e capturas dos três estados dependem da montagem em jogo.
- M: segunda proposta selecionada, com portal à direita e sem ponte ou rio.
- D: a prancha apresenta rótulos e molduras; o atlas contém uma figura humana de escala. Desconsiderar esses elementos ao desenhar os assets.
- H: ajustar a posição e altura das escadas, das reentrâncias e da varanda à colisão existente.
- O: a visão geral traz elementos externos na linha de O03 e pequenos marcadores da captura. Usar [O03_santa_sofia.png](O/O03_santa_sofia.png) como referência exclusiva do interior. Refinar a escala das figuras e a perspectiva do piso.

A geração serve como referência de forma e iluminação. A quantização da paleta, dimensões exatas, transparência, emendas, separação de camadas, implementação pelos geradores e capturas novas dependem da etapa de reforma. O status dos assets em jogo continua RASCUNHO, e D08 continua pendente de arte integrada.

Pesquisa para O03: [Zakharova, Zograf 47 (2023)](https://doiserbia.nb.rs/img/doi/0350-1361/2023/0350-13612347001Z.pdf) e [Byzantine Legacy — Church of St. Sophia](https://www.thebyzantinelegacy.com/sophia-ohrid).
