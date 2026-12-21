"""Primitivas de desenho de cenário em pixel art (sobre lib.sprite.Canvas).

Nada aqui produz gradiente suave: transições usam faixas de cor da paleta
com dithering ordenado (Bayer 4x4) em zonas estreitas.
"""

from __future__ import annotations

import math
import random

from .sprite import Canvas

BAYER4 = [
    [0, 8, 2, 10],
    [12, 4, 14, 6],
    [3, 11, 1, 9],
    [15, 7, 13, 5],
]


def bayer(x: int, y: int) -> float:
    """Limiar de 0 a 1 do pixel na matriz de Bayer 4x4."""
    return (BAYER4[y % 4][x % 4] + 0.5) / 16


def pick(c1: str, c2: str, t: float, x: int, y: int) -> str:
    """Dithering ordenado: devolve c2 com probabilidade t, mas em padrão fixo."""
    return c2 if t > bayer(x, y) else c1


def bands(cv: Canvas, stops: list[tuple[int, str]], y_end: int, blend: int = 4,
          x0: int = 0, x1: int | None = None) -> None:
    """Faixas horizontais de cor com transição dithered de `blend` px.
    stops = [(y_inicio, cor), ...] em ordem crescente de y."""
    x1 = cv.w if x1 is None else x1
    for y in range(stops[0][0], y_end):
        idx = max(i for i, (sy, _) in enumerate(stops) if sy <= y)
        c = stops[idx][1]
        nxt = stops[idx + 1] if idx + 1 < len(stops) else None
        for x in range(x0, x1):
            col = c
            if nxt and y >= nxt[0] - blend:
                t = (y - (nxt[0] - blend)) / (blend + 1)
                col = pick(c, nxt[1], t, x, y)
            cv.set(x, y, col)


def poly(cv: Canvas, pts: list[tuple[float, float]], color: str | callable) -> set[tuple[int, int]]:
    """Preenche um polígono (scanline). `color` pode ser função (x, y) -> cor.
    Devolve o conjunto de pixels pintados."""
    ys = [p[1] for p in pts]
    painted = set()
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            if (ay <= y + 0.5 < by) or (by <= y + 0.5 < ay):
                xs.append(ax + (y + 0.5 - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(round(a), round(b)):
                c = color(x, y) if callable(color) else color
                if c is not None:
                    cv.set(x, y, c)
                    painted.add((x, y))
    return painted


def rect(cv: Canvas, x: int, y: int, w: int, h: int, color: str | callable) -> None:
    for j in range(y, y + h):
        for i in range(x, x + w):
            c = color(i, j) if callable(color) else color
            if c is not None:
                cv.set(i, j, c)


def ellipse_mask(cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    out = set()
    for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                out.add((x, y))
    return out


def line(cv: Canvas, x0: float, y0: float, x1: float, y1: float, color: str) -> None:
    n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
    for s in range(n + 1):
        cv.set(round(x0 + (x1 - x0) * s / n), round(y0 + (y1 - y0) * s / n), color)


def sag(cv: Canvas, x0: float, y0: float, x1: float, y1: float, depth: float, color: str) -> None:
    """Corda pendurada entre dois pontos (parábola)."""
    n = max(1, round(abs(x1 - x0) + abs(y1 - y0)))
    last = None
    for s in range(n + 1):
        t = s / n
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t + depth * 4 * t * (1 - t))
        if (x, y) != last:
            cv.set(x, y, color)
            last = (x, y)


def rng(seed: int) -> random.Random:
    """Aleatoriedade determinística: variação intencional e reproduzível."""
    return random.Random(seed)
