# IMAGO DEI

Metroidvania de dark fantasy medieval histórica, ambientado no sul da Itália em 1064.

**Estado atual:** Beta 0.1 (movimentação e combate) e Beta 1 (primeira fase, com cisterna, chave
e portão). Niketas anda, corre, pula, se esquiva, defende, apara e luta contra um Soldado
Reanimado num cais bizantino jogável (tela interna 640x360), e atravessa para a Fase Beta 1.
Há música ambiente nas três áreas (tecla **M** liga/desliga) e um graybox do Prólogo (Via
Egnatia) em construção. As animações ainda são provisórias (poses estáticas). Veja o andamento em
[contexto/projeto/PROGRESS.md](contexto/projeto/PROGRESS.md) e o que falta desenhar em
[contexto/arte/ANIMATION_MANIFEST.md](contexto/arte/ANIMATION_MANIFEST.md).

## Requisitos

- [Godot 4.4 ou superior](https://godotengine.org/download), versão padrão (não precisa da .NET)
- Python 3.10+ com Pillow (`pip install pillow`), apenas para regenerar a arte

## Executar

### Linux
```bash
godot --path .
```
Ou abra o Godot, clique em **Importar**, escolha `project.godot` e aperte **F5**.

### Windows
Abra o Godot, clique em **Importar**, selecione `project.godot` e aperte **F5**.
Pela linha de comando:
```bat
Godot_v4.x-stable_win64.exe --path .
```

## Controles

### Cena principal: cais jogável (Beta 0.1)

| Ação | Teclado (esquema A / B) | Gamepad (Xbox) |
|---|---|---|
| Mover | A/D ou ←/→ | analógico esquerdo ou direcional |
| Correr | segurar Shift (Caps Lock trava) | segurar RT |
| Pular (a altura varia com o tempo apertado) | Espaço / Z | A |
| Golpe (combo de 3; no ar, golpe aéreo) | J / X | X |
| Esquiva | K / C | B |
| Defesa (aperto no tempo certo = parry) | L / V | RB ou LB |
| Interagir (falar, rezar no oratório) | E ou ↑ | Y |
| Agachar / descer de plataforma fina (↓ + pulo) | S ou ↓ | baixo |
| Subir e descer escada | W/S ou ↑/↓ | cima/baixo |
| Subir borda | no ar, segurar contra a parede; depois ↑ ou pulo | idem |
| Reiniciar | F5 | Back/View |
| Música ligada/desligada | M | — |

Ferramentas de debug:

| Tecla | Ação |
|---|---|
| F1 | painel: FPS, estado, animação e quadro, velocidades, posição, chão, invulnerabilidade, coyote, buffers, recarga da esquiva |
| F2 | colisões (azul: cenário; ciano: corpos; verde: hurtbox; vermelho: hitbox ativa; amarelo: interação) |
| F3 | invencibilidade |
| F4 | câmera lenta (0,25x) |
| F5 | reiniciar o cenário |
| F6 | congelar a simulação |
| F7 | avançar um quadro (com a simulação congelada) |
| F8 | editor de parâmetros (o botão Salvar grava o `.tres`) |
| F9 | câmera livre de vitrine (A/D/↑/↓, roda do mouse) |
| F11 | tela cheia |

Os parâmetros ficam em `data/player/niketas_config.tres`. Para conferir a física depois de mudá-los, rode o teste automático:

```bash
godot --headless --path . -s res://scripts/debug/movement_test.gd
```

### Visualizador do elenco

Abre com `godot --path . res://scenes/environments/cais_provisorio.tscn`:

| Tecla | Ação |
|---|---|
| → / ← | focar o próximo / anterior personagem em 3x |
| Esc | voltar ao grupo |
| Espaço | equipado / livre (com ou sem o objeto nas mãos) |
| V | virar todos de lado |
| F1 | nomes dos personagens |
| F11 | tela cheia |

O Cais Imperial v1 (`scenes/environments/castrum_sancti_michaelis.tscn`, escala antiga
de 480x270) ainda abre pelo editor. Lá valem: A/D e setas movem a câmera, roda do mouse
dá zoom, R volta ao início, 1/2/3 trocam de setor, F2 mostra informações técnicas,
F3 liga e desliga a iluminação e F4 troca dia, entardecer e noite.

## Estrutura

```
assets/      sprites, tilesets, fundos, paleta (PNG gerados) e música (OGG, em assets/audio/music)
scenes/      cenas Godot (ambientes, personagens, inimigos, componentes)
scripts/     GDScript (câmera, ambiente, personagens, debug, core)
tools/       geradores: Python para o cenário, fases (graybox) e música; Node.js para o elenco
docs/        direção de arte, paleta, lista de assets e progresso
```

## Versão web (iPhone/iPad/celular)

A versão pronta fica na pasta `web/`, versionada no git. O `index.html` precisa ser
aberto por um servidor (não funciona com dois cliques no arquivo):

Precisa dos modelos de exportação do Godot 4.8 (web) em
`~/.local/share/godot/export_templates/4.8.stable/`.

```bash
godot --headless --path . --export-release "Web" web/index.html
cd web && python3 -m http.server 8060 --bind 0.0.0.0
```

No celular, no mesmo Wi-Fi, abra `http://<IP-do-PC>:8060` com a tela **deitada**.
Botões na tela (multitoque): direcional **< > ^ v** à esquerda; **Pular**, **Golpe**,
**Esquiva**, **Defesa**, **Usar** e **Correr** (trava a corrida) à direita; **Painel** e
**Reinic.** no topo. Os botões só aparecem em aparelhos com tela de toque.
