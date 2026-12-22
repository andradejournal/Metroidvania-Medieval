# Ócrida (O) — recriação do cenário no Godot

Use Ocrida_V2_Santa_Sofia.png como referência visual principal e os atlas como biblioteca de formas e materiais. O conceito V1 é referência secundária para uma composição mais frontal. Não use o panorama inteiro como textura de fundo; reconstrua o cenário em camadas, com assets modulares reutilizáveis e colisões separadas.

## Escopo
- O01 Portão urbano — 1280 × 768 px: passagem murada, escadarias amplas, patamares horizontais.
- O02 Pátio — 1280 × 384 px: praça quase plana, arcadas, poço/fonte e ciprestes, acesso claro à igreja.
- O03 Santa Sofia — 1280 × 768 px: nave ampla, santuário e galerias altas opcionais acessíveis por escadas, final de progressão.

Essas dimensões são da especificação do projeto, não da imagem panorâmica. Não altere as colisões, transições ou coordenadas das salas sem justificar.

## Direção artística
- Via Egnatia, Ócrida, 1064 d.C.; arquitetura bizantina em pedra, tijolo, reboco, mármore e telhas.
- Silhuetas ortográficas laterais. Elementos de profundidade somente como cenário, jamais como plataformas ambíguas.
- Exterior ao entardecer: lago, montanha, casario, muralha, luz rosa. Interior: ocre, azul mineral, pedra envelhecida e luz de velas.
- Santa Sofia: estrutura basilical monumental, pinturas murais, colunas, galeria superior, arco de acesso ao santuário, templon baixo. Não transformar a igreja em catedral gótica.
- Nenhuma arte deve reproduzir assets de jogos existentes.

## Processo de implementação
1. Inspecione o repositório e a configuração atual de resolução, escala, tiles e colisão; preserve os valores existentes.
2. Separe os atlas em recortes individuais. Corrija transparência/halo, faça alinhamento de pivôs e ajuste a escala de acordo com o projeto. Os atlas são referências geradas, não sprites validados.
3. Recrie tiles modulares que encaixem sem costuras. Separe a camada jogável da decoração.
4. Monte primeiro O01, depois reutilize os módulos em O02 e O03.
5. Separe camadas: fundo distante (lago/montanhas), fundo médio (cidade ou nave), arquitetura jogável, props e primeiro plano.
6. Use TileMapLayer/TileSet quando compatível com a versão instalada de Godot; use Sprite2D para props maiores; mantenha colisões independentes.
7. Valide entrada, saída, escadas, movimento e proporção do personagem; faça uma captura de tela por sala.

## Critérios de aceitação
- Percurso legível e contínuo à altura do chão.
- Perspectiva de gameplay estritamente lateral.
- Entradas, galerias e plataforma legíveis.
- Nenhum sprite de referência com fundo residual ou elementos grudados.
- Não distorcer uma imagem inteira para preencher a sala.
- Sem personagens decorativos fixos, textos ou interface no cenário.
- Não substituir assets já aprovados fora das três salas.

## Entrega esperada
Cenas jogáveis O01/O02/O03, módulos reutilizáveis, arquivos originais recortados, identificação dos assets realmente utilizados, e relatório breve de limitações. Se algum atlas não tiver uma peça limpa, reconstrua-a em vez de inventar um recorte incorreto.

Os materiais deste kit foram gerados para o projeto e são referências conceituais; não são uma reconstrução arqueológica verificada nem um pack open source de terceiros.

## Observação dos atlas
As imagens têm fundo visual marrom e devem ser tratadas como guias de referência; não são sprites transparentes prontos para importação.
