#!/usr/bin/env python3
"""Promove peças do ChatGPT para as pastas oficiais e arquiva as antigas.

Para cada par (peça nova em assets/environment/chatgpt/<L>/, asset oficial que ela substitui):
  1. o asset oficial antigo vai para assets/assets_antigos/<mesmo caminho> (git mv; sem o .import);
  2. a peça nova é copiada para o caminho oficial, com o mesmo nome (o Godot reimporta).
As cenas e os geradores continuam apontando para o caminho oficial, então não mudam.
Peças novas sem equivalente antigo ficam em assets/environment/chatgpt/<L>/.
`ARQUIVAR` lista assets antigos que deixaram de ser usados (sem peça nova no lugar).
Rode de novo sem medo: o que já foi arquivado não é movido outra vez. Registro: assets/assets_antigos/LEIA-ME.md.
"""
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ENV = RAIZ / "assets/environment"
ANT = RAIZ / "assets/assets_antigos/environment"
CG = ENV / "chatgpt"

TROCAS = [  # (peça nova, asset oficial que ela substitui)
    ("P/barril", "props/cais_v3/barril"), ("P/cesto", "props/cais_v3/cesto_vazio"),
    ("P/caixa", "props/cais_v3/caixa_pequena"), ("P/corda", "props/cais_v3/corda_enrolada"),
    ("P/rede", "props/cais_v3/rede_enrolada"), ("P/carroca", "portao_p04/carroca"),
    ("P/marco", "portao_p04/marco"), ("P/banco", "praca_p03/banco"), ("P/nicho_mosaico", "praca_p03/nicho"),
    ("H/barraca", "props/cais_v3/barraca"), ("H/feixes_trigo", "povoado_h/trigal"),
    ("H/horta", "povoado_h/horta"), ("H/palheiro", "povoado_h/palheiro"), ("H/anfora_grande", "props/cais_v3/anfora"),
    ("V/carvalho", "vale_v/carvalho"), ("V/cipreste", "vale_v/cipreste"),
    ("V/arbusto", "vale_v/arbusto_a"), ("V/arbusto", "vale_v/arbusto_b"),
    ("V/samambaia", "vale_v/samambaia"), ("V/pedra_m", "vale_v/pedra_b"),
    ("V/pedra_p", "vale_v/pedra_a"), ("V/pedra_p", "vale_v/pedra_c"), ("V/cruz_pedra", "vale_v/cruz"),
    ("V/coluna_quebrada_a", "vale_v/coluna_quebrada"), ("V/capitel", "vale_v/capitel"), ("V/juncal", "vale_v/juncos"),
    ("M/terracos_m01", "montanha_m/terracos"), ("M/portal_antigo", "montanha_m/portal"),
    ("M/paredao", "../backgrounds/montanha/paredao"), ("M/pedregulhos_g", "montanha_m/pedregulhos"),
    ("D/porta_cela", "catacumbas_a06/cela_porta"), ("D/grade_cela", "catacumbas_a06/cela"),
    ("D/altar_ritual", "catacumbas_a06/mesa_ritual"),
    ("O/fiale", "ocrida_o02/fiale_o02"), ("O/nave_o03", "../backgrounds/ocrida/nave_o03"),
]
ARQUIVAR = ["catacumbas_a06/manuscritos", "ocrida_o03/tapete_o03", "ocrida_o03/templon_o03",
            "ocrida_o03/candelabro", "ocrida_o03/corrente_o03", "ocrida_o03/polykandelon", "ocrida_o03/proskynetarion"]


def git(*a: str) -> None:
    subprocess.run(["git", *a], cwd=RAIZ, check=True, capture_output=True)


def rotulo(rel: str) -> str:
    """Caminho do asset oficial a partir de assets/ (fundos ficam em backgrounds/, o resto em environment/)."""
    return rel[3:] if rel.startswith("../") else "environment/" + rel


def arquiva(rel: str) -> bool:
    origem, destino = ENV / (rel + ".png"), ANT / (rel + ".png")
    if not origem.exists() or destino.exists():
        return False
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        git("mv", str(origem), str(destino))
    except subprocess.CalledProcessError:
        shutil.move(origem, destino)
    imp = Path(str(origem) + ".import")
    if imp.exists():
        try:
            git("rm", "-qf", str(imp))
        except subprocess.CalledProcessError:
            imp.unlink()
    return True


def main() -> None:
    (RAIZ / "assets/assets_antigos").mkdir(parents=True, exist_ok=True)
    (RAIZ / "assets/assets_antigos/.gdignore").write_text("", encoding="utf-8")   # o Godot não importa nem exporta
    linhas = []
    for novo, oficial in TROCAS:
        fonte = CG / (novo + ".png")
        if not fonte.exists():
            print("sem peça nova:", novo)
            continue
        moveu = arquiva(oficial)
        destino = ENV / (oficial + ".png")
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fonte, destino)
        linhas.append(f"| `{rotulo(oficial)}.png` | `chatgpt/{novo}.png` | {'arquivado' if moveu else 'já arquivado'} |")
    sem = []
    for rel in ARQUIVAR:
        if arquiva(rel):
            sem.append(f"| `{rotulo(rel)}.png` | (sem peça nova: o atlas já traz isto pintado) |")
    doc = RAIZ / "assets/assets_antigos/LEIA-ME.md"
    doc.write_text(
        "# Assets antigos\\n\\n".replace("\\n", "\n")
        + "Versões anteriores dos assets de cenário, trocadas pelas peças do ChatGPT (fluxo: ChatGPT gera, o Claude\n"
        "analisa e edita, aplica no asset). A pasta tem `.gdignore`: o Godot não importa nem exporta. O caminho dentro de\n"
        "`assets_antigos/` repete o caminho oficial em `assets/`; para voltar a um antigo, mova-o de volta.\n\n"
        "As peças novas ficam no **mesmo caminho e nome** do antigo, então as cenas e os geradores não mudaram.\n"
        "Atenção: os geradores JS/Python de `tools/sprites/` que escreviam os antigos (por exemplo `vale_v.js`,\n"
        "`povoado_h.js`, `montanha_m.js`) **sobrescreveriam** as peças novas se rodassem de novo.\n\n"
        "## Substituídos\n\n| Oficial (antigo está aqui) | Peça nova (origem) | Estado |\n|---|---|---|\n"
        + "\n".join(linhas) + "\n\n## Arquivados sem substituto\n\n| Antigo | Motivo |\n|---|---|\n" + "\n".join(sem) + "\n",
        encoding="utf-8")
    print(len(linhas), "trocas;", len(sem), "arquivados sem substituto")


if __name__ == "__main__":
    main()
