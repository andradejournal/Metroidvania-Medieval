---
name: imago-dei-reforma-assets
description: Reforma estética de assets NÃO personagens de Imago Dei (terreno, alvenaria, fundos/parallax, vegetação, arquitetura, props, luz e efeitos, UI) usando as referências abertas só como inspiração abstrata. Use ao pedir para melhorar, refazer ou dar acabamento a cenário, sala do Prólogo (P/V/M/H/D/O), tileset, prop ou fundo.
---

# Imago Dei: reforma de assets de cenário

Complementa o `CLAUDE.md` (pipeline, escala, convenções) e o `contexto/arte/ART_DIRECTION.md`. Onde houver conflito sobre **paleta**, vale a seção "Paleta" abaixo, que reflete o estado real do projeto.

## Regra central: inspiração, nunca cópia

Observe uma qualidade nas `referencias/terceiros/` (luz, profundidade, conectividade, silhueta), abstraia o princípio e desenhe uma peça **nova** para a função, o material, a região e a luz daquela sala.

- Proibido: copiar pixels, contornos, tiles, texturas ou composições; recolorir, redimensionar ou espelhar peça de referência.
- `referencias/terceiros/` é só estudo (tem `.gdignore`). Os assets aprovados do próprio jogo e a sala real são as referências de continuidade; os personagens (62–77 px) são a régua de escala.
- Fora de escopo: sprites de personagens e inimigos, física, entradas, progressão.

## Fluxo

1. **Ler o estado.** `git status` (não misture com trabalho em andamento), a seção da família em `contexto/projeto/ASSET_LIST.md`, o fim de `contexto/projeto/PROGRESS.md` e `contexto/arte/REFORMA_ASSETS_DIAGNOSTICO.md` (confirme se ainda vale).
2. **Achar a fonte.** `rg -n 'nome_do_asset' tools scenes scripts`. Quem manda é o gerador (`tools/sprites/elenco_v3/*.js`, `tools/environment/*.py`, `tools/levels/arte_*.py`). Nunca edite PNG nem `.tscn` gerado. Mapa em `references/geradores-e-comandos.md`.
3. **Escolher módulo(s)** em `references/modulos.md` (alvenaria, parallax, vegetação/terreno, arquitetura litúrgica, props em lote, luz e efeitos, UI, áudio). Registre três decisões: o que chama atenção na referência, o princípio abstraído, como fica original naquela sala (`references/referencias-estudadas.md`, `references/brief-e-imagegen.md`).
4. **Piloto primeiro.** Faça uma peça representativa, veja em contexto, aprove, e só então propague às variantes e a outras salas que usam o mesmo kit.
5. **Regenerar e conferir.** Rode o gerador da família; olhe o PNG ampliado (Read na imagem), em 1×, 640×360 e 3×.
6. **Capturar a sala:** `godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd -- v01 v02` e olhe `docs/screenshots/<sala>_*_x3.png`. Sem X11, diga que a validação visual está pendente; não declare resultado visual sem ter visto a imagem.
7. **Testes** se mudou montagem, dimensões ou colisão: `prologo_travessia_test`, `prologo_caminhada_test`, `prologo_dungeon_test`, `movement_test` (comandos em `references/geradores-e-comandos.md`).
8. **Documentar** só as entradas afetadas em `contexto/projeto/ASSET_LIST.md` e `contexto/projeto/PROGRESS.md` (asset, gerador, sala, diferença, testes, limitações). A reforma fica "em revisão" até o dono aprovar a estética. Commit e push só se pedidos.

## Contrato técnico

- **Escala:** tela 640×360, zoom 3× nearest, 1 px de arte = 1 px interno. Tiles de 16 px e fundos 480×270 são da escala antiga; confirme a dimensão real do asset.
- **Paleta (estado real, resolve a contradição entre docs):**
  - Famílias legadas e catacumbas (`backgrounds.py`, `cais.py`, `catacumbas_a06.py`, `arte_catacumbas.py`): cores de `tools/lib/palette.py`. Nada de hex solto. Mudou a paleta mestre? `python3 tools/build_palette.py`.
  - Famílias V3 (porto P, vale V, montanha M, povoado H, Ócrida O): rampas declaradas **dentro do gerador JS** da família, fora do `palette.py` (exceção aceita pelo dono). Use só essas rampas; rampa nova exige justificativa artística e entra no gerador da família.
  - Nunca misture as duas fontes numa mesma peça.
- **Materiais e luz:** clusters de 2–8 px, sombra de contato, contorno escuro só onde separa. Entardecer dourado (porto, vale), hora azul (montanha), breu frio com vela âmbar (catacumbas). Sem gradiente suave, ruído, antialias, neon. Mantenha o pico de valor de personagens e interativos.
- **Época e região:** 1064; arco pleno, alvenaria mista, telha canal. Para Ócrida leia `contexto/arte/ARTE_OCRIDA.md`. O gótico dos packs não se transfere.
- **Integração:** preserve área pisável, colisão, alturas, âncoras, células, nomes e entradas. Mudança de layout, progressão ou narrativa depende do pedido do dono.
- **Texto/UI:** fonte Imago Pixel, `font_size` 8; glifo faltando se desenha em `tools/fonts/gen_pixel_font.py`.
- **Animação:** 8–16 FPS (água 6, estandarte 8, fogo 10); nunca deformar nem espelhar imagem estática para simular animação.

## Cuidados

- `tools/levels/gen_prologo_graybox.py` **recria todas as salas**. Não rode para só trocar PNGs de mesma dimensão, nem com alterações manuais concorrentes.
- Regenerar uma família grande muda muitos PNGs: confira `git status` antes e depois.

## Modelos (do CLAUDE.md)

Opus para o primeiro asset de cada tipo, composição e parallax, e revisão visual; Sonnet para variantes, props repetitivos, ajustes de gerador e docs a partir de um piloto aprovado. Uma sessão por etapa.

## Critério final

Parece feito para Imago Dei, com material e uso legíveis em escala real; a referência só aparece como influência de técnica; personagens, apoios, entradas e interativos continuam claros; tudo é reproduzível pelo gerador e foi visto integrado; docs atualizados.
