# Geradores, consumidores e comandos

## Mapa de geradores e consumidores

| Área | Gerador de arte | Montagem/consumo principal |
|---|---|---|
| Fundos e cais legado | `tools/environment/backgrounds.py`, `tools/environment/cais.py` | cena do cais legado, `assets/backgrounds/`, `assets/environment/tilesets/` |
| Cais V3 e props | `tools/sprites/elenco_v3/cais_jogavel.js`, `tools/environment/props_cais_v3.py` | `assets/environment/cais_jogavel/`, `props/cais_v3/`, cais jogável e salas que reutilizam |
| P01–P04 | `cais_p01.js`, `cais_p02.js`, `praca_p03.js`, `portao_p04.js` em `tools/sprites/elenco_v3/` | `arte_p01`…`arte_p04` em `tools/levels/gen_prologo_graybox.py` |
| V01–V04 | `tools/sprites/elenco_v3/vale_v.js` | `arte_v01`…`arte_v04`, kit `environment/vale_v/` |
| M01–M02 | `tools/sprites/elenco_v3/montanha_m.js` | `arte_m01/m02`, `environment/montanha_m/` |
| H01–H03 | `tools/sprites/elenco_v3/povoado_h.js` + kits compartilhados | `arte_h01`…`arte_h03`, `environment/povoado_h/` |
| D01–D07 | `tools/environment/catacumbas_a06.py` | `tools/levels/arte_catacumbas.py`, `environment/catacumbas_a06/` |
| O01–O03 | `tools/sprites/elenco_v3/ocrida_o01.js`, `ocrida_o02.js`, `ocrida_o03.js` | `tools/levels/arte_ocrida.py`, pastas `environment/ocrida_o0*/` |
| Efeitos | gerador da família, `tools/environment/cais.py` para efeitos antigos | `FrameCycler`, `AnimatedProp`, `FlickerLight`, luzes e máscaras da sala |
| Fonte e UI | `tools/fonts/gen_pixel_font.py`, `scripts/ui/`, scripts de combate | HUD, inventário, diálogos e shaders do projeto |
| Áudio | `tools/audio/gen_music.py`, `tools/audio/gen_sfx.py` | `scripts/core/music_player.gd` e consumidores SFX |

## Comandos comprovados no repositório

Execute a partir da raiz do projeto e adapte aos assets selecionados. Cada gerador tem seu próprio contrato; leia seu cabeçalho antes de invocá-lo.

```bash
# Exemplo: regenerar o kit do Vale
node tools/sprites/elenco_v3/vale_v.js

# Exemplo: regenerar o kit das catacumbas e sua prancha
python3 tools/environment/catacumbas_a06.py --folha

# Exemplo: regenerar as salas quando o gerador de montagem foi alterado
python3 tools/levels/gen_prologo_graybox.py

# Importar recursos novos (Godot 4.8 instalado no projeto)
~/.local/bin/godot --headless --path . --editor --import --quit

# Capturas das vistas predefinidas da área alterada (com renderização X11)
~/.local/bin/godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- v01 v02

# Testes relevantes quando a montagem/colisão/travessia mudou
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_travessia_test.gd
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_caminhada_test.gd
~/.local/bin/godot --headless --path . --fixed-fps 60 -s res://scripts/debug/prologo_dungeon_test.gd
~/.local/bin/godot --headless --path . -s res://scripts/debug/movement_test.gd
```

Para revisões apenas cosméticas com nenhuma mudança de montagem ou física, selecione as capturas e verificações de recursos pertinentes. Se a interface ou outra funcionalidade mudar, rode o teste do fluxo correspondente. Em ambiente sem X11, use um renderizador/browser disponível ou informe que a validação visual integrada continua pendente.
