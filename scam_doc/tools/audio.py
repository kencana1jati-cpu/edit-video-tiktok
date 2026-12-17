#!/usr/bin/env python3
"""Sound design + mix for the scam documentary. Everything here is synthesised (no third-party audio):
 - original subtle investigative score (low drone, soft pulse, sparse bell notes), A minor, 84 BPM
 - paper/pen foley synthesised from filtered noise: pen, pencil, marker, paper slide, paper tear, stamp, tap, whoosh
 - original dialogue (assets/media/vo.wav) kept untouched; music ducks under it; final loudness -14 LUFS (ffmpeg loudnorm)
Usage: python3 tools/audio.py   (reads assets/media/cues.json written by tools/gen.mjs)"""
import json, subprocess, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
M = "assets/media/"
cfg = json.load(open(M + "cues.json")); DUR = cfg["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(11)

def bp(x, lo, hi, o=4): return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, o=4): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def env_ad(n, a, r): e = np.ones(n); na, nr = int(a * SR), int(r * SR); e[:na] = np.linspace(0, 1, na) if na else 1; e[-nr:] *= np.linspace(1, 0, nr) if nr else 1; return e
def db(x): return 10 ** (x / 20)

# ---------------- foley ----------------
def strokes_env(d, rate):  # pen-on-paper: bursts of strokes with tiny lifts
    n = int(d * SR); e = np.zeros(n); t = 0
    while t < n:
        L = int(SR * rng.uniform(0.6, 1.4) / rate); g = int(SR * rng.uniform(0.01, 0.05))
        seg = np.sin(np.linspace(0, np.pi, max(L, 2))) ** 0.6 * rng.uniform(0.6, 1.0)
        e[t:t + L] = seg[: max(0, min(L, n - t))]; t += L + g
    return e
def sfx(kind, d):
    d = max(0.12, min(d, 2.4)); n = int(d * SR); w = rng.standard_normal(n)
    if kind == "pen":
        x = bp(w, 2200, 7000) * strokes_env(d, 9) + 0.3 * bp(w, 900, 2000) * strokes_env(d, 9); g = -34
    elif kind == "pencil":
        crack = (rng.random(n) < 0.004) * rng.standard_normal(n) * 3
        x = (bp(w, 3000, 9500) + bp(crack, 2000, 8000)) * strokes_env(d, 11); g = -34
    elif kind == "marker":
        sq = np.sin(2 * np.pi * np.cumsum(1400 + 300 * np.sin(np.linspace(0, 9, n))) / SR) * 0.15
        x = (bp(w, 900, 3200) + sq) * strokes_env(d, 4.5); g = -28
    elif kind == "slide":
        crink = (rng.random(n) < 0.003) * rng.standard_normal(n) * 4
        x = (lp(w, 3500) + bp(crink, 1500, 7000)) * np.sin(np.linspace(0, np.pi, n)) ** 1.5; g = -27
    elif kind == "tear":
        dens = np.linspace(0.004, 0.05, n); crack = (rng.random(n) < dens) * rng.standard_normal(n) * 3
        x = (bp(crack, 1200, 9000) + 0.35 * bp(w, 800, 5000)) * env_ad(n, 0.02, 0.15); g = -22
    elif kind == "stamp":
        t = np.arange(n) / SR; x = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 18) * 3 + bp(w, 400, 3000) * np.exp(-t * 60); g = -22
    elif kind == "tap":
        t = np.arange(n) / SR; x = bp(w, 1500, 6000) * np.exp(-t * 90) * 2; g = -26
    elif kind == "whoosh":
        x = np.zeros(n); k = 32
        for i in range(k):  # band sweeping up then down
            a, b = i * n // k, (i + 1) * n // k; f = 500 + 3500 * np.sin(np.pi * (i + 0.5) / k)
            x[a:b] = bp(w, f * 0.6, min(f * 1.6, 20000), 2)[a:b]
        x *= np.sin(np.linspace(0, np.pi, n)) ** 2; g = -30
    else:
        return np.zeros(n)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    return x * db(g)

fx = np.zeros(N)
def place(sig, t):
    a = int(t * SR); b = min(N, a + len(sig))
    if a < N: fx[a:b] += sig[: b - a]
for c in cfg["cues"]:
    place(sfx(c["k"], c["d"]), c["t"])
# soft cinematic impacts: the hook, the loss, the closing message
def boom(g):
    n = int(2.2 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 48 * t) + 0.5 * np.sin(2 * np.pi * 72 * t)) * np.exp(-t * 2.2) + lp(rng.standard_normal(n), 300) * np.exp(-t * 5) * 0.6
    return s / np.abs(s).max() * db(g)
place(boom(-19), 0.0); place(boom(-21), 2.72); place(boom(-22), 77.95); place(boom(-19), 99.9)

# ---------------- score ----------------
t = np.arange(N) / SR
A = 55.0
drone = (np.sin(2 * np.pi * A * t) + 0.5 * np.sin(2 * np.pi * A * 1.5 * t + 0.3) + 0.25 * np.sin(2 * np.pi * A * 2 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.05 * t))
pad = lp(rng.standard_normal(N), 400) * 0.6
music = drone * 0.5 + pad * 0.25
beat = 60 / 84
notes = [220.0, 261.63, 329.63, 246.94, 220.0, 196.0, 174.61, 164.81]  # A minor line
def pluck(f, d, amp):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt)) * np.exp(-tt * 3.2) * amp
music_n = np.zeros(N)
k = 0; tb = 3.0
while tb < DUR - 1:
    # pulse on every beat (soft low pluck), bell note every 2 bars except during the loss moment
    music_n_seg = pluck(A * 2, 0.6, 0.35)
    a = int(tb * SR); b = min(N, a + len(music_n_seg)); music_n[a:b] += music_n_seg[: b - a]
    if k % 8 == 0 and not (74.5 < tb < 79):
        s = pluck(notes[(k // 8) % len(notes)] * 2, 2.5, 0.22); b = min(N, a + len(s)); music_n[a:b] += s[: b - a]
    tb += beat; k += 1
music = music + lp(music_n, 5000)
# arrangement envelope: quiet hook, build, dip at the loss (75.2-78.3), lift for the lessons/closing
envp = [(0, 0.35), (3.0, 0.7), (34, 0.85), (74.8, 0.85), (75.4, 0.15), (78.3, 0.15), (79.5, 0.8), (97.4, 0.85), (99.5, 1.1), (103.5, 1.0), (DUR, 0.0)]
ae = np.interp(t, [p[0] for p in envp], [p[1] for p in envp])
music *= ae
music = music / (np.sqrt(np.mean(music ** 2)) + 1e-9) * db(-27)

wavfile.write(".work/music.wav", SR, music.astype(np.float32))
wavfile.write(".work/fx.wav", SR, fx.astype(np.float32))
# mix with ffmpeg: duck the music under the voice (sidechain), then normalise to -14 LUFS, TP -1.5
fc = ("[0:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={d},asplit=3[vo][sc][sc2];"
      "[1:a]aformat=channel_layouts=mono[mu];[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[duck];"
      "[2:a]aformat=channel_layouts=mono[fx0];[fx0][sc2]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=300:makeup=1[fx];"
      "[vo][duck][fx]amix=inputs=3:normalize=0:duration=first,atrim=0:{d},"
      "loudnorm=I=-14:TP=-1.5:LRA=9,volume=1.3dB,aformat=channel_layouts=stereo,aresample=48000[out]").format(d=DUR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", M + "vo.wav", "-i", ".work/music.wav", "-i", ".work/fx.wav", "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le", M + "mix.wav"], check=True)
print("mix.wav written")
