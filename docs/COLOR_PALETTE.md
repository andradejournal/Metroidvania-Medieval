# IMAGO DEI — Paleta de Cores

Fonte da verdade: [`tools/lib/palette.py`](../tools/lib/palette.py).
Depois de editá-la, rode `python3 tools/build_palette.py`, que regenera:

- `assets/palette/imago_dei.gpl`: importável em Aseprite, GIMP e Krita
- `assets/palette/imago_dei.hex`: Lospec / Aseprite
- `assets/palette/imago_dei_ramps.png`: 1 px por cor, uma rampa por linha
- `scripts/core/palette.gd`: constantes `Palette.*` no Godot
- `docs/reference/palette_preview.png`: prévia abaixo

![prévia](reference/palette_preview.png)

(O quadradinho escuro marca as 17 cores-base da direção de arte.)

## Cores-base

| Nome | Hex | Uso principal |
|---|---|---|
| Sombras profundas | `#10151D` | sombra de contato, cavidades, primeiro plano |
| Azul noturno | `#172331` | sombra do mar, metal escuro |
| Azul marítimo | `#293F50` | mar, sombras frias da pedra distante |
| Azul acinzentado | `#536574` | metal, horizonte, detalhes normandos |
| Cinza atmosférico | `#849097` | névoa, montanhas distantes, brilho do metal |
| Pedra escura | `#514A43` | sombra da pedra, madeira velha |
| Pedra envelhecida | `#928572` | pedra em meia-luz |
| Calcário iluminado | `#C2AE8A` | pedra ao sol |
| Verde profundo | `#29352B` | sombra de oliveiras e ciprestes |
| Verde oliva | `#50543B` | folhagem |
| Terracota | `#98583F` | telhas, cerâmica, manto de Eirene |
| Vermelho imperial | `#762B32` | manto de Niketas, estandartes |
| Bordô profundo | `#481B24` | sombra dos tecidos imperiais |
| Púrpura bizantina | `#512C46` | tecidos litúrgicos, nobreza |
| Dourado antigo | `#C49B54` | cruzes, mosaico, bordados |
| Âmbar | `#DA8951` | fogo, luz do pôr do sol |
| Marfim | `#E2D5B8` | brilhos máximos, túnicas kenosianas |
| Breu da cripta | `#0B1210` | catacumbas: escuro máximo (acrescentada em 2026-12-21) |
| Pedra da cripta | `#3E4A40` | catacumbas: pedra verde-musgo úmida (acrescentada em 2026-12-21) |

## Rampas (escuro → claro)

As intermediárias são misturas em Oklab. Na metade escura puxam para o azul
(sombra fria) e na metade clara puxam para o âmbar (luz quente).

| Rampa | Para quê |
|---|---|
| `pedra` (8) | calcário, muralhas, cais, colunas |
| `mar` (7) | água, céu, horizonte, névoa |
| `folhagem` (7) | oliveiras, ciprestes, ervas |
| `imperial` (6) | manto e estandartes bordô |
| `purpura` (4) | tecidos bizantinos de prestígio |
| `terracota` (5) | telhados, ânforas, tecidos quentes |
| `ouro` (5) | cruzes, mosaicos, bordados, bronze |
| `fogo` (5) | braseiros, tochas, brilho do sol |
| `pele` (4) | pele viva |
| `pele_morta` (4) | pele do soldado reanimado |
| `cripta` (8) | catacumbas D01–D07: pedra do plano jogável, ossos na ponta clara |
| `cripta_fria` (7) | catacumbas D01–D07: pedra do fundo, mais escura e fria |
| `metal` (6) | lamelas, malha, elmos, lâminas |

## Regras

- Sprites **só** usam cores das rampas. O gerador de sprites rejeita cores fora da paleta.
- Até 3 rampas principais por personagem, mais `metal` e `pele`.
- Nada de branco puro nem preto puro.
