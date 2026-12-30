"""Versi elegan: potongan ikut rentak lagu, tirai pembuka, tiga panel, tajuk emas serif. Output HDR (HLG).
Guna: python3 bina_elegan.py <folder_kerja>
Perlu dalam folder kerja: src/7553-7556.mov, src/7559.mov, hook.mp3, aisyah2.mp3,
dan font/pf-500-normal.ttf, font/pf-500-italic.ttf (Playfair Display)."""
import subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WD = sys.argv[1]
W, H, FPS = 1080, 1920, 30
B = 0.4437                     # satu pukulan lagu (135 BPM), diukur dari klip asal
BEATS = 40
END = round(BEATS * B * FPS) / FPS
IVORY = np.array([.87, .86, .825], np.float32)   # nilai kod HLG
GOLD = np.array([.82, .765, .56], np.float32)

# suara: (fail, mula, tamat, masa dalam video)
VO = [("hook", 0, 3.70, 0.0), ("aisyah2", 9.72, 11.66, 12 * B), ("aisyah2", 11.72, 13.72, 16.4 * B),
      ("aisyah2", 13.80, 18.16, 24.2 * B), ("hook", 3.74, 6.0, 34.3 * B)]

# (pukulan mula, jenis, [(klip, mula, laju, zum, pusat-x, pusat-y)])
SHOTS = [
    (0, "tirai_buka", [("7559", 0, 1, 1.25, .35, .80)]),
    (4, "biasa", [("7559", 1.0, 1, 1.75, .28, .84)]),
    (6, "biasa", [("7559", 2.0, 1, 1.55, .75, .76)]),
    (8, "panel", [("7559", 3.2, 1, 1.25, .5, .60), ("7556", 3.0, 1, 1.35, .5, .64), ("7554", 1.3, 1, 1.0, .5, .82)]),
    (12, "biasa", [("7556", 3.6, 1, 1.45, .6, .66)]),
    (14, "biasa", [("7556", 6.8, 1, 1.75, .5, .66)]),
    (16, "biasa", [("7554", 1.3, 1, 1.30, .45, .92)]),
    (18, "biasa", [("7553", 5.0, 1, 1.45, .75, .88)]),
    (20, "kilat", [("7555", 0.0, 3.4, 1.1, .5, .6)]),
    (22, "kilat", [("7555", 5.4, 3.4, 1.15, .5, .62)]),
    (24, "tajuk", [("7554", 0.0, .8, 1.0, .5, .5)]),
    (26, "tajuk", [("7553", 0.0, 1, 1.12, .35, .42)]),
    (34, "biasa", [("7559", 0.4, 1, 1.5, .30, .84)]),
    (36, "tirai_tutup", [("7559", 1.35, 1, 1.25, .45, .80)]),
]
# sari kata ringkas: (mula, tamat, teks, saiz, y)
CAP = [
    (-0.4, 1.60, "Cuba teka.", 190, 400), (1.63, 3.62, "Apa benda kat|belakang diorang ni?", 100, 280),
    (12 * B + .1, 12 * B + 1.95, "Penari tengah raptai", 104, 1390),
    (16.4 * B + .15, 16.4 * B + .92, "Gendang?", 130, 1370), (16.4 * B + .95, 19.9 * B, "Dah ready dah!", 130, 1370),
    (34.3 * B, 34.3 * B + 1.25, "Siapa tahu|jawapan dia,", 124, 270), (34.3 * B + 1.3, END, "komen!", 190, 400),
]


def ease(x):
    x = min(max(x, 0), 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x):
    return 1 - (1 - min(max(x, 0), 1)) ** 4


@lru_cache(None)
def font(kind, size):
    return ImageFont.truetype(f"{WD}/font/pf-500-{kind}.ttf", size)


@lru_cache(None)
def text(txt, kind, size, track=0):
    """Topeng teks dan bayang lembut (alfa 0-1) selebar skrin."""
    f = font(kind, size)
    lines = txt.split("|")
    lh = int(size * 1.22)
    im = Image.new("L", (W, lh * len(lines) + 160), 0)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        wd = sum(f.getlength(c) + track for c in l) - track if track else f.getlength(l)
        x = (W - wd) / 2
        y = 70 + i * lh
        if track:
            for c in l:
                d.text((x, y), c, 255, font=f)
                x += f.getlength(c) + track
        else:
            d.text((x, y), l, 255, font=f)
    a = np.asarray(im, np.float32) / 255
    return a, np.clip(cv2.GaussianBlur(a, (0, 0), 16) * 1.5, 0, .72)


def put(fr, t, a, b, txt, kind, size, y, col, track=0, fin=.35, fout=.2, rise=22):
    if not a <= t < b:
        return
    k = out((t - a) / fin) * (1 if b >= END else min((b - t) / fout, 1))
    m, sh = text(txt, kind, size, track)
    y0 = int(y - 70 + rise * (1 - out((t - a) / fin)))
    z = fr[y0:y0 + m.shape[0]]
    z *= (1 - sh[..., None] * k)
    z += (col - z) * (m[..., None] * k)


def frames(clip, ss, sp, n):
    """n bingkai 16-bit; klip laju dipurata supaya ada kabur gerakan semula jadi."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f"{WD}/src/{clip}.mov", "-t", f"{n / FPS * sp + .5}",
                          "-map", "0:v:0", "-vf", "fps=30,zscale=min=bt2020nc:rin=tv:m=gbr:r=pc,format=gbrp16le,format=rgb48le",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    size = W * H * 6
    pos = -1
    last = None
    for i in range(n):
        lo, hi = int(i * sp), max(int((i + 1) * sp) - 1, int(i * sp))
        acc = []
        while pos < hi:
            buf = p.stdout.read(size)
            pos += 1
            if len(buf) < size:
                continue
            last = np.frombuffer(buf, np.uint16).reshape(H, W, 3)
            if pos >= lo:
                acc.append(last)
        yield last if len(acc) < 2 else np.mean(acc, axis=0, dtype=np.float32).astype(np.uint16)
    p.kill()


def view(src, z, cx, cy, w=W, h=H):
    """Potong + zum subpiksel."""
    cw, ch = w / z, h / z
    x = (W - cw) * cx
    y = min(max(H * cy - ch / 2, 0), H - ch) if h != H else (H - ch) * cy
    M = np.float32([[1 / z, 0, x], [0, 1 / z, y]])
    r = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return r.astype(np.float32) / 65535


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .14 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None]


def grade(f):
    f = np.clip(f, 0, 1)
    f = f + .30 * f * (1 - f) * (f + .12)                  # angkat ton tengah dan cerah, bayang kekal pekat
    g = f.mean(2, keepdims=True)
    f = g + (f - g) * 1.14
    return f * np.array([1.012, 1.0, .975], np.float32) * VIG


def hair(fr, y, k):
    """Garis emas halus."""
    y = int(y)
    if k > 0 and 0 <= y < H - 3:
        x = int(W / 2 * k)
        fr[y:y + 3, W // 2 - x:W // 2 + x] = GOLD


def curtain(fr, k, c=.68):
    """k=0: jalur nipis, k=1: skrin penuh."""
    if k >= .999:
        return fr
    h = H * (.40 + .60 * k)
    y0 = max(c * H - h / 2 * (1 + (c - .5) * 0), 0) * (1 - k)
    y1 = min(y0 + h, H)
    y0, y1 = int(y0), int(y1)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (108, 192), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)) * (.42 + .3 * k)
    bg[y0:y1] = fr[y0:y1]
    hair(bg, y0 - 3, 1)
    hair(bg, y1, 1)
    return bg


def shot(i):
    b0, kind, cl = SHOTS[i]
    f0 = round(b0 * B * FPS)
    f1 = round((SHOTS[i + 1][0] if i + 1 < len(SHOTS) else BEATS) * B * FPS)
    n = f1 - f0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-vf", "format=gbrp16le,zscale=min=gbr:rin=pc:pin=bt2020:tin=arib-std-b67:m=bt2020nc:r=tv:p=bt2020:t=arib-std-b67:d=error_diffusion,format=yuv420p10le",
                            "-c:v", "libx265", "-preset", "veryfast", "-crf", "18", "-tag:v", "hvc1", "-x265-params",
                            "log-level=error:pools=2:frame-threads=1:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited",
                            "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", f"{WD}/bhg{i:02}.mp4"], stdin=subprocess.PIPE)
    gens = [frames(c, ss, sp, n) for c, ss, sp, *_ in cl]
    for j in range(n):
        t = (f0 + j) / FPS
        u = j / n
        srcs = [next(g) for g in gens]
        if kind == "panel":
            fr = np.zeros((H, W, 3), np.float32) + np.float32(.035)
            ph = 632
            for k, (s, (_, _, _, z, cx, cy)) in enumerate(zip(srcs, cl)):
                a = out((t - (b0 + k) * B) / .38)
                if a <= 0:
                    continue
                pan = view(s, z * (1.10 - .10 * a + .03 * u), cx, cy, W, ph)
                x = int((1 - a) * W) * (1 if k % 2 == 0 else -1)
                y = k * (ph + 12)
                if x >= 0:
                    fr[y:y + ph, x:] = pan[:, :W - x]
                else:
                    fr[y:y + ph, :x] = pan[:, -x:]
            fr = grade(fr)
            for k in (1, 2):
                hair(fr, k * (ph + 12) - 8, out((t - (b0 + k) * B) / .5))
        else:
            _, _, _, z, cx, cy = cl[0]
            fr = grade(view(srcs[0], z * (1 + .07 * u) * (1.0 if kind != "kilat" else 1 + .10 * u), cx, cy))
        if kind == "tirai_buka":
            fr = curtain(fr, ease((t - .55) / 1.1))
        if kind == "tirai_tutup":
            fr = curtain(fr, 1 - ease((t - (END - 1.15)) / 1.05))
        if b0 in (8, 24):                               # kilauan lembut pada pukulan utama
            fr = fr + (np.float32(.82) - fr) * (.75 * np.exp(-(t - b0 * B) * 9))
        if kind == "tajuk":
            t0 = 24 * B
            fr *= 1 - (.34 + .22 * np.exp(-(((yy[:, :1] - 780) / 520) ** 2)))[..., None] * ease((t - t0 - .15) / .7)
            e = 34 * B
            put(fr, t, t0 + .25, e, "KARNIVAL", "normal", 60, 300, IVORY, 28, .7)
            put(fr, t, t0 + .50, e, "Truly|Terengganu", "italic", 178, 385, IVORY, 0, .9, rise=40)
            hair(fr, 860, out((t - t0 - 1.0) / .9) * .32)
            put(fr, t, t0 + .75, e, "1 – 5 Januari 2027", "normal", 92, 895, IVORY, 0, .7)
            put(fr, t, t0 + 2.05, e, "DATARAN SHAHBANDAR", "normal", 54, 1035, IVORY, 9, .7)
            put(fr, t, t0 + 3.35, e, "KUALA TERENGGANU", "normal", 54, 1115, IVORY, 9, .7)
        for a, b, tx, size, y in CAP:
            if a <= t < b:
                hh = size * 1.22 * (tx.count("|") + 1)
                k = .50 * min(1, (t - a) / .3, 1 if b >= END else (b - t) / .2)
                fr *= 1 - k * np.exp(-(((yy[:, :1] - y - hh / 2) / (hh * .5 + 170)) ** 2))[..., None]
            put(fr, t, a, b, tx, "italic", size, y, IVORY)
        enc.stdin.write((np.clip(fr, 0, 1) * 65535 + .5).astype(np.uint16).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit(f"gagal: shot {i}")


def pcm(f, ss=0, d=None):
    cut = ["-t", str(d)] if d else []
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), *cut, "-i", f"{WD}/{f}", "-map", "0:a:0", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()


def audio():
    sr = 48000
    N = int(END * sr)
    tt = np.arange(N) / sr
    # lagu asal klip 7556, diulang tepat setiap 16 pukulan
    src = pcm("src/7556.mov")
    L, fade = int(16 * B * sr), int(.03 * sr)
    bed = np.zeros((N + sr, 2), np.float32)
    for k in range(3):
        s = src[int(.07 * sr):int(.07 * sr) + L + fade].copy()
        r = np.linspace(0, 1, fade)[:, None]
        s[-fade:] *= r[::-1]
        if k:
            s[:fade] *= r
        e = min(k * L + len(s), len(bed))
        bed[k * L:e] += s[:e - k * L]
    bed = bed[:N]
    # lapisan halus: dentum rendah pada pukulan utama dan desir sebelum turun
    fx = np.zeros(N, np.float32)
    rng = np.random.default_rng(3)
    for b, g in [(0, .5), (8, 1), (9, .6), (10, .6), (24, 1), (34, .6)]:
        x = tt - b * B
        m = x >= 0
        fx[m] += g * .55 * np.sin(2 * np.pi * (48 * x[m] + 5.5 * (1 - np.exp(-x[m] * 14)))) * np.exp(-x[m] * 5.5)
    for b in (8, 24):
        x = (tt - (b * B - 1.1)) / 1.1
        m = (x > 0) & (x < 1)
        ns = np.convolve(rng.normal(size=m.sum()), np.ones(9) / 9, "same")
        fx[m] += .20 * ns * x[m] ** 3
    # suara
    vo = np.zeros((N, 2), np.float32)
    env = np.zeros(N, np.float32)
    for f, a, b, o in VO:
        s = pcm(f + ".mp3", a, b - a)
        q = int(.02 * sr)
        s[:q] *= np.linspace(0, 1, q)[:, None]
        s[-q:] *= np.linspace(1, 0, q)[:, None]
        p = int(o * sr)
        e = min(p + len(s), N)
        vo[p:e] += s[:e - p]
        env[p:e] = 1
    k = int(.16 * sr)
    c = np.cumsum(np.pad(env, (k, k)))
    env = ((c[2 * k:] - c[:-2 * k]) / (2 * k))[:N]
    for name, x in (("a_bed", bed), ("a_vo", vo), ("a_fx", np.repeat(fx[:, None], 2, 1)), ("a_env", np.repeat(env[:, None], 2, 1))):
        with wave.open(f"{WD}/{name}.wav", "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())

    def norm(name, chain, lufs):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{name}.wav", "-af", chain, "-ar", "48000", f"{name}2.wav"], cwd=WD, check=True)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{name}2.wav", "-af", "ebur128", "-f", "null", "-"], cwd=WD, capture_output=True, text=True).stderr
        return pcm(f"{name}2.wav")[:N] * 10 ** ((lufs - float(e.split("I:")[-1].split("LUFS")[0])) / 20)
    bed = norm("a_bed", "highpass=f=45,bass=g=4:f=95,equalizer=f=320:t=q:w=1:g=-2.5,treble=g=2:f=6500,acompressor=threshold=-20dB:ratio=2.5:attack=12:release=140,extrastereo=m=1.3", -14)
    vo = norm("a_vo", "highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2", -14.5)
    m = min(len(bed), len(vo), N)
    mix = bed[:m] * (1 - .60 * env[:m, None]) + vo[:m] + fx[:m, None] * .55
    q = int(.02 * sr)
    mix[-q:] *= np.linspace(1, 0, q)[:, None]
    mix.astype("<f4").tofile(f"{WD}/mix.raw")


if __name__ == "__main__":
    only = [int(x) for x in sys.argv[2:]]
    if not only:
        audio()
    with Pool(4) as p:
        p.map(shot, only or sorted(range(len(SHOTS)), key=lambda i: SHOTS[i][0] - (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else BEATS)), chunksize=1)
    open(f"{WD}/senarai.txt", "w").write("".join(f"file 'bhg{i:02}.mp4'\n" for i in range(len(SHOTS))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "senarai.txt", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "mix.raw",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-tag:v", "hvc1", "-af", "alimiter=limit=0.84:level=0", "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", "tiktok_elegan.mp4"], cwd=WD, check=True)
