#!/usr/bin/env python3
"""Transforma um atlas do ChatGPT (peças sobre magenta) em PNGs de asset.

Passos (contexto/arte/ESPECIFICACAO_IMAGENS_CHATGPT.md, parte B):
  1. acha as peças (componentes ligados fora do magenta, com folga para juntar partes);
  2. recorta e tira o magenta e o halo rosado das bordas (transparência real);
  3. reduz à grade de arte por escala dada (arte_px por px da imagem), com média de caixa;
  4. quantiza numa paleta única por atlas (<= N cores, sem dither), alfa binário;
  5. grava assets/environment/chatgpt/<letra>/<atlas>_NN.png, um catálogo JSON e uma prancha.

Uso: python3 tools/sprites/atlas_chatgpt/processa_atlas.py D D01-D08_atlas.png --escala 0.565 [--cores 32]
A escala vem de uma régua no próprio atlas (figura de 70 px, porta de ~96 px).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
REF = ROOT / "referencias/chatgpt"
OUT = ROOT / "assets/environment/chatgpt"


def e_magenta(r, g, b):
    # magenta puro e o halo rosado do antialiasing
    return r > 150 and b > 150 and (r - g) > 90 and (b - g) > 90


def componentes(im, passo=4, dilata=1, area_min=40):
    w, h = im.size
    px = im.load()
    gw, gh = w // passo, h // passo
    ocupa = [[False] * gw for _ in range(gh)]
    for gy in range(gh):
        for gx in range(gw):
            x, y = gx * passo + passo // 2, gy * passo + passo // 2
            r, g, b = px[x, y][:3]
            if not e_magenta(r, g, b):
                ocupa[gy][gx] = True
    # dilatação para juntar partes próximas
    grande = [[False] * gw for _ in range(gh)]
    for gy in range(gh):
        for gx in range(gw):
            if ocupa[gy][gx]:
                for dy in range(-dilata, dilata + 1):
                    for dx in range(-dilata, dilata + 1):
                        y2, x2 = gy + dy, gx + dx
                        if 0 <= y2 < gh and 0 <= x2 < gw:
                            grande[y2][x2] = True
    visto = [[False] * gw for _ in range(gh)]
    caixas = []
    for sy in range(gh):
        for sx in range(gw):
            if not grande[sy][sx] or visto[sy][sx]:
                continue
            pilha, x0, y0, x1, y1, n = [(sx, sy)], sx, sy, sx, sy, 0
            visto[sy][sx] = True
            while pilha:
                x, y = pilha.pop()
                n += 1 if ocupa[y][x] else 0
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    x2, y2 = x + dx, y + dy
                    if 0 <= x2 < gw and 0 <= y2 < gh and grande[y2][x2] and not visto[y2][x2]:
                        visto[y2][x2] = True
                        pilha.append((x2, y2))
            if n >= area_min:
                caixas.append((x0 * passo, y0 * passo, (x1 + 1) * passo, (y1 + 1) * passo))
    # ordem de leitura: linha (faixas de 150 px) depois x
    caixas.sort(key=lambda c: (c[1] // 150, c[0]))
    return caixas


def recorta(im, caixa, margem=2):
    w, h = im.size
    x0, y0, x1, y1 = caixa
    x0, y0, x1, y1 = max(0, x0 - margem), max(0, y0 - margem), min(w, x1 + margem), min(h, y1 + margem)
    c = im.crop((x0, y0, x1, y1)).convert("RGBA")
    px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, _ = px[x, y]
            if e_magenta(r, g, b):
                px[x, y] = (0, 0, 0, 0)
    # come 1 px do contorno: o halo rosado do antialiasing sobra nas bordas
    a = c.getchannel("A").filter(ImageFilter.MinFilter(3))
    c.putalpha(a)
    bb = a.getbbox()
    return c.crop(bb) if bb else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("letra")
    ap.add_argument("arquivo")
    ap.add_argument("--escala", type=float, required=True, help="px de arte por px da imagem")
    ap.add_argument("--cores", type=int, default=32)
    ap.add_argument("--nomes", help="JSON com a lista de nomes, na ordem de leitura das peças")
    ap.add_argument("--alvos", help="JSON {nome: {\"w\": px} ou {\"h\": px}}: tamanho final por peça (as peças da IA não têm escala coerente entre si)")
    ap.add_argument("--min", type=int, default=6, help="lado mínimo (px de arte) para guardar a peça")
    a = ap.parse_args()

    im = Image.open(REF / a.letra / a.arquivo).convert("RGB")
    nome = Path(a.arquivo).stem
    nomes = json.loads(Path(a.nomes).read_text(encoding="utf-8")) if a.nomes else []
    alvos = json.loads(Path(a.alvos).read_text(encoding="utf-8")) if a.alvos else {}
    caixas = componentes(im)
    pecas = []
    for c in caixas:
        r = recorta(im, c)
        if r is None:
            continue
        esc = a.escala
        w, h = max(1, round(r.width * esc)), max(1, round(r.height * esc))
        nm = nomes[len(pecas)] if len(pecas) < len(nomes) else None
        alvo = alvos.get(nm) if nm else None
        if alvo:
            esc = alvo["w"] / r.width if "w" in alvo else alvo["h"] / r.height
            w, h = max(1, round(r.width * esc)), max(1, round(r.height * esc))
        if min(w, h) < a.min:
            continue
        # média de caixa só nos pixels opacos: pré-multiplica pelo alfa para não sujar a borda
        pm = Image.new("RGBA", r.size)
        pm.paste(r, (0, 0))
        rgb = pm.convert("RGB").resize((w, h), Image.BOX)
        alfa = pm.getchannel("A").resize((w, h), Image.BOX).point(lambda v: 255 if v >= 128 else 0)
        pecas.append((c, rgb, alfa))

    # paleta única por atlas, sobre os pixels opacos de todas as peças
    amostra = []
    for _, rgb, alfa in pecas:
        p, m = rgb.load(), alfa.load()
        for y in range(rgb.height):
            for x in range(rgb.width):
                if m[x, y]:
                    amostra.append(p[x, y])
    lado = int(len(amostra) ** 0.5) + 1
    amostra += [amostra[-1]] * (lado * lado - len(amostra))
    base = Image.new("RGB", (lado, lado))
    base.putdata(amostra)
    pal = base.quantize(colors=a.cores, method=Image.MEDIANCUT, dither=Image.NONE)

    destino = OUT / a.letra
    destino.mkdir(parents=True, exist_ok=True)
    # Apaga a saída anterior deste atlas: os numerados, os nomes de agora e os do catálogo anterior
    # (uma lista de nomes antiga não pode deixar arquivos órfãos para trás).
    anteriores = []
    cat_velho = destino / f"{nome}.json"
    if cat_velho.exists():
        anteriores = [p["arquivo"] for p in json.loads(cat_velho.read_text(encoding="utf-8"))["pecas"]]
    for velho in (list(destino.glob(f"{nome}_*.png")) + [destino / f"{n}.png" for n in nomes]
                  + [destino / n for n in anteriores]):
        if velho.exists() and not velho.name.endswith("_prancha.png"):
            velho.unlink()
            imp = velho.with_name(velho.name + ".import")
            if imp.exists():
                imp.unlink()
    cat = []
    finais = []
    for i, (c, rgb, alfa) in enumerate(pecas, 1):
        q = rgb.quantize(palette=pal, dither=Image.NONE).convert("RGBA")
        q.putalpha(alfa)
        arq = (nomes[i - 1] if i - 1 < len(nomes) else f"{nome}_{i:02d}") + ".png"
        q.save(destino / arq)
        finais.append(q)
        cat.append({"arquivo": arq, "caixa_origem": list(c), "tamanho": [q.width, q.height]})
    (destino / f"{nome}.json").write_text(
        json.dumps({"origem": f"referencias/chatgpt/{a.letra}/{a.arquivo}", "escala": a.escala,
                    "cores": a.cores, "pecas": cat}, indent=1, ensure_ascii=False), encoding="utf-8")

    # prancha (3x) para conferir
    pad = 8
    larg = 1100
    x = y = pad
    linha = 0
    pos = []
    for q in finais:
        if x + q.width * 3 + pad > larg:
            x, y, linha = pad, y + linha + pad + 14, 0
        pos.append((x, y))
        x += q.width * 3 + pad
        linha = max(linha, q.height * 3)
    prancha = Image.new("RGBA", (larg, y + linha + pad), (60, 50, 78, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(prancha)
    for i, (q, (px_, py_)) in enumerate(zip(finais, pos), 1):
        prancha.paste(q.resize((q.width * 3, q.height * 3), Image.NEAREST), (px_, py_ + 12), q.resize((q.width * 3, q.height * 3), Image.NEAREST))
        d.text((px_, py_), f"{i:02d} {q.width}x{q.height}", fill=(230, 230, 240, 255))
    prancha.save(destino / f"{nome}_prancha.png")
    print(f"{nome}: {len(finais)} peças, escala {a.escala}, {a.cores} cores -> {destino.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
