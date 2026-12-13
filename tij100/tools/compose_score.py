#!/usr/bin/env python3
"""Original cinematic score for the TIJ100 film, synthesised from scratch
(no samples, no third-party music) so it is wholly owned and royalty-free.
120 BPM, D minor, 45.0 s, structured to the edit:
 0-3 hook (dotted-quarter hits on every cut) | 3 title impact | 8 groove |
 16 drums enter | 23 lift | 28-30 build | 30-40 climax | 40-45 resolution.
Usage: python3 tools/compose_score.py out.wav"""
import sys, numpy as np
from scipy import signal
SR = 48000; DUR = 45.0; N = int(SR * DUR)
rng = np.random.default_rng(100)
L = np.zeros(N); R = np.zeros(N)
BEAT = 0.5

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def t_(d): return np.arange(int(d * SR)) / SR
def place(x, t, gain=1.0, pan=0.0):
    i = int(round(t * SR)); x = x[: max(0, N - i)]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(x)] += x * gain * l * 1.414; R[i:i + len(x)] += x * gain * r * 1.414
def lp(x, fc, o=2): return signal.sosfilt(signal.butter(o, min(fc, SR / 2.2), "low", fs=SR, output="sos"), x)
def hp(x, fc, o=2): return signal.sosfilt(signal.butter(o, fc, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi, o=2): return signal.sosfilt(signal.butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def saw(f, t, ph=0.0): return 2 * ((f * t + ph) % 1.0) - 1
def env_adsr(n, a, d, s, r, sustain_len):
    A = int(a * SR); D = int(d * SR); S = int(sustain_len * SR); Rr = int(r * SR)
    e = np.concatenate([np.linspace(0, 1, A, endpoint=False), np.linspace(1, s, D, endpoint=False),
                        np.full(S, s), np.linspace(s, 0, Rr)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]
def sweep_lp(x, cut):  # time-varying low-pass, block-wise with state carry
    out = np.zeros_like(x); zi = None; B = 256
    for i in range(0, len(x), B):
        sos = signal.butter(2, float(np.clip(cut[min(i, len(cut) - 1)], 30, SR / 2.3)), "low", fs=SR, output="sos")
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + B], zi = signal.sosfilt(sos, x[i:i + B], zi=zi)
    return out

# ---------- instruments ----------
def boom(d=3.0, f0=62, f1=28, g=1.0):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t * 5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 1.5)
    click = lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 60) * 0.6
    body = lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 6) * 0.5
    return np.tanh((x + click + body) * 1.6) * g
def braam(root, d=3.0, peak=1800):
    t = t_(d); x = np.zeros(len(t))
    for m in (root - 12, root, root + 7, root + 12):
        for det in (-0.11, 0.0, 0.13):
            x += saw(hz(m) * 2 ** (det / 12), t, rng.random())
    cut = 120 + peak * np.sin(np.clip(t / d, 0, 1) * np.pi) ** 1.5 * np.exp(-t * 0.3)
    x = sweep_lp(x / 12, cut)
    e = np.minimum(1, t / 0.04) * np.exp(-t * 0.6)
    return np.tanh(x * 3) * e
def kick(g=1.0):
    t = t_(0.45); f = 45 + 110 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    x += lp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 120) * 0.3
    return np.tanh(x * 1.8) * g
def taiko(g=1.0, f0=95):
    t = t_(0.9); f = f0 * 0.62 + f0 * 0.38 * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    x += bp(rng.standard_normal(len(t)), 80, 900) * np.exp(-t * 14) * 0.9
    return np.tanh(x * 1.5) * g
def snare(g=1.0):
    t = t_(0.3)
    x = bp(rng.standard_normal(len(t)), 900, 7000) * np.exp(-t * 18) * 0.8
    x += np.sin(2 * np.pi * 185 * t) * np.exp(-t * 25) * 0.5
    return x * g
def hat(g=1.0, open_=False):
    t = t_(0.25 if open_ else 0.06)
    return lp(hp(rng.standard_normal(len(t)), 6500, 4), 13000, 2) * np.exp(-t * (12 if open_ else 70)) * g * 0.6
def pluck(m, d=0.22, bright=2600):
    t = t_(d + 0.15)
    x = 0.6 * saw(hz(m), t) + 0.4 * saw(hz(m) * 1.004, t, 0.3) + 0.3 * np.sign(np.sin(2 * np.pi * hz(m - 12) * t))
    cut = 180 + bright * np.exp(-t * 22)
    x = sweep_lp(x, cut)
    return x * env_adsr(len(t), 0.003, 0.08, 0.5, 0.12, d - 0.08)
def pad(notes, d, cutoff=2400, att=0.5, rel=1.2):
    t = t_(d + rel); x = np.zeros(len(t)); y = np.zeros(len(t))
    for m in notes:
        for k, det in enumerate((-0.14, -0.07, 0.0, 0.06, 0.12)):
            s = saw(hz(m) * 2 ** (det / 12), t, rng.random())
            if k % 2: x += s
            else: y += s
    e = env_adsr(len(t), att, 0.3, 0.85, rel, d - att - 0.3)
    n = 5 * len(notes)
    return lp(x / n, cutoff, 2) * e, lp(y / n, cutoff, 2) * e
def brass(notes, d, g=1.0):
    t = t_(d + 0.4); x = np.zeros(len(t))
    for m in notes:
        for det in (-0.08, 0.08):
            x += saw(hz(m) * 2 ** (det / 12), t, rng.random())
    cut = 300 + 2200 * np.minimum(1, t / 0.18) * np.exp(-t * 0.8)
    x = sweep_lp(x / (2 * len(notes)), cut)
    return np.tanh(x * 2.2) * env_adsr(len(t), 0.03, 0.2, 0.7, 0.35, d - 0.25) * g
def riser(d, f0=300, f1=7000, g=1.0):
    t = t_(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t)); B = 512
    zi = None
    for i in range(0, len(t), B):
        fc = f0 * (f1 / f0) ** (i / len(t))
        sos = signal.butter(2, [fc * 0.7, min(fc * 1.4, SR / 2.3)], "band", fs=SR, output="sos")
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + B], zi = signal.sosfilt(sos, n[i:i + B], zi=zi)
    tone = saw(1, t) * 0
    f = 110 * 2 ** (2.5 * t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    e = (t / d) ** 2.2
    return (out * 2.5 + tone) * e * g
def sub(m, d, g=1.0):
    t = t_(d + 0.1)
    return np.sin(2 * np.pi * hz(m) * t) * env_adsr(len(t), 0.01, 0.1, 0.9, 0.1, d - 0.11) * g

# ---------- harmony ----------
D2 = 38
PROG = {  # per 2-s bar: (bass root midi, chord voicing)
    "Dm": (38, [62, 65, 69, 74]), "Bb": (34, [62, 65, 70, 74]),
    "F":  (41, [60, 65, 69, 72]), "C":  (36, [60, 64, 67, 72]),
    "Gm": (43, [62, 67, 70, 74]), "A":  (45, [61, 64, 69, 73]),
}
def bar_chord(t):
    seq = ["Dm", "Bb", "F", "C"]
    if t < 8: return "Dm"
    if 28 <= t < 30: return "A"
    if 30 <= t < 40: return ["Dm", "Bb", "Gm", "A", "Dm"][int((t - 30) // 2)]
    if t >= 40: return "Dm"
    return seq[int((t - 8) // 2) % 4]

PADL = np.zeros(N); PADR = np.zeros(N)
def add_pad(notes, t0, d, g, cutoff=2400, att=0.5):
    a, b = pad(notes, d, cutoff, att)
    i = int(t0 * SR); a = a[: N - i]; b = b[: N - i]
    PADL[i:i + len(a)] += a * g; PADR[i:i + len(b)] += b * g

# ---------- arrangement ----------
# HOOK 0-3: dotted-quarter hits on each cut
place(boom(3.2, 70, 30), 0.0, 1.0)
place(braam(D2, 3.0, 1600), 0.0, 0.55)
for k, tt in enumerate([0.0, 0.75, 1.5, 2.25]):
    place(taiko(1.0 if k == 0 else 0.85, 92 if k % 2 == 0 else 80), tt, 0.9, (-0.2, 0.2)[k % 2])
    place(sub(D2 - 12 + (0, 0, 3, 5)[k] * 0, 0.6), tt, 0.35)
for i in range(12):  # 16th pulse under the hook
    tt = i * 0.25
    place(pluck(D2 + 12 + (0, 0, 12, 0)[i % 4], 0.18, 1800), tt, 0.22, 0.25)
add_pad([50, 57, 62], 0.0, 3.0, 0.20, 1400, 0.05)
place(riser(0.75, 500, 6000), 2.25, 0.35)

# TITLE 3-8: big impact then air
place(boom(3.5, 75, 27), 3.0, 1.0)
place(braam(D2, 4.0, 2200), 3.0, 0.75)
place(snare(1.0), 3.0, 0.25)
add_pad([50, 57, 62, 65, 69], 3.0, 5.0, 0.55, 2600, 0.15)
add_pad([74, 77, 81], 4.0, 4.0, 0.18, 3800, 1.2)
for i in range(20):  # gentle 8th ostinato
    tt = 3.0 + i * 0.25
    pat = [0, 12, 7, 12, 0, 12, 5, 12]
    place(pluck(D2 + 12 + pat[i % 8], 0.16, 1500), tt, 0.2 + 0.008 * i, -0.3)
place(riser(2.0, 250, 5000), 6.0, 0.35)

# GROOVE 8-16 then DRUMS 16-30
for bar in range(11):  # bars at 8,10,...,28
    t0 = 8.0 + bar * 2
    if t0 >= 30: break
    name = bar_chord(t0); root, chord = PROG[name]
    add_pad(chord, t0, 2.0, 0.22 + (0.05 if t0 >= 16 else 0), 2400 if t0 < 16 else 3200, 0.25)
    place(sub(root - 12, 1.9, 0.45), t0)
    for i in range(8):  # 16th ostinato on chord tones
        tt = t0 + i * 0.25
        pat = [0, 12, 7, 12, 0, 12, 10, 12] if name in ("Dm", "Gm") else [0, 12, 7, 12, 0, 12, 7, 14]
        place(pluck(root + 12 + pat[i], 0.16, 1800 + 600 * (t0 >= 16)), tt, 0.17, -0.25)
        if t0 >= 16:
            place(pluck(root + 24 + pat[(i + 2) % 8], 0.12, 2600), tt + 0.125, 0.07, 0.35)
    for b in range(4):
        tb = t0 + b * BEAT
        place(kick(1.0), tb, 0.55 if t0 < 16 else 0.7)
        if t0 >= 16:
            if b in (1, 3): place(snare(), tb, 0.30, 0.05)
            for h in range(2): place(hat(), tb + h * 0.25 + 0.125, 0.10, 0.4)
            if b == 0: place(taiko(0.9, 85), tb, 0.5, -0.3)
            if b == 2: place(taiko(0.7, 105), tb + 0.25, 0.4, 0.3)
place(boom(2.2, 60, 30), 16.0, 0.6); place(hat(1, True), 16.0, 0.2)
place(boom(2.2, 60, 30), 23.0, 0.65); place(braam(D2 + 7, 2.0, 1400), 23.0, 0.35)
# chapter hits under the section cuts
for tt in (8.0, 16.0, 23.0): place(snare(1.0), tt, 0.2)
# BUILD 28-30
for i in range(16):
    place(snare(0.4 + 0.6 * i / 16), 28.0 + i * 0.125, 0.35)
place(riser(3.0, 200, 9000), 27.0, 0.55)
add_pad([57, 61, 64, 69, 73], 28.0, 2.0, 0.22, 3600, 0.3)

# CLIMAX 30-40
place(boom(4.0, 80, 26), 30.0, 1.1)
place(braam(D2, 4.0, 2600), 30.0, 0.9)
place(braam(D2 - 2, 3.0, 2200), 35.0, 0.55)
place(boom(3.0, 70, 28), 35.0, 0.8)
for bar in range(5):
    t0 = 30.0 + bar * 2; name = bar_chord(t0); root, chord = PROG[name]
    add_pad([c + 12 for c in chord] + chord, t0, 2.0, 0.22, 4200, 0.12)
    place(brass([root, root + 7, root + 12], 1.9, 0.5), t0, 0.5)
    place(sub(root - 12, 1.9, 0.55), t0)
    for i in range(8):
        tt = t0 + i * 0.25
        pat = [0, 12, 7, 12, 0, 12, 10, 12] if name in ("Dm", "Gm", "Bb") else [0, 12, 7, 12, 0, 12, 7, 14]
        place(pluck(root + 12 + pat[i], 0.16, 2400), tt, 0.18, -0.25)
        place(pluck(root + 24 + pat[(i + 3) % 8], 0.12, 3200), tt + 0.125, 0.09, 0.35)
    for b in range(4):
        tb = t0 + b * BEAT
        place(kick(1.0), tb, 0.75)
        place(taiko(1.0, 80 if b % 2 == 0 else 100), tb, 0.6, (-0.35, 0.35)[b % 2])
        if b in (1, 3): place(snare(1.0), tb, 0.38)
        for h in range(4): place(hat(), tb + h * 0.125, 0.07 + 0.04 * (h % 2), 0.4)
    place(taiko(0.8, 120), t0 + 1.75, 0.45); place(taiko(0.8, 120), t0 + 1.875, 0.45)
place(riser(1.5, 400, 8000), 38.5, 0.45)

# RESOLUTION 40-45
place(boom(5.0, 75, 26), 40.0, 1.0)
place(braam(D2, 5.0, 1800), 40.0, 0.6)
add_pad([50, 57, 62, 64, 69, 74], 40.0, 3.6, 0.36, 2600, 0.05)
place(sub(D2 - 12, 3.5, 0.5), 40.0)
for i, tt in enumerate((40.1, 41.35, 42.6)):  # one soft hit per closing line
    place(taiko(0.8, 75), tt, 0.5)
    place(pluck(D2 + 24 + (0, 5, 9)[i], 0.6, 1500), tt, 0.22, 0.2)
place(boom(2.2, 55, 28), 44.0, 0.45)

# ---------- mix ----------
def reverb(x, secs=2.4, seed=7):
    g = np.random.default_rng(seed); n = int(secs * SR); t = np.arange(n) / SR
    ir = g.standard_normal(n) * np.exp(-t * 6.9 / secs); ir = lp(ir, 6000); ir[0] = 0
    return signal.fftconvolve(x, ir / np.sqrt(np.sum(ir ** 2)))[: len(x)]
PADL = hp(PADL, 120); PADR = hp(PADR, 120)
L += PADL; R += PADR
wetL = reverb(L, 2.6, 1); wetR = reverb(R, 2.6, 2)
L = L + 0.22 * wetL; R = R + 0.22 * wetR
mix = np.stack([L, R], 1)
mix = lp(hp(mix.T, 28), 15500, 2).T
# glue: soft clip after normalising
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
fade = np.ones(N); fn = int(0.9 * SR); fade[-fn:] = np.linspace(1, 0, fn) ** 2
mix *= fade[:, None]
mix *= 0.89
import wave
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", sys.argv[1])
