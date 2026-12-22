# IMAGO DEI — Level design da Fase Beta 1

**Fase Beta 1: O Cais e a Muralha.** Primeira fase jogável para testar o jogo de ponta a ponta:
entrada, exploração com retorno, chave-fechadura, chefe e fim. Usa o que já existe no
Niketas (Beta 0.1) e marca o que falta. Rascunhos em `docs/level_design/`.

Esta é uma proposta de desenho, não uma especificação fechada. Os números são hipóteses
para o primeiro teste.

---

## 1. Análise: princípios de level design de metroidvanias

Referências usadas: *Symphony of the Night* (castelo interligado), *Hollow Knight*
(cidade-hub com ramificações), *Blasphemous* (escala e tom mais próximos do projeto:
santuários de oração como pontos de descanso, subida por bordas). Os princípios abaixo são
práticas comuns do gênero, não fórmulas de um jogo só.

| Princípio | O que faz num metroidvania | Regra para o IMAGO DEI |
|---|---|---|
| **Hub e ramificações** | Um ponto central conhecido, de onde partem caminhos. O jogador sempre sabe onde está. | O **Oratório do Cais (H)** é o hub. Todo retorno passa por ele. |
| **Chave-fechadura** | Uma porta que pede um item achado em outro lugar. Cria o motivo para explorar e voltar. | O **Portão da Poterna** pede a Chave, que só está na cisterna. |
| **Chave-habilidade** | Um caminho que só se abre com um movimento novo. Obriga a voltar com o poder. | Adiada. O kit atual (esquiva, escada, borda, parry) ainda não tem uma habilidade de desbloqueio. Ver §4. |
| **Ensinar, testar, virar** | Mostrar a regra num espaço seguro, cobrar em seguida, complicar depois. Sem texto de tutorial. | O parry é ensinado no S2 contra um Reanimado isolado, testado no M2 com dois inimigos e virado na Arena. |
| **Descanso espaçado** | Pontos de descanso a cada 2 a 3 telas, para o retorno não virar castigo. | Oratórios em H, C3 e M2. Nenhum trecho passa de 3 telas sem um deles. |
| **Atalho de volta (loop)** | Após pegar um item, abrir um caminho de volta mais curto. Cada ida vira também volta. | O **Poço** sobe da Sala da Chave (C3) de volta à superfície (S2). |
| **Leitura pelo cenário** | O jogador descobre o caminho pela luz, pela cor e pela forma, não pelo texto. | Luz dourada do oeste marca o caminho principal. A cisterna é escura, com velas como migalhas. Bordas altas têm aresta clara. |
| **Ritmo: tensão e alívio** | Sala de perigo seguida de sala calma. Sem duas salas difíceis seguidas. | Sequência: S2 (combate) → S3 (plataforma) → H (alívio) → M1 (combate) → M2 → H → C-cisterna (ritmo lento) → Arena. |
| **Sem beco sem saída** | O jogador nunca fica preso sem poder seguir. Item importante não pode ser perdido. | Queda no abismo volta ao marco antes do vão. A chave fica no altar e não se perde. A cisterna é acessível desde o hub, então a chave nunca fica fora de alcance. |
| **Opcional com recompensa** | Um desvio que exige habilidade ou exploração e dá algo útil. | O **Relicário (C4)** dá +10 de vida máxima. Fica atrás de uma borda alta. |

### Conclusões da análise

1. **Uma fase de teste precisa de um loop.** Só com caminho linear, o teste não mostra se o
   jogador entende o mapa nem se o retorno é cansativo. Por isso a Fase Beta 1 tem um
   Portão que obriga a voltar.
2. **O primeiro teste deve medir o jogador, não o código.** Os dados que importam são onde
   ele morre, quanto tempo leva até achar a chave e se entende o parry sem texto (§5).
3. **O estilo do projeto ajuda o level design.** A regra da direção de arte (luz oblíqua do
   oeste, contraluz de 1 px) pode indicar o caminho. A regra de "nenhum fundo mais escuro que
   os personagens" limita o escuro da cisterna. Ele precisa de luz própria (velas), não de fundo
   apagado.

---

## 2. Fase Beta 1: descrição

**Nome:** O Cais e a Muralha. Apúlia, 1064.
**Tempo de referência:** 25 a 35 min na primeira vez (hipótese); 10 min para quem já conhece.
**Escopo:** 6 salas na superfície, 4 na cisterna e 1 arena. Tudo em telas de 640x360, o padrão do
projeto. A grade usa a tela como célula.

**Premissa:** Niketas desembarca no cais de São Miguel com Eirene e Anselmo. Ele precisa chegar
ao Portão da Poterna, na muralha do Castrum. O portão está trancado. A chave, segundo Theodoros,
está "com quem desceu à cisterna".

### 2.1 Mapa de salas (grade)

Cada caixa é uma tela (640x360). Colunas de 0 a 5 na horizontal. Linhas: **-1** = muralha
(360 px acima do cais), **0** = cais (chão em y = 288), **1** = cisterna (360 px abaixo).

```
            col 0       col 1       col 2       col 3       col 4        col 5
linha -1                            (vazio)     M1 Escada   M2 Passarela  Arena do
                                                 ↑           + Oratório 2  Guardião
                                                 |           ║ Portão ──── (chefe)
linha  0    S1 Desemb.  S2 Degraus  S3 Abismo   H Oratório
                 ─────────  ──────────  ─────────     │
                                                       ▼ escada
linha  1    C4 Relicário C3 Sala da   C2 Passagem  C1 Entrada
            (opcional)   Chave (altar) baixa       da cisterna
                 ▲ bloco     ▲ poço ↑ (atalho)
                 alto        └──── para S2
```

Legenda (no desenho em `docs/level_design/beta1_mapa_salas.svg`):
- Dourado: oratório (ponto de descanso e de retorno).
- Vermelho: sala com inimigos obrigatórios.
- Verde: item ou recompensa.
- Roxo: chefe.
- Tracejado: conexão opcional ou atalho.

### 2.2 Salas

| ID | Sala | Grade | Função | Inimigos | Itens / pontos |
|---|---|---|---|---|---|
| **S1** | Desembarque | 0,0 | Ensinar andar, pular e conversar. Sem perigo. | nenhum | Eirene (guia: oratório), Anselmo (manuscrito sobre o Castrum) |
| **S2** | Degraus | 1,0 | Ensinar pulo em 3 degraus (16, 32 e 48 px) e **parry**. | Reanimado ×1, isolado | Pão de cevada (cura 10) no topo do último degrau |
| **S3** | Abismo | 2,0 | Plataforma suspensa sobre o vão. Cair volta ao marco antes do vão (−15 de vida). | nenhum (perigo do chão) | nenhum |
| **H** | Oratório do Cais | 3,0 | **Hub.** Descanso e cura. Theodoros dá a pista da chave. Escada para cima (M1) e para baixo (C1). | nenhum | Oratório 1 |
| **M1** | Escadaria da Muralha | 3,−1 | Subida vertical. Ensinar **borda** (bloco alto) e combate em degraus. | Devotano ×2 (flagelo, alcance: testa esquiva) | Ramo de arruda (cura 25) em nicho da escada |
| **M2** | Passarela | 4,−1 | Duas patrulhas juntas. Chegar ao Portão. | Reanimado ×2 (patrulha) | **Oratório 2** antes do Portão |
| **P** | Portão da Poterna | borda 4|5 | **Trancado.** Abre com a Chave da poterna. Com a chave, vira o caminho para a arena. | — | Inscrição grega: "a chave desceu" |
| **A** | Arena do Guardião | 5,−1 | Chefe da fase. Sem saída até vencer. | Guardião (Reanimado elite) | Fim da Beta 1 |
| **C1** | Entrada da cisterna | 3,1 | Primeiro contato no escuro. Velas guiam para a esquerda. | Reanimado ×1 (sem luz própria, só velas) | Ramo de arruda (cura 25) |
| **C2** | Passagem baixa | 2,1 | Corredor com vão de 44 px (em pé não passa). Ensinar **agachar**. | Devotano ×1 na saída | nenhum |
| **C3** | Sala da Chave | 1,1 | Pedestal com a **Chave da poterna** guardado por dois Devotanos. Oratório escondido no altar. | Devotano ×2 | **Chave da poterna**, **Oratório 3** (altar), **Poço** de subida |
| **C4** | Relicário | 0,1 | Opcional. Só se alcança subindo uma borda alta a partir de C3. | nenhum | **Lasca da gruta do Gargano** (+10 de vida máxima) |

**Poço (atalho C3 → S2):** escada vertical de C3 até o Degraus (S2). Não exige
desbloqueio. Serve para o jogador voltar à superfície sem refazer C2 e C1.

### 2.3 Fluxo recomendado (primeira vez)

Os jogadores podem seguir outra ordem. Este é o caminho que o desenho deve sugerir.

```
S1 → S2 (parry) → S3 (abismo) → H ──┬─► M1 → M2 → P (trancado: "a chave desceu")
                                    │
                                    └─► C1 → C2 → C3 (CHAVE) ─┬─► C4 (opcional)
                                                              │
                                                              └─► Poço → S2 → S3 → H
                                                                          → M1 → M2 → P (abre)
                                                                                      → A (chefe) → FIM
```

Ou seja: **o Portão é a primeira porta fechada, e a chave está na cisterna**. O jogador
volta pelo caminho mais curto que o Poço permite. A ida à cisterna é a parte exploratória.

### 2.4 Desbloqueios e portas

| Porta | Tipo | Como abre | Por que aqui |
|---|---|---|---|
| Portão da Poterna (P) | **Chave-fechadura** | Chave da poterna (C3) | Obriga a explorar a cisterna antes do chefe. |
| Passagem baixa (C2) | Habilidade já existente | Agachar | Não é porta. É teste de leitura: o teto precisa ser visível. |
| Bloco alto (C4) | Habilidade já existente | Agarrar a borda | Opcional, recompensa a exploração. |
| Arena (A) | Chefe | Vencer o Guardião | Fecha a fase. |

**Portas futuras (fora da Beta 1):** a fase deixa um espaço reservado no M2, com um degrau
alto que a habilidade futura (escalada de parede ou pulo duplo) abriria até um atalho para o
Castrum. Na Beta 1 esse degrau é só decoração, com aresta clara como pista.

### 2.5 Inimigos e encontros

| Inimigo | Estado no código | Uso na Beta 1 |
|---|---|---|
| Soldado reanimado | **Pronto**: IA com patrulha, perseguição, ataque com aviso de 0,55 s, parry e desequilíbrio. 40 de vida. | S2, M2, C1 |
| Devotano penitente | **Falta IA.** Hoje só existe a pose estática. | M1, C2, C3. Na build: Reanimado com IA, como provisório. |
| Guardião (elite) | **Parcial.** Na build: Reanimado com 120 de vida e 22 de dano. Sem fases nem investida novas. | A |

**Regra de encontro:** nenhuma sala tem mais de 2 inimigos ao mesmo tempo. Quem aprende o
parry no S2 tem de aplicá-lo no M2, não no chefe.

### 2.6 Chefe: Guardião do Portão

- **Vida:** 120 (três vezes um Reanimado comum).
- **Ataques** (aviso legível de 0,55 s, como o Reanimado): corte horizontal; investida curta
  de dois golpes; e, abaixo de metade da vida, um golpe em arco que obriga a pular ou esquivar.
- **Teste principal:** o parry. Defender um golpe abre uma janela de contra-ataque
  (dano ×1,5). A arena não tem saída nem recuo, então o jogador tem que enfrentar o padrão.
- **Ponto de descanso:** Oratório 2 fica a uma sala da arena. Morrer no chefe volta a ele.

### 2.7 Itens e recompensas

| Item | Onde | Função | Já existe no código? |
|---|---|---|---|
| Pão de cevada | S2 | cura 10 | sim (`data/items/`) |
| Ramo de arruda ×2 | M1, C1 | cura 25 | sim |
| Chave da poterna | C3 | abre o Portão | sim (sem o gatilho do portão) |
| Lasca da gruta do Gargano | C4 | +10 de vida máxima | sim (modifier) |

Nenhuma arma nova na Beta 1. O Niketas já começa com Spathion e Klibanion, então o objetivo
é só o combate e a exploração.

### 2.8 Pontos de descanso

Oratórios 1 (H), 2 (M2), 3 (C3). Distância máxima sem descanso: S1 → H (3 telas, sem perigo
até o S2). Cisterna: C1 → C3 (2 telas, com Reanimado e Devotanos). Sem duas salas de perigo
seguidas sem descanso entre elas.

### 2.9 Leitura do cenário (pistas visuais)

- **Caminho principal:** luz dourada do oeste, a mesma do cais. Tudo que é caminho tem luz.
- **Bordas altas:** aresta do bloco em tom mais claro (a borda é a pista).
- **Cisterna:** escura, com velas em intervalos regulares para guiar. Sem luz não há pista,
  e a regra de valor da direção de arte (§4) vale: a luz vem das velas, não de um fundo apagado.
- **Portão:** arco pleno com inscrição grega. É a única porta da fase com pista escrita.
- **Passagem baixa:** teto mais baixo e uma sombra no chão, para o jogador entender que precisa agachar.

### 2.10 Dependências: o que já existe e o que falta

**Já existe (Beta 0.1):** movimento, combo, esquiva, defesa e parry; escada; borda; plataforma
fina; passagem baixa (teto); abismo (`KillZone`); oratório (cura e retorno); NPC com diálogo
(`Interactable`); Reanimado com IA; itens de exemplo.

**Falta para a Beta 1:**

1. **Câmera vertical.** O mundo atual tem uma tela de altura. M1, a muralha e a cisterna
   exigem câmera que sobe e desce (já registrado em `contexto/projeto/PROGRESS.md`).
2. **Múltiplas salas ou mundo grande.** O `cais_jogavel` é um mundo de 1920x360. A Beta 1 precisa
   de algo maior (ou de transições entre salas). É preciso decidir o formato.
3. **Gatilho do Portão.** O portão precisa ler a Chave. Hoje o `Player` ainda não usa o
   `Inventory` (`contexto/projeto/PROGRESS.md`). Esta é a ligação que falta.
4. **IA do Devotano.** Ou uma IA nova, ou o Reanimado com outro visual.
5. **Guardião:** parâmetros e fases do chefe.
6. **Cisterna e muralha:** arte nova (ASSET_LIST ainda não tem essas áreas). O cais atual
   é reaproveitado para S1 a S3 e H.

---

## 3. Perguntas de teste

Para testar a fase com pessoas. Cada pergunta diz o que observar e o que indicaria um problema.

1. **O parry é descoberto no S2 sem texto?** Problema: se o jogador só erra ou só esquiva
   o tempo todo, o aviso de 0,55 s não está legível.
2. **A borda do M1 é vista como borda?** Problema: se o jogador tenta pular no bloco e cai várias
   vezes, a aresta clara não basta.
3. **A passagem baixa (C2) é lida como passagem?** Problema: se o jogador não agacha,
   o teto não está comunicando.
4. **O jogador acha a chave sem ajuda?** Medir o tempo entre "entrar na cisterna" e
   "pegar a chave". Acima de 10 min sem ajuda, a cisterna pede mais pistas (velas ou fala de Theodoros).
5. **Quantas vezes o jogador passa pelo Portão sem a chave e volta?** Se ele nunca sabe
   o que fazer, a inscrição não funciona.
6. **Onde ele morre?** Registrar a sala de cada morte. O pico em uma sala indica dificuldade
   ou leitura ruim naquela sala.
7. **O retorno pelo Poço é usado?** Se o jogador refaz C2 e C1 em vez de usar o Poço, o
   atalho não está visível.
8. **A cisterna é legível?** Se o jogador confunde inimigos com o fundo, a luz das velas
   precisa de mais contraste.
9. **Existe soft-lock?** Testar: cair no abismo, morrer em C3 com a chave, morrer no
   Guardião. Nenhum estado pode impedir de terminar a fase.

**Como medir:** sem telemetria no projeto, o primeiro teste pode ser feito com observação
direta e anotação de sala, tempo e morte. Telemetria simples (contar mortes e tempos por sala)
é o próximo passo técnico, se o teste mostrar que é preciso.

---

## 4. Decisões em aberto

- **Habilidade de desbloqueio.** A Beta 1 não tem uma. Uma habilidade simples (escalada de
  parede ou pulo duplo) abriria o atalho do M2. Fica para a Beta 2, para não atrasar o primeiro teste.
- **Formato do mundo.** Um mundo único (como o `cais_jogavel`) ou salas separadas com transição.
  Mundo único é mais simples para a câmera; salas separadas são mais próximas do gênero. A decisão
  muda a implementação, não o desenho.
- **Guardião:** um chefe com fases, ou um Reanimado mais forte com um padrão novo.

---

## 5. Rascunhos

- `docs/level_design/beta1_mapa_salas.svg`: grade de salas, conexões, portas, pontos de descanso e atalho.
- `docs/level_design/beta1_corte_lateral.svg`: corte lateral alinhado em x com o mapa. Superfície,
  muralha e cisterna, com alturas, plataformas, portão e chefe.

Os desenhos são esquemáticos. No corte, 1 tela de 640 px do mundo vira 192 px no desenho.
Não são arte final.

---

## 6. Estado da build (2026-12-21)

Fase montada em `scenes/environments/fase_beta1.tscn`, gerada por `tools/levels/gen_fase_beta1.py`.
Coordenadas em pixels do mundo, como no corte. Teste automático: `scripts/debug/fase_beta1_test.gd`
(16 verificações, todas passando).

Diferenças em relação ao desenho:
- **Passagem baixa (C2):** vão de 44 px, como no cais (o desenho dizia 110 px, mas em pé o Niketas passaria).
- **Abismo:** o marco de retorno fica antes do vão (x 1340), não no oratório.
- **Devotanos:** usam o Reanimado com IA até o Devotano ter a sua.
- **Guardião:** Reanimado com 120 de vida e 22 de dano. Sem fases.
- **Portão:** fechado por uma coluna simples de pedra. Abre quando o Niketas chega com a chave.

Pendências desta build:
- [ ] A arena não fecha atrás do jogador. Hoje o Guardião pode ser deixado para trás.
- [ ] Fundo: o céu só aparece na altura do cais. Acima da passarela fica escuro.
- [ ] Arte da cisterna e da muralha é provisória (blocos de cantaria e fundo de cor chapada).
- [ ] Testado por máquina e por captura. Ainda não foi jogado por uma pessoa.
