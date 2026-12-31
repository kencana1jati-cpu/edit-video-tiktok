"""2026 -> 2027 TikTok edit: watermark clean-up, beat-synced retime, VFX, titles, sound design.

usage: python edit_2026_to_2027.py WORKDIR prep|audio|preview T...|render|mux
WORKDIR holds in.mov, a.wav (48k stereo rip), fr/%03d.png, seg.tflite and anton.ttf.
"""
import os, subprocess, sys
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 14.0
BOOM, MORPH = 4.52, 7.06          # output seconds
# output time -> source time (beats of the soundtrack land on x.06)
WARP = PchipInterpolator([0, 3.5, BOOM, 6.0, MORPH, 8.6, 11.9, DUR], [0, 1.95, 2.50, 3.35, 5.05, 5.95, 9.2, 9.95])
WD = sys.argv[1]
p = lambda *a: os.path.join(WD, *a)
cv2.setNumThreads(1)


def prep(k, n):
    import mediapipe as mp
    from mediapipe.tasks import python as P
    from mediapipe.tasks.python import vision as V
    seg = V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(
        base_options=P.BaseOptions(model_asset_path=p('seg.tflite')), output_confidence_masks=True))
    logo = cv2.imread(p('fr/010.png'))[:100, :270].max(2)
    mask = cv2.dilate((logo > 22).astype('uint8') * 255, np.ones((9, 9)))
    for i in range(k + 1, 301, n):
        im = cv2.imread(p(f'fr/{i:03d}.png'))
        im[:100, :270] = cv2.inpaint(im[:100, :270], mask, 5, cv2.INPAINT_TELEA)
        cv2.imwrite(p(f'clean/{i:03d}.png'), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, 4).copy()))
        m = cv2.resize(1 - r.confidence_masks[0].numpy_view().squeeze(), (W // 2, H // 2))
        m = np.clip((m - .35) / .4, 0, 1)
        cv2.imwrite(p(f'matte/{i:03d}.png'), (cv2.GaussianBlur(m, (0, 0), 1.5) * 255).astype('uint8'))
    seg.close()


# ---------- frame sources ----------
GX, GY = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4'))
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
_c = {}


def load(i):
    if i not in _c:
        for k in [k for k in _c if abs(k - i) > 3]:
            del _c[k]
        im = cv2.imread(p(f'clean/{i:03d}.png'))
        m = cv2.resize(cv2.imread(p(f'matte/{i:03d}.png'), 0), (W, H))
        _c[i] = im, m, cv2.cvtColor(cv2.resize(im, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
    return _c[i]


def source(ts):
    f = float(np.clip(ts * 30, 0, 298.99))
    i = int(f); u = f - i
    a, ma, ga = load(i + 1)
    if u < .04:
        return a.astype('f4') / 255, ma.astype('f4') / 255
    b, mb, gb = load(i + 2)
    fab, fba = (cv2.resize(DIS.calc(x, y, None), (W, H)) * 2 for x, y in ((ga, gb), (gb, ga)))
    wa = lambda im, fl, s: cv2.remap(im, GX - s * fl[..., 0], GY - s * fl[..., 1], cv2.INTER_LINEAR,
                                     borderMode=cv2.BORDER_REPLICATE).astype('f4') / 255
    return (wa(a, fab, u) * (1 - u) + wa(b, fba, 1 - u) * u,
            wa(ma, fab, u) * (1 - u) + wa(mb, fba, 1 - u) * u)


# ---------- fireworks + embers (deterministic in t, so chunks can render in parallel) ----------
GOLD, ORANGE, WHITE, ICE = (.35, .75, 1), (.12, .45, 1), (.85, .95, 1), (1, .75, .4)
SHELLS = [(8.06, 150, 250, ICE, 1.2), (8.56, 930, 330, ORANGE, 1.1), (9.06, 900, 170, ICE, 1.4),
          (9.56, 170, 400, ORANGE, 1.1), (10.06, 160, 180, GOLD, 1.4), (10.56, 920, 260, ICE, 1.2),
          (11.06, 540, 90, ICE, 1.9), (11.56, 110, 330, ORANGE, 1.4), (11.81, 970, 300, GOLD, 1.4),
          (12.06, 850, 130, ICE, 1.5), (12.56, 180, 160, GOLD, 1.5), (13.06, 540, 100, ICE, 2.1),
          (13.31, 90, 340, WHITE, 1.4), (13.56, 990, 280, ORANGE, 1.5)]


def fireworks(t):
    L = np.zeros((H // 2, W // 2, 3), 'f4')
    flash = np.zeros(3)
    for k, (t0, x, y, col, sz) in enumerate(SHELLS):
        a = t - t0
        if -.5 < a < 0:                                   # rising trail
            u = 1 + a / .5; q = lambda v: (int((x + 30 * (1 - v)) / 2), int((y + 560 * (1 - v) ** 1.6) / 2))
            cv2.line(L, q(max(0, u - .12)), q(u), tuple(.7 * c for c in GOLD), 2, cv2.LINE_AA)
        if not 0 <= a < 2:
            continue
        r = np.random.default_rng(k)
        n = int(120 * sz)
        z = r.uniform(-1, 1, n); th = r.uniform(0, 2 * np.pi, n)
        v = sz * 330 * r.uniform(.82, 1.05, n)
        vx, vy = v * np.sqrt(1 - z * z) * np.cos(th), v * z
        pos = lambda s: (x + vx * (1 - np.exp(-2.6 * s)) / 1.25, y + vy * (1 - np.exp(-2.6 * s)) / 1.25 + 70 * s * s)
        x1, y1 = pos(a); x0, y0 = pos(max(0, a - .1 - .12 * a))
        b = np.exp(-1.9 * a) * 1.7 * (r.uniform(.4, 1, n) if a < .5 else r.uniform(0, 1, n) ** (1 + a))
        if a > .5:
            b *= .55 + .45 * np.sin(t * 60 + np.arange(n) * 1.7)
        for j in range(n):
            c = tuple(float(b[j] * q) for q in col)
            cv2.line(L, (int(x0[j] / 2), int(y0[j] / 2)), (int(x1[j] / 2), int(y1[j] / 2)), c, 1 + (a < .35), cv2.LINE_AA)
        if a < .12:
            cv2.circle(L, (x // 2, y // 2), int(9 * sz), (1.2, 1.2, 1.2), -1, cv2.LINE_AA)
        flash += np.array(col) * sz * np.exp(-6 * a)
    if L.any():
        L = L + 1.3 * cv2.GaussianBlur(L, (0, 0), 5) + 1.6 * cv2.GaussianBlur(L, (0, 0), 22)
    return cv2.resize(L, (W, H)), flash


def embers(t):
    L = np.zeros((H // 4, W // 4, 3), 'f4')
    if t < BOOM + .1:
        return cv2.resize(L, (W, H))
    r = np.random.default_rng(99); n = 70
    x0, ph, sp, sz, y0 = r.uniform(-50, W + 50, n), r.uniform(0, 6, n), r.uniform(130, 420, n), r.uniform(.6, 2.6, n), r.uniform(0, H + 200, n)
    a = t - BOOM
    gain = min(1, a / .5)
    burst = 260 * (1 - np.exp(-3 * a))
    for j in range(n):
        y = (y0[j] - sp[j] * a - burst) % (H + 200) - 100
        x = x0[j] + 40 * np.sin(1.3 * a + ph[j]) + 25 * a * np.sin(ph[j])
        b = gain * (.45 + .4 * np.sin(9 * t + ph[j] * 5)) * (.9 if sz[j] < 1.7 else .4)
        cv2.circle(L, (int(x * 4), int(y * 4)), int(sz[j] * 16), (.1 * b, .45 * b, 1.0 * b), -1, cv2.LINE_AA, 4)
    L = cv2.GaussianBlur(L, (0, 0), .8) + .9 * cv2.GaussianBlur(L, (0, 0), 4)
    return cv2.resize(L, (W, H))


# ---------- titles ----------
TITLES = [(.06, 1.06, 'EVERY LESSON', 178), (1.06, 2.06, 'EVERY LOSS', 200), (2.06, 3.06, 'EVERY WIN', 215),
          (3.06, 4.45, 'LET IT BURN', 205), (8.06, 9.06, 'NEW YEAR', 225), (9.06, 10.06, 'NEW FIRE', 225),
          (10.06, 11.06, 'NEW ME', 250), (11.06, 14.1, 'THE JOURNEY\nCONTINUES', 170)]
MONTHS = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
_t = {}


def text_layer(s, size, cy):
    if (s, size) not in _t:
        im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(p('anton.ttf'), size)
        lines = s.split('\n'); lh = int(size * 1.12)
        for i, l in enumerate(lines):
            d.text((W / 2, cy + (i - (len(lines) - 1) / 2) * lh), l, 255, f, anchor='mm')
        a = np.asarray(im, 'f4') / 255
        g = np.clip((GY - (cy - size * .5 * len(lines))) / (size * len(lines)), 0, 1)[..., None]
        col = np.array([.80, .95, 1.], 'f4') * (1 - g) + np.array([.16, .60, 1.], 'f4') * g
        small = cv2.resize(a, (W // 4, H // 4))
        glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4) * .5 + cv2.GaussianBlur(small, (0, 0), 14) * .7, (W, H))
        dark = cv2.resize(cv2.GaussianBlur(cv2.dilate(small, np.ones((5, 5))), (0, 0), 5), (W, H))
        _t[(s, size)] = a, col, glow, dark
    return _t[(s, size)]


def titles(img, t, bgmask):
    for t0, t1, s, size in TITLES:
        if not t0 <= t < t1:
            continue
        a, col, glow, dark = text_layer(s, size, 330 if '\n' not in s else 345)
        e = t - t0
        sc = 1 + .35 * np.exp(-e * 16) + .03 * e
        op = min(1, .35 + e * 9) * min(1, max(0, (t1 - t) / .08))
        M = cv2.getRotationMatrix2D((W / 2, 335), 0, sc)
        a = cv2.warpAffine(a, M, (W, H)); glow = cv2.warpAffine(glow, M, (W, H)); dark = cv2.warpAffine(dark, M, (W, H))
        heat = 1 + 1.6 * float(np.exp(-e * 12))
        shade = (op * .82 * dark * bgmask)[..., None]
        img = img * (1 - shade) + (op * .28 * heat * glow * bgmask)[..., None] * np.array([.08, .4, 1], 'f4')
        al = (a * op * bgmask)[..., None]
        img = img * (1 - al) + col * min(heat, 1.5) * al
    if t < 4.45:                                          # 2026 year tracker
        k = int(np.clip((t - .06) / .25, 0, 11)); op = min(1, t * 6) * min(1, (4.45 - t) / .1)
        key = ('trk', k)
        if key not in _t:
            im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(p('anton.ttf'), 46)
            x0, w, gap = 190, 52, 7
            d.text((x0, 520), MONTHS[k], 255, f, anchor='ls')
            d.text((x0 + 12 * (w + gap) - gap, 520), '2026', 255, f, anchor='rs')
            for i in range(12):
                d.rounded_rectangle((x0 + i * (w + gap), 542, x0 + i * (w + gap) + w, 552), 5, 255 if i <= k else 60)
            _t[key] = np.asarray(im, 'f4') / 255
        al = (_t[key] * op * bgmask)[..., None]
        img = img * (1 - al) + np.array([.55, .85, 1], 'f4') * al
    return img


# ---------- composite ----------
VIG = 1 - .42 * np.clip(np.hypot((GX - W / 2) / W, (GY - H * .48) / H * 1.05) * 1.45 - .35, 0, 1)[..., None] ** 1.4
hit = lambda t, t0, d: float(np.exp(-(t - t0) * d)) if t >= t0 else 0.


def frame(t):
    # keep scalars as python floats: numpy scalars would promote every buffer to float64
    img, m = source(float(WARP(t)))
    sky = 1 - m
    img *= 1 + .16 * m[..., None]                         # lift him off the dark ground
    boom, mor = hit(t, BOOM, 3.2), hit(t, MORPH, 5)
    # clarity, then bloom
    img += .55 * (img - cv2.GaussianBlur(img, (0, 0), 1.6))
    lo = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    img += .16 * (img - cv2.resize(cv2.GaussianBlur(lo, (0, 0), 12), (W, H)))
    img = np.clip(img, 0, 1.2)
    hot = np.clip(lo - .62, 0, 1)
    bloom = cv2.GaussianBlur(hot, (0, 0), 5) * .22 + cv2.GaussianBlur(hot, (0, 0), 24) * .42
    streak = cv2.GaussianBlur(np.clip(lo - .85, 0, 1), (0, 0), sigmaX=70, sigmaY=1.2) * (.2 + 1.4 * boom + .9 * mor)
    img += cv2.resize(bloom * (1 + 1.2 * boom) + streak * np.array([.5, .75, 1], 'f4'), (W, H)) * (.45 + .55 * sky[..., None])
    # fireworks behind him, their light on the ground
    if t > 7.4:
        fw, fl = fireworks(t)
        img = img + fw * sky[..., None]
        img *= 1 + (.10 * np.clip((GY - 1150) / 500, 0, 1))[..., None] * fl.astype('f4')
    img = titles(img, t, sky)
    # shockwaves expanding from the numbers
    for t0, cx, amp in ((BOOM + .12, 540, 1.), (MORPH, 850, .7)):
        a = t - t0
        if 0 <= a < .6:
            R = 1900 * (1 - float(np.exp(-3 * a))); d = np.hypot(GX - cx, (GY - 860) * 1.15) - R
            k = np.exp(-(d / (45 + 90 * a)) ** 2) * amp * (1 - a / .6) * cv2.erode(sky, np.ones((25, 25)))
            ang = np.arctan2(GY - 860, GX - cx)
            img = cv2.remap(img, GX - 34 * k * np.cos(ang), GY - 34 * k * np.sin(ang), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            img += (.22 * k)[..., None] * np.array([.35, .65, 1], 'f4')
    img += embers(t)
    # camera: slow push, punch and shake on hits
    sh = 30 * boom + 14 * mor + 2.2 * (t > BOOM)
    dx, dy = sh * np.sin(t * 71) * .7, sh * np.sin(t * 57 + 1)
    beat = sum(hit(t, b, 9) for b in (8.06, 9.06, 10.06, 11.06, 12.06, 13.06) if t - b < 1)
    z = 1.012 + .035 * min(t / BOOM, 1) * (t < BOOM) + .10 * boom + .05 * mor + .012 * beat + .0015 * sh
    M = cv2.getRotationMatrix2D((540, 1250), .5 * boom * np.sin(t * 43), z); M[:, 2] += dx, dy
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ca = 9 * boom + 5 * mor
    if ca > .4:
        for c, s in ((0, -ca), (2, ca)):
            img[..., c] = cv2.warpAffine(img[..., c], np.float32([[1, 0, s], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    # grade: teal shadows, warm highlights, filmic shoulder, flash
    lum = np.clip(img.mean(2, keepdims=True), 0, 1)
    img = img + (1 - lum) ** 3 * lum * np.array([.10, .03, -.05], 'f4') + lum ** 2 * (1 - lum) * np.array([-.10, .0, .08], 'f4')
    img = np.clip(img * 1.10, 0, None)
    img = np.where(img > .75, .75 + .25 * np.tanh((img - .75) / .25), img) * VIG
    fl = .55 * hit(t, BOOM + .1, 11) + .22 * hit(t, MORPH, 12)
    img = img * (1 + 2.6 * fl) + fl * np.array([.10, .28, .50], 'f4')
    img *= min(1, t / .1 + .3) * min(1, (DUR - t) / .3 + .05)
    g = np.random.default_rng(int(t * 1000)).normal(0, .009, (H // 2, W // 2)).astype('f4')
    img += cv2.resize(g, (W, H))[..., None]
    return (np.clip(img, 0, 1) * 255 + .5).astype('uint8')


def chunk(k, n):
    N = int(DUR * FPS); a, b = N * k // n, N * (k + 1) // n
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'ffv1', '-threads', '1', '-pix_fmt', 'bgr0', p(f'c{k:02d}.mkv')], stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0


def audio():
    import scipy.io.wavfile as wf, scipy.signal as ss
    r, a = wf.read(p('a.wav')); a = a.astype('f8') / 32768
    N = int(DUR * r); xf = int(.03 * r)
    out = np.zeros((N, 2))
    # replay the first two bars, and beats 7-9 at the end, cut on the beat grid
    for s0, s1, o in ((0, 2.03, 0), (.03, 9.03, 2.03), (7.03, 10.0, 11.03)):
        x = a[int(s0 * r):int(s1 * r) + xf].copy()
        e = np.ones(len(x))
        if o: e[:xf] = np.linspace(0, 1, xf)
        e[-xf:] = np.linspace(1, 0, xf); i = int(o * r); x = (x * e[:, None])[:N - i]
        out[i:i + len(x)] += x
    out *= .72
    rng = np.random.default_rng(5)
    def add(t0, sig, g, pan=0.):
        i = int(t0 * r); sig = sig[:N - i]
        out[i:i + len(sig)] += g * sig[:, None] * [min(1, 1 - pan), min(1, 1 + pan)]
    tt = lambda d: np.arange(int(d * r)) / r
    bp = lambda x, lo, hi: ss.sosfilt(ss.butter(2, (lo, hi), 'bp', fs=r, output='sos'), x)
    noise = lambda d: rng.normal(0, 1, int(d * r))
    def sub(d, f0, f1):
        t = tt(d); return np.sin(2 * np.pi * (f1 * t + (f0 - f1) * (1 - np.exp(-9 * t)) / 9)) * np.exp(-3.2 * t / d)
    for k in range(12):                                   # month ticks
        t = tt(.05); add(.06 + .25 * k, np.sin(2 * np.pi * (1500 + 60 * k) * t) * np.exp(-90 * t), .10)
    for b in (.06, 1.06, 2.06, 3.06):
        add(b, sub(.5, 110, 48), .38)
    t = tt(1.44); add(3.06, bp(noise(1.44), 500, 7000) * (t / 1.44) ** 3, .22)      # riser into the boom
    add(BOOM, sub(1.8, 120, 32), .6); add(BOOM, bp(noise(1.2), 60, 900) * np.exp(-4 * tt(1.2)), .5)
    add(MORPH - .35, bp(noise(.4), 400, 5000) * (tt(.4) / .4) ** 2, .16); add(MORPH, sub(1.1, 130, 38), .5)
    for k, (t0, x, *_, sz) in enumerate(SHELLS):          # firework pops + crackle
        pan = (x - 540) / 900
        add(t0, bp(noise(.5), 90, 1400) * np.exp(-11 * tt(.5)), .30 * sz, pan)
        c = noise(1.0) * (rng.random(r) < .003) * np.exp(-3 * tt(1.0))
        add(t0 + .3, bp(np.convolve(c, np.exp(-np.arange(200) / 40.), 'same'), 2500, 9000), .22, pan)
    out[-int(.4 * r):] *= np.linspace(1, 0, int(.4 * r))[:, None]
    wf.write(p('mix.wav'), r, (np.tanh(out * .9) * .97 * 32767).astype('i2'))


def pool(fn, n=os.cpu_count()):
    ps = [subprocess.Popen([sys.executable, __file__, WD, '_' + fn, str(k), str(n)], stderr=subprocess.PIPE) for k in range(n)]
    for q in ps:
        e = q.communicate()[1]
        if q.returncode: sys.exit(e.decode()[-2000:])


cmd = sys.argv[2]
if cmd == 'prep':
    os.makedirs(p('clean'), exist_ok=True); os.makedirs(p('matte'), exist_ok=True); pool('prep')
elif cmd == '_prep': prep(*map(int, sys.argv[3:5]))
elif cmd == '_chunk': chunk(*map(int, sys.argv[3:5]))
elif cmd == 'render': pool('chunk')
elif cmd == 'audio': audio()
elif cmd == 'preview':
    for s in sys.argv[3:]: cv2.imwrite(p(f'pv_{float(s):05.2f}.png'), frame(float(s)))
elif cmd == 'mux':
    n = os.cpu_count()
    open(p('l.txt'), 'w').writelines(f"file 'c{k:02d}.mkv'\n" for k in range(n))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', p('l.txt'), '-i', p('mix.wav'),
                    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17',
                    '-maxrate', '24M', '-bufsize', '48M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-af', 'loudnorm=I=-13:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR),
                    '-movflags', '+faststart', p('2026_to_2027.mp4')], check=True)
