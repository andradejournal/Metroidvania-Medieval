#!/usr/bin/env python3
"""Gera os efeitos sonoros do jogador em assets/audio/sfx/*.wav.

Só biblioteca padrão. Síntese simples, no mesmo espírito retrô das trilhas:
ruído filtrado para passos e golpes de ar, FM curta para metal.
WAV mono 16 bits (latência baixa no Godot). O .py é a fonte; o .wav é saída.
Uso: python3 tools/audio/gen_sfx.py
"""
import math, random, struct, wave
from pathlib import Path

SR = 32000
OUT = Path(__file__).resolve().parents[2] / "assets" / "audio" / "sfx"
rnd = random.Random(1064)


def noise(n):
    return [rnd.uniform(-1, 1) for _ in range(n)]


def lowpass(x, fc):
    k = 1 - math.exp(-2 * math.pi * fc / SR); y = 0.0; out = []
    for s in x:
        y += k * (s - y); out.append(y)
    return out


def highpass(x, fc):
    lp = lowpass(x, fc)
    return [a - b for a, b in zip(x, lp)]


def bandpass_sweep(x, f0, f1, q=4.0):
    """Filtro de estado variável com frequência variando de f0 a f1."""
    lo = bd = 0.0; out = []; n = len(x)
    for i, s in enumerate(x):
        f = f0 + (f1 - f0) * (i / n)
        g = 2 * math.sin(math.pi * min(f, SR / 6) / SR)
        hi = s - lo - bd / q
        bd += g * hi; lo += g * bd
        out.append(bd)
    return out


def norm(x, peak=0.9):
    m = max(abs(s) for s in x) or 1.0
    return [s * peak / m for s in x]


def save(name, x, peak=0.9):
    OUT.mkdir(parents=True, exist_ok=True)
    x = norm(x, peak)
    fade = min(len(x), int(0.004 * SR))
    for i in range(fade):
        x[-1 - i] *= i / fade
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in x))
    print("ok", name, f"{len(x) / SR:.2f}s")


def decay(n, rate, attack=0.002):
    return [min(1.0, (i / SR) / attack) * math.exp(-(i / SR) * rate) for i in range(n)]


# --- Passos: bota de couro em pedra -----------------------------------------

def step(seed, heavy=False):
    global rnd
    rnd = random.Random(seed)
    n = int((0.16 if heavy else 0.12) * SR)
    # calcanhar: baque grave; sola: raspão curto de areia sobre pedra
    thud_f = rnd.uniform(70, 95)
    thud = [math.sin(2 * math.pi * thud_f * i / SR * (1 - 0.3 * i / n)) for i in range(n)]
    thud = [a * e for a, e in zip(thud, decay(n, 38 if heavy else 50))]
    grit = bandpass_sweep(noise(n), rnd.uniform(1800, 2600), rnd.uniform(700, 1100), 1.6)
    grit = [a * e for a, e in zip(grit, decay(n, 32))]
    click = lowpass(noise(n), 3500)
    click = [a * e for a, e in zip(click, decay(n, 160))]
    sole_at = int(rnd.uniform(0.018, 0.03) * SR)  # a sola chega logo depois
    grit = [0.0] * sole_at + grit[: n - sole_at]
    return [0.9 * a + 0.55 * b + 0.5 * c for a, b, c in zip(thud, grit, click)]


# --- Golpes: espada cortando o ar ------------------------------------------

def swing(dur, f0, f1, weight=0.0, seed=0):
    global rnd
    rnd = random.Random(seed)
    n = int(dur * SR)
    body = bandpass_sweep(noise(n), f0, f1, 2.5)
    env = [math.sin(math.pi * min(1, (i / n) / 0.85)) ** 1.6 for i in range(n)]
    x = [a * e for a, e in zip(body, env)]
    if weight > 0:  # golpe pesado: sopro grave por baixo
        low = lowpass(noise(n), 260)
        x = [a + weight * 3.0 * b * e for a, b, e in zip(x, low, env)]
    return x


# --- Impactos -----------------------------------------------------------------

def flesh(seed=7):
    global rnd
    rnd = random.Random(seed)
    n = int(0.22 * SR)
    thump = [math.sin(2 * math.pi * 110 * (1 - 0.5 * i / n) * i / SR) for i in range(n)]
    thump = [a * e for a, e in zip(thump, decay(n, 22))]
    slap = bandpass_sweep(noise(n), 1400, 500, 1.2)
    slap = [a * e for a, e in zip(slap, decay(n, 30))]
    crunch = highpass(noise(n), 2500)
    crunch = [a * e for a, e in zip(crunch, decay(n, 70))]
    return [a + 0.8 * b + 0.3 * c for a, b, c in zip(thump, slap, crunch)]


def metal(f, dur, ratio=2.76, idx=3.0, rate=7.0, seed=3, grit=0.25):
    """Clangor FM: espada em escudo ou ferro."""
    global rnd
    rnd = random.Random(seed)
    n = int(dur * SR); out = []
    for i in range(n):
        t = i / SR
        k = idx * math.exp(-t * 9)
        s = math.sin(2 * math.pi * f * t + k * math.sin(2 * math.pi * f * ratio * t))
        s += 0.5 * math.sin(2 * math.pi * f * 1.51 * t) * math.exp(-t * 4)
        out.append(s * math.exp(-t * rate))
    hit = highpass(noise(n), 3000)
    hit = [a * e for a, e in zip(hit, decay(n, 90))]
    return [a + grit * 2.5 * b for a, b in zip(out, hit)]


# --- Movimento -----------------------------------------------------------------

def jump():
    x = step(41)
    n = int(0.12 * SR)
    cloth = bandpass_sweep(noise(n), 900, 2200, 1.5)
    cloth = [a * math.sin(math.pi * i / n) for i, a in enumerate(cloth)]
    x = x + [0.0] * (n - len(x)) if len(x) < n else x
    return [a + 0.35 * b for a, b in zip(x, cloth)]


def land():
    a = step(52, heavy=True); b = step(53, heavy=True)
    off = int(0.012 * SR)
    b = [0.0] * off + b
    a = a + [0.0] * (len(b) - len(a))
    n = len(b)
    dust = lowpass(noise(n), 1200)
    dust = [d * e for d, e in zip(dust, decay(n, 14, 0.01))]
    return [x + 0.8 * y + 0.4 * z for x, y, z in zip(a, b, dust)]


def dash():
    x = swing(0.26, 600, 2400, 0.25, seed=88)
    a = step(61)
    return [s + (0.6 * a[i] if i < len(a) else 0) for i, s in enumerate(x)]


def main():
    for i in range(4):
        save(f"passo_pedra_{i + 1}", step(100 + i), 0.55)
    save("golpe_1", swing(0.16, 900, 3200, seed=1), 0.7)
    save("golpe_2", swing(0.17, 3000, 800, seed=2), 0.7)
    save("golpe_3", swing(0.26, 500, 2600, weight=0.5, seed=3), 0.85)
    save("golpe_aereo", swing(0.2, 1400, 600, weight=0.2, seed=4), 0.7)
    save("acerto_carne", flesh(), 0.85)
    save("acerto_bloqueado", metal(520, 0.35, seed=5), 0.75)
    save("defesa_bloqueio", metal(380, 0.4, ratio=1.9, idx=2.2, rate=9, seed=6, grit=0.35), 0.75)
    save("defesa_aparo", metal(880, 0.9, ratio=3.01, idx=4.0, rate=3.2, seed=9, grit=0.2), 0.8)
    save("pulo", jump(), 0.5)
    save("aterrissagem", land(), 0.7)
    save("esquiva", dash(), 0.6)


if __name__ == "__main__":
    main()
