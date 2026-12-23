# Assets antigos

Versões anteriores dos assets de cenário, trocadas pelas peças do ChatGPT (fluxo: ChatGPT gera, o Claude
analisa e edita, aplica no asset). A pasta tem `.gdignore`: o Godot não importa nem exporta. O caminho dentro de
`assets_antigos/` repete o caminho oficial em `assets/`; para voltar a um antigo, mova-o de volta.

As peças novas ficam no **mesmo caminho e nome** do antigo, então as cenas e os geradores não mudaram.
Atenção: os geradores JS/Python de `tools/sprites/` que escreviam os antigos (por exemplo `vale_v.js`,
`povoado_h.js`, `montanha_m.js`) **sobrescreveriam** as peças novas se rodassem de novo.

## Substituídos

| Oficial (antigo está aqui) | Peça nova (origem) | Estado |
|---|---|---|
| `environment/props/cais_v3/barril.png` | `chatgpt/P/barril.png` | arquivado |
| `environment/props/cais_v3/cesto_vazio.png` | `chatgpt/P/cesto.png` | arquivado |
| `environment/props/cais_v3/caixa_pequena.png` | `chatgpt/P/caixa.png` | arquivado |
| `environment/props/cais_v3/corda_enrolada.png` | `chatgpt/P/corda.png` | arquivado |
| `environment/props/cais_v3/rede_enrolada.png` | `chatgpt/P/rede.png` | arquivado |
| `environment/portao_p04/carroca.png` | `chatgpt/P/carroca.png` | arquivado |
| `environment/portao_p04/marco.png` | `chatgpt/P/marco.png` | arquivado |
| `environment/praca_p03/banco.png` | `chatgpt/P/banco.png` | arquivado |
| `environment/praca_p03/nicho.png` | `chatgpt/P/nicho_mosaico.png` | arquivado |
| `environment/props/cais_v3/barraca.png` | `chatgpt/H/barraca.png` | arquivado |
| `environment/povoado_h/trigal.png` | `chatgpt/H/feixes_trigo.png` | arquivado |
| `environment/povoado_h/horta.png` | `chatgpt/H/horta.png` | arquivado |
| `environment/povoado_h/palheiro.png` | `chatgpt/H/palheiro.png` | arquivado |
| `environment/props/cais_v3/anfora.png` | `chatgpt/H/anfora_grande.png` | arquivado |
| `environment/vale_v/carvalho.png` | `chatgpt/V/carvalho.png` | arquivado |
| `environment/vale_v/cipreste.png` | `chatgpt/V/cipreste.png` | arquivado |
| `environment/vale_v/arbusto_a.png` | `chatgpt/V/arbusto.png` | arquivado |
| `environment/vale_v/arbusto_b.png` | `chatgpt/V/arbusto.png` | arquivado |
| `environment/vale_v/samambaia.png` | `chatgpt/V/samambaia.png` | arquivado |
| `environment/vale_v/pedra_b.png` | `chatgpt/V/pedra_m.png` | arquivado |
| `environment/vale_v/pedra_a.png` | `chatgpt/V/pedra_p.png` | arquivado |
| `environment/vale_v/pedra_c.png` | `chatgpt/V/pedra_p.png` | arquivado |
| `environment/vale_v/cruz.png` | `chatgpt/V/cruz_pedra.png` | arquivado |
| `environment/vale_v/coluna_quebrada.png` | `chatgpt/V/coluna_quebrada_a.png` | arquivado |
| `environment/vale_v/capitel.png` | `chatgpt/V/capitel.png` | arquivado |
| `environment/vale_v/juncos.png` | `chatgpt/V/juncal.png` | arquivado |
| `environment/montanha_m/terracos.png` | `chatgpt/M/terracos_m01.png` | arquivado |
| `environment/montanha_m/portal.png` | `chatgpt/M/portal_antigo.png` | arquivado |
| `environment/montanha_m/paredao.png` | `chatgpt/M/paredao.png` | arquivado |
| `environment/montanha_m/pedregulhos.png` | `chatgpt/M/pedregulhos_g.png` | arquivado |
| `environment/catacumbas_a06/cela_porta.png` | `chatgpt/D/porta_cela.png` | arquivado |
| `environment/catacumbas_a06/cela.png` | `chatgpt/D/grade_cela.png` | arquivado |
| `environment/catacumbas_a06/mesa_ritual.png` | `chatgpt/D/altar_ritual.png` | arquivado |
| `environment/ocrida_o02/fiale_o02.png` | `chatgpt/O/fiale.png` | arquivado |
| `environment/ocrida_o03/nave_o03.png` | `chatgpt/O/nave_o03.png` | arquivado |

## Arquivados sem substituto

| Antigo | Motivo |
|---|---|
| `environment/catacumbas_a06/manuscritos.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/tapete_o03.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/templon_o03.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/candelabro.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/corrente_o03.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/polykandelon.png` | (sem peça nova: o atlas já traz isto pintado) |
| `environment/ocrida_o03/proskynetarion.png` | (sem peça nova: o atlas já traz isto pintado) |

## Troca direta (mesmo quadro do antigo)

| Oficial | Peça nova | Modo |
|---|---|---|
| `environment/catacumbas_a06/argola.png` | `chatgpt/D/argola.png` (encaixada em 14x22) | troca direta |
| `environment/catacumbas_a06/cranios.png` | `chatgpt/D/cranios.png` (encaixada em 32x10) | troca direta |
| `environment/catacumbas_a06/palha.png` | `chatgpt/D/palha.png` (encaixada em 40x6) | troca direta |
| `environment/catacumbas_a06/arco.png` | `chatgpt/D/arco_aberto.png` (encaixada em 96x120) | troca direta |
| `environment/catacumbas_a06/arcada_fundo.png` | `chatgpt/D/arco_cego.png` (encaixada em 96x144) | troca direta |
| `environment/catacumbas_a06/nicho.png` | `chatgpt/D/arco_nicho.png` (encaixada em 40x48) | troca direta |
| `environment/montanha_m/arvore_seca.png` | `chatgpt/M/arvore_seca.png` (encaixada em 60x110) | troca direta |
| `environment/montanha_m/pinheiro.png` | `chatgpt/M/pinheiro_alto.png` (encaixada em 64x180) | troca direta |
| `environment/montanha_m/pinheiro_b.png` | `chatgpt/M/pinheiro_medio.png` (encaixada em 44x120) | troca direta |
| `environment/montanha_m/pedra_fria_a.png` | `chatgpt/M/pedra_p_a.png` (encaixada em 20x11) | troca direta |
| `environment/montanha_m/pedra_fria_b.png` | `chatgpt/M/pedra_m_a.png` (encaixada em 30x15) | troca direta |
| `environment/montanha_m/capim_ralo.png` | `chatgpt/M/capim_a.png` (encaixada em 12x8) | troca direta |
| `environment/montanha_m/zimbro.png` | `chatgpt/M/arbusto.png` (encaixada em 30x16) | troca direta |
| `environment/vale_v/tambor.png` | `chatgpt/V/base_coluna.png` (encaixada em 32x18) | troca direta |
| `environment/vale_v/tufo_a.png` | `chatgpt/V/capim_a.png` (encaixada em 12x8) | troca direta |
| `environment/vale_v/tufo_b.png` | `chatgpt/V/capim_b.png` (encaixada em 8x6) | troca direta |
| `environment/povoado_h/janela_rural.png` | `chatgpt/H/janela_rural.png` (encaixada em 36x34) | troca direta |
| `environment/povoado_h/porta_rural.png` | `chatgpt/H/porta_arco.png` (encaixada em 44x68) | troca direta |
| `environment/praca_p03/fardos.png` | `chatgpt/H/fardos_pano.png` (encaixada em 36x16) | troca direta |
| `environment/praca_p03/bau.png` | `chatgpt/P/caixa.png` (encaixada em 30x20) | troca direta |
| `environment/cais_p02/prateleira_a.png` | `chatgpt/P/prateleira_a.png` (encaixada em 64x60) | troca direta |
| `environment/cais_p02/prateleira_b.png` | `chatgpt/P/prateleira_b.png` (encaixada em 64x60) | troca direta |
| `environment/cais_p02/janela.png` | `chatgpt/P/janela_armazem.png` (encaixada em 40x64) | troca direta |
| `environment/cais_p02/portal.png` | `chatgpt/P/arco_armazem.png` (encaixada em 112x136) | troca direta |
| `environment/props/cais_v3/sacos_empilhados.png` | `chatgpt/V/sacos.png` (encaixada em 27x20) | troca direta |

## Fundos (camadas de parallax)

Feitos por `tools/sprites/atlas_chatgpt/fundos_chatgpt.py` a partir das pranchas de cenário do ChatGPT
(`referencias/chatgpt/<L>/*_<area>.png`), no mesmo quadro do antigo e com o chão da prancha na linha do
chão da cena. Os geradores antigos destes fundos, `cais_jogavel.js`, `cais_p01.js`, `praca_p03.js`, `portao_p04.js`, `vale_v.js`, `montanha_m.js`, `povoado_h.js` e `ocrida_o01.js` (em `tools/sprites/elenco_v3/`), os sobrescreveriam.

Em 2026-12-23 os fundos oficiais saíram de `environment/<área>/` para `assets/backgrounds/<região>/`
(`porto/`, `vale/`, `montanha/`, `povoado/`, `ocrida/`; `portao_p04/fundo.png` virou `porto/fundo_p04.png`). Os antigos
continuam arquivados aqui no caminho da tabela.

| Oficial (antigo está aqui) | Fundo novo (origem) | Estado |
|---|---|---|
| `environment/montanha_m/fundo_montanha.png` | `chatgpt/M/fundo_montanha.png` (640x384) | já arquivado |
| `environment/montanha_m/serras.png` | `chatgpt/M/serras.png` (640x300) | já arquivado |
| `environment/montanha_m/pinhal.png` | `chatgpt/M/pinhal.png` (640x170) | já arquivado |
| `environment/vale_v/fundo_vale.png` | `chatgpt/V/fundo_vale.png` (640x384) | já arquivado |
| `environment/vale_v/colinas.png` | `chatgpt/V/colinas.png` (640x204) | já arquivado |
| `environment/vale_v/bosque.png` | `chatgpt/V/bosque.png` (640x150) | já arquivado |
| `environment/cais_jogavel/ceu_mar.png` | `chatgpt/P/ceu_mar.png` (640x360) | já arquivado |
| `environment/cais_p01/muralhas.png` | `chatgpt/P/muralhas.png` (640x64) | já arquivado |
| `environment/praca_p03/fachadas.png` | `chatgpt/P/fachadas.png` (640x144) | já arquivado |
| `environment/portao_p04/fundo.png` | `chatgpt/P/fundo_p04.png` (640x768) | já arquivado |
| `environment/ocrida_o01/fundo_ocrida.png` | `chatgpt/O/fundo_ocrida.png` (640x360) | já arquivado |
| `environment/ocrida_o01/casario_o01.png` | `chatgpt/O/casario_o01.png` (640x220) | já arquivado |
| `environment/povoado_h/casario_rural.png` | `chatgpt/H/casario_rural.png` (640x144) | já arquivado |

## Fundos antigos de `assets/backgrounds/` (2026-12-23, sem substituto ainda)

Saíram da raiz de `assets/backgrounds/` para que a pasta tenha só os fundos novos. Estão em `backgrounds/` aqui.
As cenas que os usam abrem sem fundo até que sejam gerados de novo no caminho antigo: o pedido para o Codex está
em `assets/backgrounds/FALTA_GERAR.md`. `tools/environment/backgrounds.py` regrava os quatro do Castrum.

| Arquivo | Usado por |
|---|---|
| `backgrounds/cais_provisorio.png` (640x360) | `teste_hp.tscn`, `cais_provisorio.tscn`, `cais_provisorio_jogavel.tscn` |
| `backgrounds/l1_ceu_mar.png` (544x270) | `castrum_sancti_michaelis.tscn` |
| `backgrounds/l2_horizonte.png` (640x270) | `castrum_sancti_michaelis.tscn` |
| `backgrounds/l3_paisagem.png` (832x270) | `castrum_sancti_michaelis.tscn` |
| `backgrounds/l3_nevoa.png` (832x30) | `castrum_sancti_michaelis.tscn` |
