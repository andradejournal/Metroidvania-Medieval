# Arte experimental: laboratório de personagens

Esta pasta serve para **testes criativos de arte de personagem, mais trabalhada**
que o pipeline oficial em ASCII. Aqui trabalham o dono do projeto, o Codex e o
Claude, mas só quando o dono pede.

**Nada daqui é arte oficial.** O jogo não usa estes arquivos.

## Regras

1. **Só se mexe aqui com permissão explícita do dono do projeto.** Isso vale
   para qualquer agente (Claude, Codex ou outro), mesmo que outra tarefa
   pareça pedir.
2. **O fluxo não é de mão dupla.** Uma sessão aberta aqui não edita nada fora
   desta pasta: nem `assets/`, nem `tools/`, nem `scenes/`, nem `docs/`, nem a
   paleta. Pode ler o projeto inteiro como referência.
3. O `.gdignore` faz o Godot ignorar a pasta: nada aqui é importado nem entra
   no build. Não o remova.
4. **O estilo é livre.** Pode desenhar à mão, usar Aseprite, gerar imagens,
   usar mais cores que a paleta, outra resolução ou outro número de frames.
   Toda divergência das regras oficiais (`docs/ART_DIRECTION.md`,
   `tools/lib/palette.py`) deve ficar anotada nas notas da versão.
5. **Promover para oficial é decisão do dono.** Quando uma versão for aprovada,
   uma sessão do projeto principal a converte para o pipeline oficial
   (paleta, proporções, `assets/`). Ninguém copia daqui para `assets/` por conta própria.

## Organização

```
arte_experimental/
├── personagens/<nome>/     um personagem por pasta
│   ├── v01_<ideia>.png     versões numeradas: nunca sobrescreva, crie v02, v03...
│   ├── v01_<ideia>/        (opcional) frames, camadas, .aseprite, scripts
│   └── NOTAS.md            registro das versões
└── referencias/            referências visuais (com fonte anotada)
```

Cada entrada em `NOTAS.md` registra a data, a versão, a ferramenta ou modelo
usado, o que se tentou, o que diverge da direção oficial e o veredito
(`testando`, `descartado` ou `candidato`).

## Contexto útil (só leitura)

- Lore e direção de arte: `docs/ART_DIRECTION.md`
- Sprites oficiais atuais (rascunho): `assets/characters/`, `assets/enemies/`
- Fonte ASCII dos sprites oficiais: `tools/sprites/`
- Escala oficial: interno 480x270, personagens com cerca de 38 a 46 px, origem nos pés
