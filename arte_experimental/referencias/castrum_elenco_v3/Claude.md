# Castrum Sancti Michaelis • Elenco V3

Use os 40 PNGs em Godot/Elenco como sprites estáticos finais. Preserve os pixels e a transparência. Para ver o grupo, abra Godot/project.godot e execute a cena principal. Use C para alternar a versão V3 com a V2 na mesma cena. As setas percorrem os personagens em 3×. Espaço alterna o equipamento, V troca a direção e Esc retorna ao grupo.

## Integração

Copie Godot/Elenco para res://Elenco no projeto de destino. Mantenha o project.godot existente. Os PNGs individuais usam o padrão Personagem_estado_direção.png. D olha para a direita da tela e E para a esquerda. Livre mantém o figurino, a armadura e os acessórios pessoais e retira o objeto principal das mãos. Use as texturas da direção correspondente com flip_h desativado. Os perfis esquerdos foram espelhados, com ajuste no cristograma. A empunhadura também se inverte ao virar. Se o lado anatômico for importante para o combate, use o perfil como referência de pose e separe as mãos e armas antes de animar.

Use Sprite2D centralizado, offset (0, -40), escala 1, coordenadas inteiras, filtro Nearest e viewport 640 × 360. A base dos pés ocupa a linha 79. A origem é o centro da base da célula, em (48, 80). A margem transparente de Niketas já compensa o deslocamento do kit anterior. Remova o offset anterior ao migrar. A caixa de colisão deve acompanhar o corpo, excluindo manto, armas e bastões.

## Folha alternativa

Previas/Elenco_960x320.png reúne os mesmos PNGs em 10 colunas e 4 linhas. Configure hframes = 10 e vframes = 4. A ordem das linhas é equipado D, equipado E, livre D, livre E. Cada linha mostra uma variação estática. Para alternar, use frame = linha × 10 + coluna, contando a partir de zero.

| Coluna | Personagem | Altura visível | Objeto em destaque |
| --- | --- | ---: | --- |
| 0 | Niketas | 70 px | Spathion e escudo com cristograma |
| 1 | Guillaume | 71 px | Espada e escudo de pipa |
| 2 | Padre Theodoros | 65 px | Cajado de madeira |
| 3 | Frei Anselmo | 65 px | Manuscrito iluminado |
| 4 | Eirene | 62 px | Ícone, caixa de pigmentos e pincel |
| 5 | Rurik | 77 px | Machado dinamarquês de duas mãos |
| 6 | Devotano Penitente | 64 px | Flagelo |
| 7 | Kenosiano Contemplativo | 68 px | Incensário |
| 8 | Almanasiano | 71 px | Cajado ritual e pergaminho |
| 9 | Soldado Imperial Reanimado | 69 px | Espada lascada |

## Arquivos de trabalho

Previas/Cais_640x360.png simula a escala das figuras no cenário. O fundo separado está em Godot/Elenco/Cais.png. Os equipamentos estão desenhados nos sprites. O pacote cobre poses estáticas de perfil. Para regenerar os arquivos em uma cópia do pacote, execute node Fonte/gerar.js. Instale Node.js e ImageMagick 7 antes de regenerar as imagens. As matrizes PNG A, B e C contêm as ilustrações de origem em alta resolução. O código reduz por amostragem ponderada, limita as cores, cria contornos e retoca detalhes na grade. O comando sobrescreve os PNGs e cria intermediários em Fonte/art. Para verificar as texturas após a importação, execute godot --headless --script verificar.gd na pasta Godot.
