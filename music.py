#!/usr/bin/env python3
"""Synthesize a royalty-free upbeat chill track. Usage: python3 music.py seconds out.wav"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter, butter

DUR = float(sys.argv[1])
OUT = sys.argv[2]
SR = 44100
BPM = 104
BEAT = 60 / BPM
N = int(SR * (DUR + 1))
t = np.arange(N) / SR
mix = np.zeros((N, 2))
rng = np.random.default_rng(7)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, a=0.01, r=0.3):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    e *= np.exp(-np.arange(n) / (r * SR))
    return e


def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    mix[i:i + len(sig), 0] += sig * gain * (1 - pan) / 2 * 2 ** 0.5
    mix[i:i + len(sig), 1] += sig * gain * (1 + pan) / 2 * 2 ** 0.5


# progression vi-IV-I-V in C: Am F C G  (bright, nostalgic)
CHORDS = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
BASS = [45, 41, 48, 43]
bar = 4 * BEAT
nbars = int(DUR / bar) + 2
intro_bars = 2  # kick enters after the title

for b in range(nbars):
    t0 = b * bar
    ch = CHORDS[b % 4]
    # warm pad: detuned saws, low-passed
    n = int(bar * SR * 1.05)
    tt = np.arange(n) / SR
    pad = np.zeros(n)
    for m in ch:
        for det in (-0.12, 0.12):
            f = midi(m + det)
            pad += 2 * ((tt * f) % 1) - 1
    bb, aa = butter(2, 1400 / (SR / 2))
    pad = lfilter(bb, aa, pad) / len(ch) / 2
    e = np.minimum(1, tt / 0.25) * np.minimum(1, (bar * 1.05 - tt) / 0.2)
    add(pad * e, t0, gain=0.16)
    # bass on beats 1 and 3 + syncopation
    for off, L in [(0, 1.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)]:
        n = int(L * BEAT * SR)
        tt = np.arange(n) / SR
        f = midi(BASS[b % 4])
        s = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
        add(s * env(n, 0.005, 0.35), t0 + off * BEAT, gain=0.32 if b >= intro_bars else 0.12)
    # pluck arpeggio in 8ths
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    for k, idx in enumerate(pattern):
        m = ch[idx] + 12
        n = int(0.5 * SR)
        tt = np.arange(n) / SR
        f = midi(m)
        s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt))
        pan = -0.4 if k % 2 else 0.4
        add(s * env(n, 0.002, 0.12), t0 + k * BEAT / 2, pan, gain=0.11)
        add(s * env(n, 0.002, 0.12), t0 + k * BEAT / 2 + 3 * BEAT / 4, -pan, gain=0.035)  # echo
    # drums
    if b >= intro_bars:
        for q in range(4):
            n = int(0.35 * SR)
            tt = np.arange(n) / SR
            f = 110 * np.exp(-tt * 30) + 45
            kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
            add(kick, t0 + q * BEAT, gain=0.55)
            if q in (1, 3):  # clap/snare
                n2 = int(0.25 * SR)
                nz = rng.standard_normal(n2)
                bb, aa = butter(2, [900 / (SR / 2), 6000 / (SR / 2)], btype="band")
                sn = lfilter(bb, aa, nz) * np.exp(-np.arange(n2) / SR * 18)
                add(sn, t0 + q * BEAT, gain=0.35)
            for h in (0.5,):  # off-beat hats
                n3 = int(0.06 * SR)
                bb, aa = butter(2, 7000 / (SR / 2), btype="high")
                hat = lfilter(bb, aa, rng.standard_normal(n3)) * np.exp(-np.arange(n3) / SR * 60)
                add(hat, t0 + (q + h) * BEAT, pan=0.3, gain=0.18)

# sidechain-ish pump on pads/bass feel: gentle global duck on beats
beat_phase = (t % BEAT) / BEAT
duck = 1 - 0.25 * np.exp(-beat_phase * 8) * (t > intro_bars * bar)
mix *= duck[:, None]

mix = mix[: int(DUR * SR)]
tt = np.arange(len(mix)) / SR
fade = np.minimum(1, tt / 1.0) * np.minimum(1, (DUR - tt) / 2.0)
mix *= fade[:, None]
mix /= np.abs(mix).max() * 1.12
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))
print("wrote", OUT, f"{DUR:.1f}s")
