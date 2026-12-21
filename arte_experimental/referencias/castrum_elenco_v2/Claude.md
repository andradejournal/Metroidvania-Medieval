# Castrum Sancti Michaelis • Elenco V2

Use os 40 PNGs em Godot/Elenco como sprites estáticos finais. Preserve os pixels e a transparência. Para ver o grupo, abra Godot/project.godot e execute a cena principal. As setas percorrem os personagens em 3×. Espaço alterna o equipamento, V troca a direção e Esc retorna ao grupo.

## Integração

Copie Godot/Elenco para res://Elenco no projeto de destino. Mantenha o project.godot existente. Os PNGs individuais usam o padrão Personagem_estado_direção.png. D olha para a direita da tela e E para a esquerda. Livre mantém o figurino, a armadura e os acessórios pessoais e retira o objeto principal das mãos. Use as texturas da direção correspondente com flip_h desativado. Alguns perfis foram espelhados na geração. Niketas e Guillaume têm escudos em planos diferentes conforme o lado.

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
| 5 | Rurik | 77 px | Machado dinamarquês e escudo às costas |
| 6 | Devotano Penitente | 64 px | Flagelo |
| 7 | Kenosiano Contemplativo | 68 px | Incensário |
| 8 | Almanasiano | 71 px | Cajado ritual e pergaminho |
| 9 | Soldado Imperial Reanimado | 69 px | Espada lascada |

## Arquivos de trabalho

Previas/Cais_640x360.png simula a escala das figuras no cenário. O fundo separado está em Godot/Elenco/Cais.png. Os equipamentos estão desenhados nos sprites. O pacote cobre poses estáticas de perfil. Para regenerar os arquivos em uma cópia do pacote, execute node Fonte/gerar.js. O comando sobrescreve os PNGs e cria intermediários em Fonte/art. Para verificar as texturas após a importação, execute godot --headless --script verificar.gd na pasta Godot.
