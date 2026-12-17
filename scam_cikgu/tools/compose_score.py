#!/usr/bin/env python3
"""Original underscore for the TIJ100 scam street interview, synthesised from scratch
(no samples, no third-party music): wholly owned and royalty-free.
100 BPM; dark cold open, building story, drop on RM600, warm advice, end chord.
 0-2.7 hook swell | 2.7 arrive at KTCC, soft pulse | 19.7 sea reveal, pads open |
 31.9 drawbridge lift | 42.4-49.7 drops away for wind and waves | 49.7 returns | 57.9 end chord.
Usage: python3 tools/compose_score.py keys.json out.wav"""
import sys, numpy as np
from scipy import signal
import json
K = json.load(open(sys.argv[1]))
SR = 48000; DUR = K["dur"]; N = int(SR * DUR); rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N); BEAT = 60 / 100
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def t_(d): return np.arange(int(d * SR)) / SR
def place(x, t, g=1.0, pan=0.0):
    i = int(round(t * SR)); x = x[: max(0, N - i)]
    L[i:i+len(x)] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414
    R[i:i+len(x)] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def lp(x, fc): return signal.sosfilt(signal.butter(2, fc, "low", fs=SR, output="sos"), x)
def hp(x, fc): return signal.sosfilt(signal.butter(2, fc, "high", fs=SR, output="sos"), x)

def pad(notes, d, bright=1800):
    t = t_(d); x = np.zeros_like(t)
    for m in notes:
        for det in (-0.07, 0.0, 0.07):
            f = hz(m) * 2 ** (det / 12)
            x += 2 * ((f * t + rng.random()) % 1) - 1
    x = lp(x / (3 * len(notes)), bright)
    a = min(1.2, d / 3); e = np.minimum(1, t / a) * np.minimum(1, (d - t) / min(1.5, d / 3))
    return x * e
def pluck(m, d=0.9):
    t = t_(d); f = hz(m)
    x = (np.sin(2*np.pi*f*t) + 0.35*np.sin(4*np.pi*f*t) + 0.12*np.sin(6*np.pi*f*t)) * np.exp(-t * 5.5)
    return x * np.minimum(1, t / 0.004)
def bass(m, d):
    t = t_(d); x = np.sin(2*np.pi*hz(m)*t) + 0.2*np.sin(4*np.pi*hz(m)*t)
    return x * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.2)
def swell(d, f0=200, f1=2400):
    t = t_(d); n = rng.standard_normal(len(t)); out = np.zeros_like(n); B = 512
    for i in range(0, len(n), B):
        fc = f0 * (f1 / f0) ** (i / len(n)); out[i:i+B] = n[i:i+B]
    out = lp(out, f1) * (t / d) ** 2.2
    return out
def kick(): t = t_(0.4); return np.sin(2*np.pi*(45 + 60*np.exp(-t*30))*t) * np.exp(-t*9)
def shaker():
    t = t_(0.09); return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 45)

# chord loop (D, Bm, G, A) in two-bar steps
CH = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]
ROOT = [38, 35, 31, 33]
BAR = 4 * BEAT
def section(t0, t1, lvl_pad, arp=True, pulse=False, bright=1800, oct_up=False):
    t = t0; k = 0
    while t < t1 - 0.05:
        d = min(2 * BAR, t1 - t); c = CH[k % 4]
        place(pad(c, d + 0.8, bright), t, lvl_pad * 0.5, 0)
        place(bass(ROOT[k % 4], d), t, lvl_pad * 0.55)
        if arp:
            seq = [c[0] + 12, c[2], c[3], c[1] + 12] * 4
            for j in range(int(d / (BEAT / 2))):
                tt = t + j * BEAT / 2
                place(pluck(seq[j % len(seq)] + (12 if oct_up else 0)), tt, 0.16, -0.4 if j % 2 else 0.4)
        if pulse:
            for j in range(int(d / BEAT)):
                place(kick(), t + j * BEAT, 0.28)
                place(shaker(), t + j * BEAT + BEAT / 2, 0.05, 0.5)
        t += d; k += 1

# --- arrangement driven by the edit's key moments (keys.json) ---
H, RMh, S, RM, ADV, TL = K["hook_end"], K["hook_rm"], K["story"], K["rm"], K["advice"], K["tail"]
place(pad([35, 47, 54], H + 0.6, 700), 0.0, 0.30)                 # dark drone under the cold open
place(swell(max(0.5, RMh - 0.1), 120, 1800), 0.0, 0.22)
section(H, S, 0.50, arp=True, pulse=False, bright=1500)          # intro / terjah
section(S, S + (RM - S) / 2, 0.58, arp=True, pulse=True, bright=1900)   # the story builds
section(S + (RM - S) / 2, RM - 0.3, 0.64, arp=True, pulse=True, bright=2700, oct_up=True)
place(swell(1.6, 200, 3000), RM - 1.9, 0.12)
place(pad([35, 47], (ADV - RM) + 0.8, 320), RM - 0.2, 0.30)      # drops away on RM600
section(ADV, TL, 0.52, arp=True, pulse=False, bright=2200)        # the advice: warmer
place(pad([38, 50, 57, 62, 66, 69], DUR - TL, 2400), TL, 0.62)    # end chord
for j, m in enumerate([74, 69, 66, 62]): place(pluck(m, 1.4), TL + j * 0.3, 0.14)
# room: simple stereo reverb by decaying noise convolution
ir = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.2)
irL, irR = lp(ir, 5000) * 0.02, lp(np.roll(ir, 911), 5000) * 0.02
L2 = L + signal.fftconvolve(L, irL)[:N]; R2 = R + signal.fftconvolve(R, irR)[:N]
st = np.stack([hp(L2, 35), hp(R2, 35)], 1)
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl) ** 2
st *= fade[:, None]; st /= np.max(np.abs(st)) / 0.9
from scipy.io import wavfile
wavfile.write(sys.argv[2], SR, (st * 32767).astype(np.int16)); print("score:", sys.argv[1])
