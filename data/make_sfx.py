# Synthesize SFX (no downloads): pop, whoosh, impact, tick, riser -> video/public/sfx/*.wav (48 kHz stereo)
import numpy as np, wave
SR = 48000
rng = np.random.default_rng(7)
def save(name, x, pan_w=0.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    # tiny stereo widening via delayed copy
    d = int(SR * 0.0007); r = np.concatenate([np.zeros(d), x])[:len(x)]
    st = np.stack([x, (1 - pan_w) * x + pan_w * r], 1)
    with wave.open(f"video/public/sfx/{name}.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
def env(n, a, d):  # attack / exponential decay
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lowpass(x, k):  # one-pole, k in (0,1)
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y
def bandsweep(n, f0, f1, q=0.08):
    # noise through a moving resonant one-pole pair approximation (state-variable filter)
    x = rng.standard_normal(n); f = np.geomspace(f0, f1, n)
    low = band = 0.0; out = np.zeros(n)
    for i in range(n):
        F = 2 * np.sin(np.pi * f[i] / SR)
        low += F * band; high = x[i] - low - q * 10 * band; band += F * high
        out[i] = band
    return out

# POP: bubbly pitch drop + click
for k, base in enumerate([900, 1050, 1200]):
    n = int(SR * 0.12); t = np.arange(n) / SR
    freq = base * np.exp(-t * 28) + 180
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(ph) * env(n, 0.002, 0.035)
    x[:120] += rng.standard_normal(120) * np.linspace(0.6, 0, 120)
    save(f"pop{k+1}", x, 0.3)
# WHOOSH: swept band noise, swelling then fading
n = int(SR * 0.55); t = np.linspace(0, 1, n)
x = bandsweep(n, 250, 3500, 0.035) * (np.sin(np.pi * t) ** 1.6) * (0.4 + t)
save("whoosh", x, 0.6)
n = int(SR * 0.35); t = np.linspace(0, 1, n)
save("whoosh_short", bandsweep(n, 500, 5000, 0.035) * np.sin(np.pi * t) ** 2, 0.6)
# IMPACT: sub thump + noisy crack + short tail
n = int(SR * 0.9); tt = np.arange(n) / SR
sub = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-tt * 20)) / SR) * env(n, 0.003, 0.28)
crack = lowpass(rng.standard_normal(n), 0.25) * env(n, 0.001, 0.025)
tail = lowpass(lowpass(rng.standard_normal(n), 0.03), 0.03) * env(n, 0.01, 0.3) * 4
save("impact", sub * 1.0 + crack * 0.6 + tail, 0.5)
# TICK: short bright tick for keyword pops
n = int(SR * 0.05); tt = np.arange(n) / SR
save("tick", np.sin(2 * np.pi * 2400 * tt) * env(n, 0.0005, 0.01) + rng.standard_normal(n) * env(n, 0.0002, 0.003) * 0.4)
# RISER: for map intro
n = int(SR * 0.8); t = np.linspace(0, 1, n)
save("riser", bandsweep(n, 200, 6000, 0.03) * t ** 2.2 + np.sin(2 * np.pi * np.cumsum(200 + 900 * t ** 2) / SR) * t ** 3 * 0.3, 0.6)
print("ok")
