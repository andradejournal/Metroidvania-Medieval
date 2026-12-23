# IMAGO DEI — Registro de bugs

Diagnóstico realizado pelo agente `tester` em 22/12/2026.

## Bugs confirmados

| ID      | Severidade | Bug                                                                    | Status   |
| ------- | ---------- | ---------------------------------------------------------------------- | -------- |
| BUG-001 | Alta       | Cura gratuita pela Lasca do Gargano                                    | CORRIGIDO 23/12 |
| BUG-002 | Média      | Perda de inventário nas transições                                     | PENDENTE |
| BUG-003 | Média      | Jogo pausado após F10 durante transição                                | PENDENTE |
| BUG-004 | Alta       | Agachamento involuntário após esquiva nas plataformas finas do prólogo | CORRIGIDO 23/12 |
| BUG-005 | Média      | Agachamento involuntário por sobreposição dos botões de toque          | PENDENTE |

### BUG-001 — Cura gratuita pela Lasca do Gargano

- **Reprodução** — com 40 HP, equipar e desequipar a Lasca do Gargano três vezes.
- **Resultado observado** — HP aumenta de 40 para 50, 60 e 70. O máximo volta a 100 após desequipar.
- **Resultado esperado** — alternar o equipamento repetidamente não deve restaurar vida indefinidamente.
- **Causa** — o recálculo da vida máxima acrescenta o aumento ao HP atual a cada equipamento.
- **Código** — `scripts/player/player.gd:618–626`.
- **Correção proposta** — revisar o recálculo da vida atual e máxima para impedir a cura acumulada. Cobrir ciclos de equipamento em teste de regressão.
- **Corrigido em 23/12/2026** — `Player.refresh_stats()` não soma mais o aumento ao HP atual. Mudar o máximo não cura: com a vida cheia, Niketas continua cheio no novo máximo; ferido, mantém o HP atual (ao desequipar, só corta o que passar do máximo). Regressão: `scripts/debug/reliquia_vida_test.gd` (3 ciclos com 40 HP ficam em 40; com o código antigo o teste reproduz 50, 60 e 70).

### BUG-002 — Perda de inventário nas transições

- **Reprodução** — obter a chave da poterna na Fase Beta 1, voltar ao cais e retornar à fase pela passagem.
- **Resultado observado** — a chave desaparece do inventário.
- **Resultado esperado** — os itens adquiridos devem persistir entre as salas.
- **Causa** — a transição cria um jogador novo e restaura a vida, sem restaurar o inventário.
- **Código** — `scripts/core/scene_transition.gd:27–45,65–67`.
- **Correção proposta** — preservar o estado de inventário durante a transição e testar aquisição, ida e volta com a chave. Trata-se de uma limitação já documentada no projeto, confirmada pelo tester.

### BUG-003 — Jogo pausado após F10 durante transição

- **Reprodução** — iniciar a transição de P01 para P02 e pressionar F10 durante o fade.
- **Resultado observado** — a transição termina em P02 com `get_tree().paused == true` e o seletor da sala anterior destruído.
- **Resultado esperado** — o jogo deve continuar ativo após a transição.
- **Causa** — o seletor de salas permite abrir seu painel e pausar o jogo durante a troca de cena.
- **Código** — `scripts/ui/room_picker.gd:30–44`.
- **Correção proposta** — impedir a abertura do seletor enquanto `SceneTransition.busy` e testar F10 durante o fade.

### BUG-004 — Agachamento involuntário após esquiva

- **Reprodução** — na P02 (Armazéns), posicionar Niketas em `(83, 703.9252)`, olhando para a direita, e esquivar sem pressionar para baixo.
- **Resultado observado** — termina em `(156.3333, 703.9252)` no estado `CROUCH`, com intensidade de `move_down` igual a zero. A consulta de espaço livre encontra `Solido_2` e `Solido_3`, ambas plataformas unidirecionais na camada 1.
- **Resultado esperado** — retomar a locomoção em pé se houver espaço livre.
- **Causa** — o gerador marca a colisão como `one_way_collision`, porém deixa o corpo na camada 1 (mundo sólido). `Player.fits_at()` consulta essa camada e detecta a plataforma fina como teto, fazendo `DashState` entrar em `CROUCH` ao terminar a esquiva.
- **Código** — `tools/levels/gen_prologo_graybox.py:1239–1257`, `scripts/player/player.gd:499–512` e `scripts/player/states/dash_state.gd:40–46`.
- **Abrangência** — 20 ocorrências em uma travessia instrumentada com esquivas periódicas, em P02, P04, V02, V04, M01, M02, H02, H03, O01 e O03. Na travessia sem esquivas, foram observadas 45 aterrissagens e nenhum `CROUCH`.
- **Verificação da causa** — alterando somente em memória as plataformas unidirecionais de P02 para a camada 2, o mesmo teste terminou em `IDLE`, na mesma posição, com `can_stand=true` e sem colisões na consulta de espaço livre.
- **Validação em escala** — 154 plataformas finas do prólogo estavam fora da camada 2. Repetindo a travessia com esquivas e a camada corrigida em memória em cada sala, as ocorrências caíram de 20 para zero e as 30 passagens continuaram funcionando.
- **Observação visual** — os dois primeiros quadros de `niketas_land_d.png` mostram os joelhos dobrados, podendo aparentar agachamento durante a aterrissagem. Esse movimento pertence ao estado `LAND`.
- **Correção proposta** — definir a camada 2 nos corpos de plataformas finas pelo gerador, regenerar as cenas e verificar esquiva, passagem sob plataformas, queda voluntária por plataformas finas e travessia. Preservar os tetos sólidos que exigem agachamento.
- **Efeito adicional da mesma causa** — `Player.on_one_way_floor()` só reconhece a camada 2, então ↓ + pulo não descia pelas plataformas finas do prólogo.
- **Corrigido em 23/12/2026** — o gerador põe `collision_layer = 2` nas plataformas finas; as 24 salas foram regeneradas (154 plataformas na camada 2). Uma varredura de todos os pisos do prólogo não encontrou mais pontos alcançáveis onde Niketas não caiba em pé. Regressão: `scripts/debug/plataformas_finas_test.gd`.

### BUG-005 — Agachamento involuntário nos controles de toque

- **Reprodução** — com o controle de toque ativo, tocar uma vez em `(37,329)` ou `(67,329)`, na resolução interna de 640×360.
- **Resultado observado** — o primeiro toque ativa esquerda e baixo simultaneamente. O segundo ativa direita e baixo, também entrando em `CROUCH`.
- **Causa** — as áreas de colisão dos botões horizontais sobrepõem a área do botão de agachar.
- **Código** — `scripts/ui/touch_controls.gd:96–100,137–147`.
- **Correção proposta** — separar as áreas de toque e confirmar que um único toque horizontal não aciona `move_down`. Manter a possibilidade de combinações por toques independentes.

## Testes executados

| Teste | Resultado |
|---|---|
| Movimentação | 42/42 |
| Golpes especiais | 18/18 |
| Fase Beta 1 | 16/16 |
| Passagem | OK |
| Inventário | OK |
| Travessia do prólogo | 30 verificações OK |
| Caminhada P01 → O03 → P01 | 30 passagens OK |
| Dungeon | 7 passagens OK |

A cena interativa de HP também carregou em modo headless. Os testes existentes passaram, mas as três reproduções adicionais confirmaram os bugs listados acima.

## Em investigação

- Avisos de recursos e instâncias retidos no encerramento do Godot apareceram em seis testes. A existência de um vazamento durante o jogo ainda não foi confirmada.

O tester realizou esta rodada apenas como diagnóstico. As correções e os testes de regressão estão pendentes.
