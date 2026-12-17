#!/usr/bin/env python3
"""Clean the background-removed cutout (story_cut.webm -> story_cut_clean.webm).
Keeps only the speaking teacher: removes the colleague/presenter at the sides, background pieces that the
segmenter attached to her head (white car roof, red tail-light), isolated specks, and the light edge halo.
Usage: python3 tools/clean_cut.py"""
import subprocess, numpy as np
from scipy import ndimage as ndi

W, H = 720, 1280
SRC, DST = "assets/media/story_cut.webm", "assets/media/story_cut_clean.webm"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "16", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
                        "-auto-alt-ref", "0", "-metadata:s:v:0", "alpha_mode=1", DST], stdin=subprocess.PIPE)
xs = np.arange(W)[None, :]; n = 0; prev_cx = 0.47 * W
while True:
    buf = dec.stdout.read(W * H * 4)
    if len(buf) < W * H * 4: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 4).copy()
    rgb = f[..., :3].astype(np.float32); a = f[..., 3].astype(np.float32) / 255
    m = a > 0.5
    # 1) keep a window around the speaker (tracks her centre from the previous frame)
    m &= (xs > prev_cx - 0.105 * W) & (xs < prev_cx + 0.2 * W)  # colleague stands on her left
    # 2) background colours glued to her head: only in the top part of her silhouette
    rows = np.where(m.any(1))[0]
    if len(rows):
        top = rows[0]; hgt = rows[-1] - top
        band = np.zeros((H, 1), bool); band[top: top + int(0.2 * hgt)] = True
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / (mx + 1)
        red = (r > 120) & (r - g > 55) & (r - b > 40) & (sat > 0.45)          # tail-light / banner red
        white = (mx > 205) & (sat < 0.12)                                     # car roof / wall
        silver = (mx > 172) & (sat < 0.085)                                   # silver car roof right above the head
        band2 = np.zeros((H, 1), bool); band2[top: top + int(0.09 * hgt)] = True
        m &= ~((red | white) & band) & ~(silver & band2)
    # 3) keep the speaker's connected body only
    m = ndi.binary_opening(m, iterations=2)
    lab, k = ndi.label(m)
    if k:
        sizes = ndi.sum(m, lab, range(1, k + 1)); big = sizes.max()
        keep = np.isin(lab, 1 + np.where(sizes >= 0.04 * big)[0])
        # of the big pieces keep the one nearest the previous centre plus pieces touching it after a small dilation (hands/mic)
        main = lab == (1 + int(np.argmax(sizes)))
        near = ndi.binary_dilation(main, iterations=14)
        m = main | (keep & ndi.binary_propagation(near & keep, mask=keep))
        cols = np.where(main.any(0))[0]; prev_cx = float(np.median(np.where(main[: int(H * 0.75)])[1])) if len(cols) else prev_cx  # body centre, not arms
    # 3b) narrow protrusions glued to the top of the head (dark car spoiler): open with a disk in the head band only
    rows = np.where(m.any(1))[0]
    if len(rows):
        top = rows[0]; hb = top + int(0.13 * (rows[-1] - top))
        yy, xx = np.mgrid[-12:13, -12:13]; disk = (xx ** 2 + yy ** 2) <= 144
        sub = m[max(0, top - 15): hb + 15]
        op = ndi.binary_opening(sub, structure=disk)
        m[top: hb] = op[top - max(0, top - 15): top - max(0, top - 15) + (hb - top)]
        lab, k = ndi.label(m)
        if k > 1:
            sizes = ndi.sum(m, lab, range(1, k + 1)); m = lab == (1 + int(np.argmax(sizes))) | (np.isin(lab, 1 + np.where(sizes > 1500)[0]))
    # 4) soft, slightly eroded edge (removes light halo)
    m = ndi.binary_erosion(m, iterations=1)
    alpha = np.minimum(a, ndi.gaussian_filter(m.astype(np.float32), 1.0))
    f[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", n)
