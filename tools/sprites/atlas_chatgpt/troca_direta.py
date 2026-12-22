#!/usr/bin/env python3
"""Troca direta: cada asset oficial recebe a peça do ChatGPT correspondente, no MESMO tamanho de quadro.

A peça nova é reduzida para caber no quadro do antigo (sem esticar: mantém a proporção) e encostada
embaixo e no centro ("pe") ou em cima ("topo", para o que fica pendurado). Como o quadro não muda,
as cenas e os geradores não mudam: só o PNG. O antigo vai para assets/assets_antigos/ (promove.arquiva).
Pares com proporção muito diferente (> LIMITE) ficam de fora e saem na lista do fim.
Prancha antes/depois: assets/assets_antigos/troca_direta.png.

    python3 tools/sprites/atlas_chatgpt/troca_direta.py [--testar]   # --testar: só a prancha, sem trocar
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import json  # noqa: E402

from processa_atlas import recorta  # noqa: E402
from promove import ANT, CG, ENV, RAIZ, arquiva  # noqa: E402


def fonte_alta(nova: str) -> Image.Image | None:
    """A peça recortada de novo da imagem original do ChatGPT (resolução cheia), pela caixa do catálogo."""
    letra, nome = nova.split("/")
    for cat in (CG / letra).glob("*.json"):
        dados = json.loads(cat.read_text(encoding="utf-8"))
        for p in dados["pecas"]:
            if p["arquivo"] == nome + ".png":
                return recorta(Image.open(RAIZ / dados["origem"]).convert("RGB"), p["caixa_origem"])
    return None


def na_paleta(img: Image.Image, ref: Image.Image) -> Image.Image:
    """Quantiza `img` (RGBA) nas cores da peça reduzida `ref` (a paleta do atlas), sem dither."""
    cores = sorted({c[:3] for c in ref.get_flattened_data() if c[3]})[:256]
    pal = Image.new("P", (1, 1))
    plano = [v for c in cores for v in c]
    pal.putpalette(plano + plano[-3:] * (256 - len(cores)))
    q = img.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGBA")
    q.putalpha(img.getchannel("A"))
    return q

LIMITE = 0.30
PARES = [  # (asset oficial, peça do ChatGPT, âncora)
    ("catacumbas_a06/argola", "D/argola", "pe"), ("catacumbas_a06/cranios", "D/cranios", "pe"),
    ("catacumbas_a06/ossos", "D/ossos", "pe"), ("catacumbas_a06/palha", "D/palha", "pe"),
    ("catacumbas_a06/trapo", "D/trapo", "topo"), ("catacumbas_a06/estandarte", "D/estandarte", "topo"),
    ("catacumbas_a06/arco", "D/arco_aberto", "pe"), ("catacumbas_a06/arcada_fundo", "D/arco_cego", "pe"),
    ("catacumbas_a06/nicho", "D/arco_nicho", "pe"), ("catacumbas_a06/ossario", "D/nicho_ossuario", "pe"),
    ("catacumbas_a06/deposito", "D/nicho_potes", "pe"),
    ("montanha_m/arvore_seca", "M/arvore_seca", "pe"), ("montanha_m/pinheiro", "M/pinheiro_alto", "pe"),
    ("montanha_m/pinheiro_b", "M/pinheiro_medio", "pe"), ("montanha_m/pedra_fria_a", "M/pedra_p_a", "pe"),
    ("montanha_m/pedra_fria_b", "M/pedra_m_a", "pe"), ("montanha_m/capim_ralo", "M/capim_a", "pe"),
    ("montanha_m/zimbro", "M/arbusto", "pe"), ("montanha_m/farrapo", "M/pano_caido", "topo"),
    ("vale_v/tambor", "V/base_coluna", "pe"), ("vale_v/mureta", "V/muro_baixo", "pe"),
    ("vale_v/pedras_secas", "V/pedras_musgo", "pe"), ("vale_v/tufo_a", "V/capim_a", "pe"),
    ("vale_v/tufo_b", "V/capim_b", "pe"), ("vale_v/arvore_b", "H/laranjeira", "pe"),
    ("povoado_h/janela_rural", "H/janela_rural", "pe"), ("povoado_h/porta_rural", "H/porta_arco", "pe"),
    ("praca_p03/fardos", "H/fardos_pano", "pe"), ("praca_p03/bau", "P/caixa", "pe"),
    ("cais_p02/prateleira_a", "P/prateleira_a", "pe"), ("cais_p02/prateleira_b", "P/prateleira_b", "pe"),
    ("cais_p02/janela", "P/janela_armazem", "pe"), ("cais_p02/portal", "P/arco_armazem", "pe"),
    ("portao_p04/torre", "P/torre_portao", "pe"),
    ("props/cais_v3/sacos_empilhados", "V/sacos", "pe"), ("props/cais_v3/caixas_empilhadas", "V/caixas", "pe"),
    ("props/cais_v3/barril_deitado", "V/barris", "pe"), ("props/cais_v3/barco", "P/barco_pequeno", "pe"),
    ("props/cais_v3/anfora_oliveira", "O/candelabro", "pe"),
]
# Vistos na prancha e recusados: a mureta é bloco de colisão (topo tem de ser reto) e a torre da P04
# já traz a passagem do portão embaixo, que a cena desenha à parte. A ânfora era só um par de teste.
NAO = {"props/cais_v3/anfora_oliveira", "vale_v/mureta", "portao_p04/torre"}
# Proporção diferente, mas a peça nova cabe bem no quadro (mais fina ou mais baixa que o antigo).
FORCA = {"montanha_m/pinheiro", "montanha_m/pinheiro_b", "montanha_m/pedra_fria_b", "montanha_m/capim_ralo",
         "catacumbas_a06/cranios", "catacumbas_a06/palha"}
AMPLIA_MAX = 1.25   # mais que isso o pixel da peça nova fica grosso demais ao lado do resto


def encaixa(nova: Image.Image, w: int, h: int, ancora: str) -> Image.Image:
    k = min(w / nova.width, h / nova.height)
    nw, nh = max(1, round(nova.width * k)), max(1, round(nova.height * k))
    pm = Image.new("RGBA", nova.size)
    pm.paste(nova, (0, 0))
    peca = pm.resize((nw, nh), Image.BOX if k < 1 else Image.NEAREST)
    a = peca.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    peca.putalpha(a)
    quadro = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    quadro.paste(peca, ((w - nw) // 2, h - nh if ancora == "pe" else 0), peca)
    return quadro


def main() -> None:
    testar = "--testar" in sys.argv
    feitos, fora, linhas = [], [], []
    for oficial, nova, ancora in PARES:
        if oficial in NAO:
            continue
        caminho = ENV / (oficial + ".png")
        antigo_arq = ANT / (oficial + ".png")
        fonte = CG / (nova + ".png")
        if not fonte.exists():
            fora.append((oficial, nova, "peça nova não existe"))
            continue
        base = antigo_arq if antigo_arq.exists() else caminho
        if not base.exists():
            fora.append((oficial, nova, "oficial não existe"))
            continue
        velho = Image.open(base).convert("RGBA")
        reduzida = Image.open(fonte).convert("RGBA")
        novo = fonte_alta(nova) or reduzida
        dif = abs((novo.width / novo.height) / (velho.width / velho.height) - 1)
        if dif > LIMITE and oficial not in FORCA:
            fora.append((oficial, nova, f"proporção {dif:.0%} diferente"))
            continue
        k = min(velho.width / novo.width, velho.height / novo.height)
        if k > AMPLIA_MAX:
            fora.append((oficial, nova, f"teria de ampliar {k:.1f}x"))
            continue
        res = na_paleta(encaixa(novo, velho.width, velho.height, ancora), reduzida)
        feitos.append((oficial, nova, velho, res))
        if not testar:
            arquiva(oficial)
            res.save(caminho)
            linhas.append(f"| `environment/{oficial}.png` | `chatgpt/{nova}.png` (encaixada em {velho.width}x{velho.height}) | troca direta |")
    # Prancha antes/depois em 2x.
    alt = sum(max(v.height, 24) * 2 + 8 for _, _, v, _ in feitos) + 8
    larg = max([v.width * 4 + 40 for _, _, v, _ in feitos] + [400])
    pr = Image.new("RGBA", (larg + 200, alt), (40, 36, 52, 255))
    d = ImageDraw.Draw(pr)
    y = 4
    for oficial, nova, v, r in feitos:
        d.text((4, y), oficial.split("/")[-1], fill=(230, 230, 230))
        pr.paste(v.resize((v.width * 2, v.height * 2), Image.NEAREST), (200, y), v.resize((v.width * 2, v.height * 2), Image.NEAREST))
        pr.paste(r.resize((r.width * 2, r.height * 2), Image.NEAREST), (220 + v.width * 2, y), r.resize((r.width * 2, r.height * 2), Image.NEAREST))
        y += max(v.height, 24) * 2 + 8
    ANT.parent.mkdir(parents=True, exist_ok=True)
    pr.save(ANT.parent / "troca_direta.png")
    if linhas:
        doc = ANT.parent / "LEIA-ME.md"
        texto = doc.read_text(encoding="utf-8")
        if "## Troca direta" not in texto:
            texto += "\n## Troca direta (mesmo quadro do antigo)\n\n| Oficial | Peça nova | Modo |\n|---|---|---|\n"
        doc.write_text(texto + "\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{len(feitos)} trocas{' (teste)' if testar else ''}")
    for o, n, m in fora:
        print("  fora:", o, "<-", n, "|", m)


if __name__ == "__main__":
    main()
