#!/usr/bin/env python3
"""Gera o mapa do Metroidvania-System (MetSys) do Prólogo: data/level/MapData.txt.

Lê as listas de gen_prologo_graybox.py (SALAS, CADEIA, LIGACOES_H, POCOS, ABERTURAS),
sem gerar as cenas. Cada módulo de 640x384 vira uma célula do MetSys.

- Camada 0 (Superfície): P01..O03 em fila, com o piso alinhado na linha 0.
- Camada 1 (Catacumbas): D01..D08, posições à mão em CATACUMBAS abaixo.
- Bordas: 0 parede, 1 passagem, -1 interno da sala. Passagens entre camadas
  (V03 -> D01) e o atalho D08 -> D01 não cabem em bordas e ficam de fora.

    python3 tools/levels/gen_prologo_metsys.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/level/MapData.txt"

spec = importlib.util.spec_from_file_location("graybox", ROOT / "tools/levels/gen_prologo_graybox.py")
gb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gb)

R, D, L, U = 0, 1, 2, 3
MOD_W, MOD_H = gb.MOD_W, gb.MOD_H
COR = {"P": "3a6ea5", "V": "4f8f5b", "M": "8a6d4b", "H": "b0803a", "O": "6a5acd", "D": "8a4a6b"}

# Canto superior esquerdo (coluna, linha) de cada sala das catacumbas, camada 1.
# Alinhado para os poços e as aberturas das paredes caírem em células vizinhas.
CATACUMBAS = {
    "D01": (0, -1), "D02": (1, 0), "D03": (2, 1), "D05": (3, 1),
    "D04": (2, 4), "D06": (0, 5), "D07": (1, 6), "D08": (2, 8),
}

dim = {sid: (ml, ma) for sid, _, ml, ma, _ in gb.SALAS}


def posicoes() -> dict[str, tuple[int, int, int]]:
    """sid -> (x, y, camada) do canto superior esquerdo."""
    pos, x = {}, 0
    for sid in gb.CADEIA:
        ml, ma = dim[sid]
        pos[sid] = (x, 1 - ma, 0)   # a linha 0 é a do piso
        x += ml
    for sid, (cx, cy) in CATACUMBAS.items():
        pos[sid] = (cx, cy, 1)
    return pos


def main() -> None:
    pos = posicoes()
    dono: dict[tuple[int, int, int], str] = {}
    for sid, (x0, y0, z) in pos.items():
        ml, ma = dim[sid]
        for dx in range(ml):
            for dy in range(ma):
                c = (x0 + dx, y0 + dy, z)
                assert c not in dono, f"{sid} sobrepõe {dono[c]} em {c}"
                dono[c] = sid

    borda = {c: [0, 0, 0, 0] for c in dono}
    vizinho = {R: (1, 0), D: (0, 1), L: (-1, 0), U: (0, -1)}
    for c, sid in dono.items():
        for lado, (dx, dy) in vizinho.items():
            if dono.get((c[0] + dx, c[1] + dy, c[2])) == sid:
                borda[c][lado] = -1

    def abre(c, lado, contra):
        viz = (c[0] + vizinho[lado][0], c[1] + vizinho[lado][1], c[2])
        if viz in dono and dono[viz] != dono[c]:
            borda[c][lado] = 1
            borda[viz][contra] = 1
            return True
        return False

    # Ligações horizontais: A.E com B.W, só nas linhas permitidas pela abertura.
    for a, b in gb.LIGACOES_H:
        xa, ya, za = pos[a]
        ml, ma = dim[a]
        permitidas = None
        ab = gb.ABERTURAS.get((a, "E"))
        if ab:
            permitidas = range(ab[0] // MOD_H, (ab[1] - 1) // MOD_H + 1)
        achou = False
        for dy in range(ma):
            if permitidas is not None and dy not in permitidas:
                continue
            achou |= abre((xa + ml - 1, ya + dy, za), R, L)
        assert achou, f"{a}.E nao encontra {b}.W"

    # Poços e subidas: borda de baixo de A com a de cima de B, quando alinhados.
    for a, xa, na, b, xb, nb, *_ in [(*p,) for p in gb.POCOS]:
        if pos[a][2] != pos[b][2]:
            print(f"fora das bordas (camadas diferentes): {a} -> {b}")
            continue
        ml, ma = dim[a]
        col = pos[a][0] + int(xa // MOD_W)
        c = (col, pos[a][1] + ma - 1, pos[a][2])
        if not abre(c, D, U):
            # poço que sobe (nível "acima"): B fica em cima de A
            c = (pos[a][0] + int(xa // MOD_W), pos[a][1], pos[a][2])
            if not abre(c, U, D):
                print(f"sem vizinho vertical: {a} -> {b}")
    print("fora das bordas (atalho): D08 -> D01")

    linhas = ["$ln;Superfície;Catacumbas"]
    for c in sorted(dono, key=lambda t: (t[2], t[1], t[0])):
        cor = COR[dono[c][0]]
        linhas.append(f"[{c[0]},{c[1]},{c[2]}]")
        linhas.append("%d,%d,%d,%d|%s,,,,||%s" % (*borda[c], cor, gb.caminho(dono[c])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(dono)} células, {len(pos)} salas")


if __name__ == "__main__":
    main()
