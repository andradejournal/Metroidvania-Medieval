"""IMAGO DEI — paleta mestre e rampas.

Fonte única de verdade das cores do projeto. Todo gerador de sprite em
tools/ importa daqui; scripts/core/palette.gd é gerado a partir daqui
(rode `python3 tools/build_palette.py`).

Regras:
- As 17 cores-base vêm da direção de arte (contexto/arte/COLOR_PALETTE.md).
- Cores intermediárias são misturas em Oklab com leve deslocamento de
  matiz: sombras puxam para o azul (frio), luzes puxam para o âmbar (quente).
- Sprites só podem usar cores que existam em RAMPS.
"""

from __future__ import annotations

import math

BASE: dict[str, str] = {
    "sombra_profunda": "#10151D",
    "azul_noturno": "#172331",
    "azul_maritimo": "#293F50",
    "azul_acinzentado": "#536574",
    "cinza_atmosferico": "#849097",
    "pedra_escura": "#514A43",
    "pedra_envelhecida": "#928572",
    "calcario_iluminado": "#C2AE8A",
    "verde_profundo": "#29352B",
    "verde_oliva": "#50543B",
    "terracota": "#98583F",
    "vermelho_imperial": "#762B32",
    "bordo_profundo": "#481B24",
    "purpura_bizantina": "#512C46",
    "dourado_antigo": "#C49B54",
    "ambar": "#DA8951",
    "marfim": "#E2D5B8",
    # Catacumbas (D01–D07, "breu e vela", escolha do dono em 2026-12-21): pedra verde-musgo
    # fria e úmida; o calor fica só nas velas (rampa fogo).
    "breu_cripta": "#0B1210",
    "pedra_cripta": "#3E4A40",
}


# ---------------------------------------------------------------- Oklab
def _srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#%02X%02X%02X" % rgb


def to_oklab(h: str) -> tuple[float, float, float]:
    r, g, b = (_srgb_to_lin(v / 255) for v in hex_to_rgb(h))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def from_oklab(L: float, a: float, b: float) -> str:
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return rgb_to_hex(tuple(round(_lin_to_srgb(v) * 255) for v in (r, g, bb)))


def mix(c1: str, c2: str, t: float = 0.5, temp: float = 0.0) -> str:
    """Mistura em Oklab. temp > 0 aquece (âmbar), temp < 0 esfria (azul)."""
    L1, a1, b1 = to_oklab(c1)
    L2, a2, b2 = to_oklab(c2)
    L, a, b = L1 + (L2 - L1) * t, a1 + (a2 - a1) * t, b1 + (b2 - b1) * t
    # deslocamento de matiz: eixo b (azul<->amarelo) e um toque de a
    b += 0.012 * temp
    a += 0.004 * temp
    return from_oklab(L, a, b)


B = BASE

# ---------------------------------------------------------------- Rampas
# Ordem: escuro -> claro. Intermediárias frias na metade escura,
# quentes na metade clara.
RAMPS: dict[str, list[str]] = {
    "pedra": [
        B["sombra_profunda"],
        mix(B["sombra_profunda"], B["pedra_escura"], 0.5, -1),
        B["pedra_escura"],
        mix(B["pedra_escura"], B["pedra_envelhecida"], 0.5),
        B["pedra_envelhecida"],
        mix(B["pedra_envelhecida"], B["calcario_iluminado"], 0.5, 1),
        B["calcario_iluminado"],
        B["marfim"],
    ],
    "mar": [
        B["sombra_profunda"],
        B["azul_noturno"],
        B["azul_maritimo"],
        mix(B["azul_maritimo"], B["azul_acinzentado"], 0.5),
        B["azul_acinzentado"],
        B["cinza_atmosferico"],
        mix(B["cinza_atmosferico"], B["calcario_iluminado"], 0.5, 1),
    ],
    "folhagem": [
        B["sombra_profunda"],
        mix(B["sombra_profunda"], B["verde_profundo"], 0.5, -1),
        B["verde_profundo"],
        mix(B["verde_profundo"], B["verde_oliva"], 0.5),
        B["verde_oliva"],
        mix(B["verde_oliva"], B["pedra_envelhecida"], 0.5, 1),
        mix(B["verde_oliva"], B["calcario_iluminado"], 0.6, 1.5),
    ],
    "imperial": [
        B["sombra_profunda"],
        mix(B["sombra_profunda"], B["bordo_profundo"], 0.5, -1),
        B["bordo_profundo"],
        mix(B["bordo_profundo"], B["vermelho_imperial"], 0.5),
        B["vermelho_imperial"],
        mix(B["vermelho_imperial"], B["terracota"], 0.5, 1),
    ],
    "purpura": [
        B["sombra_profunda"],
        mix(B["sombra_profunda"], B["purpura_bizantina"], 0.5, -1),
        B["purpura_bizantina"],
        mix(B["purpura_bizantina"], B["vermelho_imperial"], 0.4, 0.5),
    ],
    "terracota": [
        B["pedra_escura"],
        mix(B["pedra_escura"], B["terracota"], 0.5),
        B["terracota"],
        mix(B["terracota"], B["ambar"], 0.5, 1),
        B["ambar"],
    ],
    "ouro": [
        B["pedra_escura"],
        mix(B["pedra_escura"], B["dourado_antigo"], 0.5, 0.5),
        B["dourado_antigo"],
        mix(B["dourado_antigo"], B["marfim"], 0.5, 1),
        B["marfim"],
    ],
    "fogo": [
        B["bordo_profundo"],
        B["terracota"],
        B["ambar"],
        mix(B["ambar"], B["marfim"], 0.5, 1.5),
        B["marfim"],
    ],
    "pele": [
        mix(B["pedra_escura"], B["bordo_profundo"], 0.4),
        mix(B["terracota"], B["pedra_escura"], 0.45),
        mix(B["terracota"], B["pedra_envelhecida"], 0.5, 0.5),
        mix(B["pedra_envelhecida"], B["calcario_iluminado"], 0.4, 1.5),
    ],
    "pele_morta": [
        B["sombra_profunda"],
        mix(B["pedra_escura"], B["azul_acinzentado"], 0.5, -0.5),
        mix(B["azul_acinzentado"], B["pedra_envelhecida"], 0.5),
        mix(B["cinza_atmosferico"], B["pedra_envelhecida"], 0.4),
    ],
    # Catacumbas: pedra do plano jogável (8 tons, mesma ordem da rampa pedra).
    "cripta": [
        B["breu_cripta"],
        mix(B["breu_cripta"], B["pedra_cripta"], 0.45, 0.3),
        mix(B["breu_cripta"], B["pedra_cripta"], 0.75),
        B["pedra_cripta"],
        mix(B["pedra_cripta"], B["calcario_iluminado"], 0.3, 0.5),
        mix(B["pedra_cripta"], B["calcario_iluminado"], 0.55, 1),
        mix(B["pedra_cripta"], B["calcario_iluminado"], 0.8, 1),
        mix(B["calcario_iluminado"], B["marfim"], 0.5, 1),
    ],
    # Catacumbas: pedra do fundo, mais fria e escura (7 tons, mesma ordem da rampa mar).
    "cripta_fria": [
        B["breu_cripta"],
        mix(B["breu_cripta"], B["verde_profundo"], 0.4, -0.5),
        mix(B["breu_cripta"], B["pedra_cripta"], 0.55, -0.5),
        mix(B["pedra_cripta"], B["verde_profundo"], 0.35, -0.5),
        mix(B["pedra_cripta"], B["cinza_atmosferico"], 0.3, -0.5),
        mix(B["pedra_cripta"], B["cinza_atmosferico"], 0.6),
        mix(B["cinza_atmosferico"], B["calcario_iluminado"], 0.5, 1),
    ],
    "metal": [
        B["sombra_profunda"],
        B["azul_noturno"],
        mix(B["azul_maritimo"], B["pedra_escura"], 0.5),
        B["azul_acinzentado"],
        B["cinza_atmosferico"],
        mix(B["cinza_atmosferico"], B["marfim"], 0.55, 1),
    ],
}


def all_colors() -> list[str]:
    """Lista ordenada e sem duplicatas de todas as cores do projeto."""
    seen: list[str] = []
    for ramp in RAMPS.values():
        for c in ramp:
            if c not in seen:
                seen.append(c)
    return seen


def rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    return (*hex_to_rgb(h), a)
