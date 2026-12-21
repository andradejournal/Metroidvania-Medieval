# IMAGO DEI

Metroidvania de dark fantasy medieval histórica, ambientado no sul da Itália em 1064.

**Estado atual:** Protótipo Visual 01, *Castrum Sancti Michaelis*. É uma cena de
demonstração artística, ainda não jogável. Veja o andamento em [docs/PROGRESS.md](docs/PROGRESS.md).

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

| Tecla | Ação |
|---|---|
| A / D | mover câmera na horizontal |
| Setas | mover câmera livremente |
| Roda do mouse | zoom em níveis (1x, 2x, 3x) |
| R | voltar à posição inicial |
| 1 / 2 / 3 | Cais Imperial / Caminho das Oliveiras / Portão da Fortaleza |
| F1 | nomes dos personagens |
| F2 | informações técnicas |
| F3 | iluminação dinâmica on/off |
| F4 | dia / entardecer / noite |
| F11 | tela cheia |

## Estrutura

```
assets/      sprites, tilesets, fundos e paleta (PNG gerados)
scenes/      cenas Godot (ambientes, personagens, inimigos, componentes)
scripts/     GDScript (câmera, ambiente, personagens, debug, core)
tools/       geradores Python da pixel art (fonte editável dos PNGs)
docs/        direção de arte, paleta, lista de assets e progresso
```

## Versão web (iPhone/iPad/celular)

Precisa dos modelos de exportação do Godot 4.8 (web) em
`~/.local/share/godot/export_templates/4.8.stable/`.

```bash
godot --headless --path . --export-release "Web" builds/web/index.html
cd builds/web && python3 -m http.server 8060 --bind 0.0.0.0
```

No celular, no mesmo Wi-Fi, abra `http://<IP-do-PC>:8060` com a tela **deitada**.
Toque: arrastar move a câmera, pinça muda o zoom e há botões na tela
(Nomes, Hora, Luz, Debug, setores 1/2/3, zoom −/+ e R). Os botões só
aparecem em aparelhos com tela de toque.
