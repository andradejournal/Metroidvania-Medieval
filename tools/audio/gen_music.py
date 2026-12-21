#!/usr/bin/env python3
"""Gera as trilhas ambiente (beta) em assets/audio/music/*.ogg.

Só biblioteca padrão + ffmpeg. Cantos gregorianos e ortodoxos (domínio público,
melodias reescritas de memória, aproximadas) em tratamento retrô/vaporwave:
lento, desafinado, coro de serra, sinos FM, reverb e fita ondulando.
Uso: python3 tools/audio/gen_music.py [dies_irae|kyrie_ison|phos_hilaron]
Faixas em loop sem emenda: o sinal seco é renderizado 2x, processado, e só a
segunda metade é mantida (a cauda do reverb dobra para o começo).
"""
import math, random, struct, subprocess, sys, tempfile, os
from pathlib import Path

SR = 32000
OUT = Path(__file__).resolve().parents[2] / "assets" / "audio" / "music"
rnd = random.Random(1064)


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def env(i, n, a, r):
    """Ataque a (s), repouso r (s); sustentação plana."""
    t = i / SR; d = n / SR
    return min(1.0, t / a if a > 0 else 1.0, (d - t) / r if r > 0 else 1.0)


def note_choir(m, dur, glide_from=None, vib=0.12):
    n = int(dur * SR); out = [0.0] * n
    ph = [rnd.random() for _ in range(3)]; det = (-0.14, 0.0, 0.11)
    lp = 0.0; k = 1 - math.exp(-2 * math.pi * 1500 / SR)
    for i in range(n):
        t = i / SR
        mm = m
        if glide_from is not None and t < 0.25:
            mm = glide_from + (m - glide_from) * (t / 0.25)
        v = vib * math.sin(2 * math.pi * 5.1 * t) * min(1, t / 0.6)
        s = 0.0
        for j in range(3):
            ph[j] = (ph[j] + hz(mm + det[j] + v) / SR) % 1.0
            s += 2 * ph[j] - 1
        lp += k * (s / 3 - lp)
        out[i] = lp * env(i, n, 0.35, 0.6)
    return out


def note_bell(m, dur=2.8):
    n = int(dur * SR); out = [0.0] * n; f = hz(m)
    for i in range(n):
        t = i / SR
        idx = 2.2 * math.exp(-t * 2.5)
        s = math.sin(2 * math.pi * f * t + idx * math.sin(2 * math.pi * f * 3.5 * t))
        out[i] = s * math.exp(-t * 1.6) * min(1, t / 0.004)
    return out


def note_pad(m, dur):
    n = int(dur * SR); out = [0.0] * n
    ph = [rnd.random() for _ in range(2)]; lp = 0.0
    k = 1 - math.exp(-2 * math.pi * 700 / SR)
    for i in range(n):
        t = i / SR; s = 0.0
        for j, d in enumerate((-0.18, 0.2)):
            ph[j] = (ph[j] + hz(m + d + 0.05 * math.sin(2 * math.pi * 0.3 * t)) / SR) % 1.0
            s += 2 * ph[j] - 1
        lp += k * (s / 2 - lp)
        out[i] = lp * env(i, n, 1.2, 1.6)
    return out


def note_sub(m, dur):
    n = int(dur * SR)
    return [math.sin(2 * math.pi * hz(m) * i / SR) * env(i, n, 0.05, 0.4) for i in range(n)]


def note_clack(m=84):  # semantron: madeira batida
    n = int(0.12 * SR); out = []
    for i in range(n):
        t = i / SR
        out.append((math.sin(2 * math.pi * hz(m) * t) * 0.6 + rnd.uniform(-1, 1) * 0.4) * math.exp(-t * 55))
    return out


def note_kick(dur=0.35):
    n = int(dur * SR); out = []; ph = 0.0
    for i in range(n):
        t = i / SR
        ph += (48 + 70 * math.exp(-t * 22)) / SR
        out.append(math.sin(2 * math.pi * ph) * math.exp(-t * 9))
    return out


def note_hat():
    n = int(0.06 * SR); prev = 0.0; out = []
    for i in range(n):
        x = rnd.uniform(-1, 1); out.append((x - prev) * math.exp(-i / SR * 70)); prev = x
    return out


class Mix:
    def __init__(self, seconds): self.n = int(seconds * SR); self.l = [0.0] * self.n; self.r = [0.0] * self.n
    def add(self, t, buf, gain=1.0, pan=0.0):
        s = int(t * SR); gl = gain * (1 - max(0, pan)); gr = gain * (1 + min(0, pan))
        for i, v in enumerate(buf):
            j = s + i
            if j >= self.n: break
            self.l[j] += v * gl; self.r[j] += v * gr


def render(mix_fn, loop_s, name, fx):
    """Renderiza o seco 2x, processa no ffmpeg, mantém a 2ª metade."""
    m = Mix(loop_s * 2)
    for rep in (0, 1):
        mix_fn(m, rep * loop_s)
    peak = max(max(map(abs, m.l)), max(map(abs, m.r))) or 1.0
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "dry.wav")
        with open(raw, "wb") as f:
            data = b"".join(struct.pack("<hh", int(m.l[i] / peak * 26000), int(m.r[i] / peak * 26000)) for i in range(m.n))
            f.write(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, SR, SR * 4, 4, 16) + b"data" + struct.pack("<I", len(data)) + data)
        OUT.mkdir(parents=True, exist_ok=True)
        dst = OUT / f"{name}.ogg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                        fx + f",atrim=start={loop_s}:end={loop_s * 2},asetpts=PTS-STARTPTS,loudnorm=I=-20:TP=-2",
                        "-c:a", "libvorbis", "-q:a", "4", str(dst)], check=True)
    print("ok", dst, f"{loop_s}s")


# reverb de catedral + chorus + fita ondulando + lo-fi
FX = ("highpass=f=60,lowpass=f=6500,chorus=0.6:0.9:55|70:0.4|0.32:0.25|0.4:2|1.3,"
      "vibrato=f=0.35:d=0.12,aecho=0.8:0.7:90|230|430|760:0.35|0.3|0.22|0.15,"
      "aecho=0.8:0.6:1300|1900:0.18|0.12,acrusher=bits=11:mode=lin:aa=1:mix=0.25")


def dies_irae():
    """Cisterna. Dies irae (seq. do Réquiem), em ré, com organum em quinta."""
    B = 0.95
    # (nota, batidas): F E F D E C D | F G F E F D | A- A B♭ A G F E D
    mel = [(65, 1), (64, 1), (65, 1), (62, 1), (64, 1), (60, 1), (62, 3),
           (65, 1), (67, 1), (65, 1), (64, 1), (65, 1), (62, 3),
           (69, 1), (69, 1), (70, 1), (69, 1), (67, 1), (65, 1), (64, 1), (62, 4)]
    chords = [(50, 57, 60, 64, 72), (46, 53, 57, 60, 72), (43, 50, 53, 57, 72), (50, 57, 62, 64, 72)]
    total = sum(b for _, b in mel) + 2
    loop_s = total * B

    def fn(m, t0):
        t = t0
        for p, b in mel:
            d = b * B + 0.5
            m.add(t, note_choir(p, d), 0.55, -0.25)
            m.add(t, note_choir(p - 7, d), 0.4, 0.25)   # organum: quinta abaixo
            m.add(t, note_choir(p - 12, d), 0.25, 0.0)
            t += b * B
        for i in range(4):
            ts = t0 + i * loop_s / 4
            for c in chords[i][:4]:
                m.add(ts, note_pad(c, loop_s / 4 + 1.5), 0.28, 0.0)
            m.add(ts, note_sub(chords[i][0] - 12, loop_s / 4), 0.5)
            m.add(ts, note_bell(chords[i][4]), 0.3, 0.4)
            m.add(ts + loop_s / 8, note_bell(chords[i][4] + 7), 0.18, -0.4)
    render(fn, loop_s, "cisterna_dies_irae", FX)


def kyrie_ison():
    """Cais. Kyrie ortodoxo, 1º modo bizantino, com ison (bordão) e semantron."""
    B = 1.1
    mel = [(62, 2), (65, 1), (67, 2), (69, 1), (67, 1), (65, 1), (64, 2), (62, 3),   # Kyrie eleison
           (62, 1), (64, 1), (65, 2), (67, 1), (65, 1), (64, 1), (62, 2), (60, 1), (62, 4),  # Christe
           (65, 1), (67, 1), (69, 2), (70, 1), (69, 1), (67, 1), (65, 2), (64, 1), (62, 5)]
    total = sum(b for _, b in mel) + 1
    loop_s = total * B

    def fn(m, t0):
        t = t0; prev = None
        for p, b in mel:
            d = b * B + 0.4
            m.add(t, note_choir(p, d, glide_from=prev, vib=0.2), 0.6, -0.15)
            prev = p
            t += b * B
        m.add(t0, note_pad(50, loop_s + 2), 0.0)
        for k in range(int(loop_s / (4 * B)) + 1):   # ison: ré grave contínuo em ondas
            ts = t0 + k * 4 * B
            m.add(ts, note_choir(50, 4 * B + 1.2, vib=0.05), 0.45, 0.2)
            m.add(ts, note_choir(38, 4 * B + 1.2, vib=0.03), 0.4, 0.0)
        for k in range(int(loop_s / B)):              # semantron: 3 batidas + pausa
            if k % 4 != 3:
                m.add(t0 + k * B, note_clack(84 if k % 4 == 0 else 80), 0.22, -0.3 + 0.2 * (k % 4))
        for i, c in enumerate((62, 57, 58, 57)):      # sino de cúpula, Rhodes distante
            ts = t0 + i * loop_s / 4
            m.add(ts, note_bell(c + 12), 0.28, 0.35)
            m.add(ts + 1.6 * B, note_bell(c + 19), 0.15, -0.35)
            m.add(ts, note_pad(c, loop_s / 4 + 1), 0.22)
            m.add(ts, note_pad(c + 7, loop_s / 4 + 1), 0.18)
    render(fn, loop_s, "cais_kyrie_ison", FX)


def phos_hilaron():
    """Muralha. Procissão inspirada no Phos Hilaron / Agios o Theos, com pulso lento."""
    B = 0.8
    mel = [(57, 2), (60, 1), (62, 2), (64, 1), (62, 2), (60, 2), (57, 4),
           (62, 2), (64, 1), (65, 2), (64, 1), (62, 2), (60, 2), (57, 4)]
    total = sum(b for _, b in mel)
    loop_s = total * B

    def fn(m, t0):
        t = t0
        for p, b in mel:
            d = b * B + 0.5
            m.add(t, note_choir(p, d, vib=0.15), 0.5, -0.2)
            m.add(t, note_choir(p + 12, d), 0.25, 0.25)
            t += b * B
        steps = int(total)
        for k in range(steps):
            ts = t0 + k * B
            if k % 4 == 0: m.add(ts, note_kick(), 0.8)
            if k % 2 == 1: m.add(ts, note_hat(), 0.12, 0.3)
        prog = (45, 41, 48, 43)
        for i, r in enumerate(prog):
            ts = t0 + i * loop_s / 4
            for iv in (0, 7, 12, 16):
                m.add(ts, note_pad(r + iv, loop_s / 4 + 1.5), 0.26)
            m.add(ts, note_sub(r - 12, loop_s / 4), 0.5)
            m.add(ts, note_bell(r + 31), 0.2, -0.3)
    render(fn, loop_s, "muralha_phos_hilaron", FX.replace("acrusher=bits=11", "acrusher=bits=9"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["dies_irae", "kyrie_ison", "phos_hilaron"]
    for w in which:
        globals()[w]()
