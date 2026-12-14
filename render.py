#!/usr/bin/env python3
"""Render a vertical (1080x1920) TikTok recap video of a 2026 Google Timeline export.

Usage: python3 render.py Timeline.json ne_50m_countries.shp ne_10m_land.shp out.mp4
"""
import json, math, os, subprocess, sys
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
import shapefile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe

TIMELINE, SHP50, SHP10, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
ASPECT = W / H
BG = "#060a18"
LAND = "#131c38"
EDGE = "#26365f"
ACC = "#ffb347"      # warm accent
CYAN = "#3ef0ff"
PINK = "#ff4f9a"

for f in ["Inter-Bold.otf", "Inter-ExtraBold.otf", "Inter-SemiBold.otf", "Inter-Medium.otf", "InterDisplay-Bold.otf"]:
    p = "/usr/share/fonts/opentype/inter/" + f
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Inter"


# ---------------------------------------------------------------- projection
def merc(lon, lat):
    lat = np.clip(lat, -85, 85)
    return np.asarray(lon, float), np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def D(s):  # local date string -> epoch (MYT)
    return datetime.fromisoformat(s + "+08:00").timestamp()


def geo(s):
    a, b = s[4:].split(",")
    return float(b), float(a)  # lon, lat


def hav(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl, dp = math.radians(lon2 - lon1), p2 - p1
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


# ---------------------------------------------------------------- data
raw = json.load(open(TIMELINE))
Y0, Y1 = D("2026-01-01T00:00:00"), D("2027-01-01T00:00:00")
pts, visits, acts = [], [], []
for e in raw:
    t0 = ts(e["startTime"])
    if not (Y0 <= t0 < Y1):
        continue
    if "timelinePath" in e:
        for p in e["timelinePath"]:
            lon, lat = geo(p["point"])
            pts.append((t0 + 60 * float(p.get("durationMinutesOffsetFromStartTime", 0)), lon, lat))
    elif "activity" in e:
        a = e["activity"]
        t1 = ts(e["endTime"])
        if "start" in a:
            pts.append((t0, *geo(a["start"])))
        if "end" in a:
            pts.append((t1, *geo(a["end"])))
        acts.append((t1, float(a.get("distanceMeters", 0)) / 1000, a.get("topCandidate", {}).get("type", "")))
    elif "visit" in e:
        lon, lat = geo(e["visit"]["topCandidate"]["placeLocation"])
        visits.append((t0, lon, lat))
        pts.append((t0, lon, lat))
        pts.append((ts(e["endTime"]), lon, lat))

pts.sort()


def despike(pts):
    """Drop GPS glitches: a point far from both neighbours while the neighbours are close together."""
    changed = True
    while changed:
        changed, out = False, [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[i], pts[i + 1]
            if hav(a[1], a[2], b[1], b[2]) > 150 and hav(b[1], b[2], c[1], c[2]) > 150 and hav(a[1], a[2], c[1], c[2]) < 50:
                changed = True
                continue
            out.append(b)
        out.append(pts[-1])
        pts = out
    return pts


pts = despike(pts)
P = np.array(pts)
PT = P[:, 0]
PX, PY = merc(P[:, 1], P[:, 2])

# split into ground track (with NaN breaks) and flight arcs (long jumps)
GX, GY, GT = [PX[0]], [PY[0]], [PT[0]]
arcs = []
for i in range(1, len(P)):
    d = hav(P[i - 1, 1], P[i - 1, 2], P[i, 1], P[i, 2])
    if d > 250:
        arcs.append(dict(t0=PT[i - 1], t1=PT[i], x0=PX[i - 1], y0=PY[i - 1], x1=PX[i], y1=PY[i], km=d))
        GX.append(np.nan); GY.append(np.nan); GT.append(PT[i])
    elif d > 40:  # data gap: don't draw a straight line across it
        GX.append(np.nan); GY.append(np.nan); GT.append(PT[i])
    GX.append(PX[i]); GY.append(PY[i]); GT.append(PT[i])
GX, GY, GT = np.array(GX), np.array(GY), np.array(GT)
# a flight needs >= 1 h; if the export logged the jump at the same instant, give it a duration
for a in arcs:
    if a["t1"] - a["t0"] < 3600:
        a["t1"] = a["t0"] + 3600
    if a["t1"] - a["t0"] > 12 * 3600:  # export gap after departure
        a["t1"] = a["t0"] + 2 * 3600
    dx, dy = a["x1"] - a["x0"], a["y1"] - a["y0"]
    L = math.hypot(dx, dy)
    bend = 0.22 * L
    a["cx"] = (a["x0"] + a["x1"]) / 2 - dy / L * bend
    a["cy"] = (a["y0"] + a["y1"]) / 2 + dx / L * bend
    s = np.linspace(0, 1, 120)
    a["bx"] = (1 - s) ** 2 * a["x0"] + 2 * (1 - s) * s * a["cx"] + s ** 2 * a["x1"]
    a["by"] = (1 - s) ** 2 * a["y0"] + 2 * (1 - s) * s * a["cy"] + s ** 2 * a["y1"]

VT = np.array([v[0] for v in visits])
VX, VY = merc(np.array([v[1] for v in visits]), np.array([v[2] for v in visits]))
acts.sort()
AT = np.array([a[0] for a in acts])
AK = np.cumsum([a[1] for a in acts])
TOTAL_KM = AK[-1]
FLY_KM = sum(a[1] for a in acts if a[2] == "flying")
N_PLACES = len({e["visit"]["topCandidate"].get("placeID") for e in raw
                if "visit" in e and Y0 <= ts(e["startTime"]) < Y1})
MONTH_KM = np.zeros(12)
for t, km, _ in acts:
    MONTH_KM[datetime.utcfromtimestamp(t + 8 * 3600).month - 1] += km
print(f"pts={len(P)} arcs={len(arcs)} total={TOTAL_KM:.0f}km fly={FLY_KM:.0f}km places={N_PLACES}", flush=True)
for a in arcs:
    f = lambda t: datetime.utcfromtimestamp(t + 8 * 3600).strftime("%d %b %H:%M")
    print("  arc", f(a["t0"]), "->", f(a["t1"]), f"{a['km']:.0f} km", f"({a['x0']:.2f},{a['y0']:.2f})->({a['x1']:.2f},{a['y1']:.2f})")


# ---------------------------------------------------------------- basemap
def load_polys(path, bbox=None):
    polys = []
    for shp in shapefile.Reader(path).iterShapes():
        if bbox:
            b = shp.bbox
            if b[2] < bbox[0] or b[0] > bbox[2] or b[3] < bbox[1] or b[1] > bbox[3]:
                continue
        parts = list(shp.parts) + [len(shp.points)]
        for i in range(len(parts) - 1):
            pp = np.array(shp.points[parts[i]:parts[i + 1]])
            if len(pp) < 3:
                continue
            x, y = merc(pp[:, 0], pp[:, 1])
            polys.append(np.column_stack([x, y]))
    return polys


WORLD = load_polys(SHP50)
DETAIL = load_polys(SHP10, bbox=(95, -12, 125, 25))  # SE Asia at 10m for close-ups


# ---------------------------------------------------------------- timeline of the video
def cam(lon, lat, span_km):
    x, y = merc(lon, lat)
    # span_km = visible width; convert to mercator degrees at that latitude
    h = span_km / 111.32 / math.cos(math.radians(lat)) / ASPECT
    return (float(x), float(y), h)


C = dict(
    world=cam(60, 25, 16000), asia=cam(108, 6, 5200), my=cam(102.6, 4.4, 620),
    kt=cam(102.95, 5.25, 190), flores=cam(119.7, -8.6, 120), lbj_wide=cam(112, -3, 3600),
    toba=cam(98.75, 2.85, 230), sum_wide=cam(100.5, 3.5, 900), prd=cam(113.95, 22.4, 150),
    prd_wide=cam(108, 14, 3600), islands=cam(102.85, 5.45, 170), eu=cam(-1.5, 45, 3000),
    lon=cam(-0.17, 51.51, 45), spain=cam(-4.2, 38.8, 900), long=cam(55, 25, 13000),
)

# scenes: (start_s, end_s, name)
SCENES = []


def scene(name, dur, cams, reveals, label=None, title=None, sub=None):
    t0 = SCENES[-1]["t1"] if SCENES else 0.0
    SCENES.append(dict(name=name, t0=t0, t1=t0 + dur, cams=cams, reveals=reveals,
                       label=label, title=title, sub=sub))


#        name      dur  camera keyframes (rel time, cam)        reveal keyframes (rel time, data date)
scene("intro", 3.2, [(0, C["world"]), (3.2, C["asia"])], [(0, "2026-01-01T00:00:00")])
scene("home", 5.0, [(0, C["asia"]), (1.4, C["my"]), (5, C["kt"])],
      [(0.3, "2026-01-01T00:00:00"), (4.6, "2026-04-15T12:00:00")],
      "JANUARY - APRIL", "Home base:\nKuala Terengganu", "Home, work & road trips\naround the Peninsula")
scene("komodo", 6.5, [(0, C["kt"]), (0.7, C["my"]), (2.0, C["lbj_wide"]), (3.2, C["flores"]), (5.6, C["flores"]), (6.5, C["lbj_wide"])],
      [(0, "2026-04-15T12:00:00"), (0.5, "2026-04-16T11:00:00"), (2.7, "2026-04-16T16:45:00"), (5.4, "2026-04-19T07:55:00"), (6.5, "2026-04-20T03:00:00")],
      "APRIL", "Labuan Bajo\n& Komodo Island", "Island hopping in\nEast Nusa Tenggara, Indonesia")
scene("toba", 6.0, [(0, C["lbj_wide"]), (1.2, C["sum_wide"]), (2.4, C["toba"]), (5.2, C["toba"]), (6.0, C["sum_wide"])],
      [(0, "2026-04-20T03:00:00"), (0.5, "2026-05-28T14:30:00"), (1.7, "2026-05-28T15:45:00"), (5.2, "2026-06-01T17:40:00"), (6.0, "2026-06-01T19:00:00")],
      "MAY", "Medan &\nLake Toba", "Samosir, Tongging & Berastagi\nNorth Sumatra, Indonesia")
scene("islands", 4.6, [(0, C["sum_wide"]), (1.0, C["my"]), (2.0, C["islands"]), (4.6, C["islands"])],
      [(0, "2026-06-01T19:00:00"), (1.6, "2026-06-15T12:00:00"), (4.2, "2026-06-28T00:00:00")],
      "JUNE", "Kapas Island", "Terengganu's blue waters")
scene("prd", 6.0, [(0, C["islands"]), (0.8, C["my"]), (2.0, C["prd_wide"]), (3.1, C["prd"]), (5.4, C["prd"]), (6.0, C["prd_wide"])],
      [(0, "2026-06-28T00:00:00"), (0.5, "2026-06-29T14:15:00"), (2.7, "2026-06-29T18:25:00"), (5.4, "2026-07-03T15:35:00"), (6.0, "2026-07-03T19:40:00")],
      "JUNE - JULY", "Shenzhen,\nHong Kong & Macau", "3 cities, 3 territories\nin 5 days")
scene("kenyir", 4.8, [(0, C["prd_wide"]), (1.2, C["my"]), (2.2, C["islands"]), (4.8, cam(102.75, 5.4, 260))],
      [(0, "2026-07-03T19:40:00"), (1.6, "2026-07-29T00:00:00"), (4.6, "2026-11-11T00:00:00")],
      "JULY - OCTOBER", "Lake Kenyir\n& Perhentian", "Lakes, jungle &\nEast Coast islands")
scene("europe", 9.0, [(0, cam(102.75, 5.4, 260)), (0.8, C["my"]), (2.4, C["long"]), (3.2, C["long"]), (3.9, C["lon"]), (4.9, C["lon"]), (5.5, C["eu"]), (6.1, C["spain"]), (7.8, C["spain"]), (9.0, C["long"])],
      [(0, "2026-11-11T00:00:00"), (0.6, "2026-11-12T09:00:00"), (3.2, "2026-11-13T02:40:00"), (4.9, "2026-11-15T16:30:00"), (5.9, "2026-11-15T19:20:00"), (7.8, "2026-11-22T15:50:00"), (9.0, "2026-11-23T09:00:00")],
      "NOVEMBER", "London,\nGranada & Madrid", "Abu Dhabi - England - Spain\n5,500+ km in one flight")
scene("stats", 7.0, [(0, C["long"]), (7, cam(80, 15, 11500))],
      [(0, "2026-11-24T00:00:00"), (7, "2026-12-31T23:59:00")])
scene("outro", 4.4, [(0, cam(80, 15, 11500)), (4.4, cam(80, 15, 11000))],
      [(0, "2026-12-31T23:59:00")])
LABELS = {
    "home": [(103.14, 5.33, "Kuala Terengganu"), (101.69, 3.14, "Kuala Lumpur"), (103.33, 3.81, "Kuantan")],
    "komodo": [(119.88, -8.50, "Labuan Bajo"), (119.45, -8.56, "Komodo Island"), (119.60, -8.68, "Padar Island"), (115.17, -8.70, "Bali")],
    "toba": [(98.67, 3.59, "Medan"), (98.97, 2.45, "Lake Toba"), (98.51, 3.19, "Berastagi"), (98.72, 2.65, "Samosir")],
    "islands": [(103.26, 5.22, "Kapas Island"), (103.14, 5.33, "Kuala Terengganu"), (103.20, 5.08, "Marang")],
    "prd": [(114.06, 22.54, "Shenzhen"), (114.17, 22.28, "Hong Kong"), (113.54, 22.19, "Macau")],
    "kenyir": [(102.75, 5.02, "Lake Kenyir"), (102.74, 5.91, "Perhentian Islands"), (103.14, 5.33, "Kuala Terengganu")],
    "europe": [(-0.13, 51.51, "London"), (54.37, 24.45, "Abu Dhabi"), (-3.60, 37.18, "Granada"), (-4.42, 36.72, "Malaga"), (-3.70, 40.42, "Madrid"), (101.69, 3.14, "Kuala Lumpur")],
}
for _k, _v in LABELS.items():
    LABELS[_k] = [(*map(float, merc(lo, la)), n) for lo, la, n in _v]

TOTAL = SCENES[-1]["t1"]
NFRAMES = int(round(TOTAL * FPS))

for s in SCENES:
    s["reveals"] = [(t, D(d)) for t, d in s["reveals"]]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def interp_cam(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta))
            # zoom in log space so wide<->close transitions feel even
            h = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, h)
    return keys[-1][1]


def interp_rev(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta)
            u = 0.5 - 0.5 * math.cos(math.pi * u)
            return a + (b - a) * u
    return keys[-1][1]


def fade(t, t0, t1, fin=0.35, fout=0.35):
    if t < t0 or t > t1:
        return 0.0
    return min(1.0, (t - t0) / fin, (t1 - t) / fout)


def cur_scene(t):
    for s in SCENES:
        if t < s["t1"]:
            return s
    return SCENES[-1]


# ---------------------------------------------------------------- drawing
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def fmt_int(n):
    return f"{int(round(n)):,}"


def ftext(*a, **k):
    k.setdefault("zorder", 10)
    return FIG.text(*a, **k)


def fbox(r):
    r.set_zorder(max(r.get_zorder(), 9))
    return FIG.add_artist(r)


def make_fig():
    global FIG
    fig = FIG = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(BG)
    ax.axis("off")
    ax.add_collection(PolyCollection(WORLD, facecolor=LAND, edgecolor=EDGE, linewidth=0.7, zorder=1))
    ax.add_collection(PolyCollection(DETAIL, facecolor=LAND, edgecolor="#2f4373", linewidth=0.8, zorder=1.1))
    ax.set_aspect("auto")
    # soft top/bottom gradient so captions stay readable over the map
    ov = fig.add_axes([0, 0, 1, 1], zorder=5)
    ov.axis("off")
    yy = np.linspace(0, 1, 400)[:, None]
    alpha = np.clip(np.maximum((yy - 0.62) / 0.22, (0.2 - yy) / 0.14), 0, 1) * 0.85
    rgb = np.array(matplotlib.colors.to_rgb(BG))
    img = np.dstack([np.broadcast_to(rgb[i], (400, 1)) for i in range(3)] + [alpha])
    ov.imshow(img, extent=(0, 1, 0, 1), origin="lower", aspect="auto")
    ov.set_xlim(0, 1); ov.set_ylim(0, 1)
    return fig, ax


def draw_frame(fig, ax, fi):
    t = fi / FPS
    s = cur_scene(t)
    lt = t - s["t0"]
    cx, cy, h = interp_cam(s["cams"], lt)
    w = h * ASPECT
    ax.set_xlim(cx - w / 2, cx + w / 2)
    ax.set_ylim(cy - h / 2, cy + h / 2)
    rev = interp_rev(s["reveals"], lt)
    dyn = []

    # visited places
    k = np.searchsorted(VT, rev, side="right")
    if k:
        dyn.append(ax.scatter(VX[:k], VY[:k], s=16, color=ACC, alpha=0.10, linewidths=0, zorder=2))
        dyn.append(ax.scatter(VX[:k], VY[:k], s=2.5, color="#ffe2b0", alpha=0.55, linewidths=0, zorder=2.1))

    # ground track: all history dim, recent part bright
    k = np.searchsorted(GT, rev, side="right")
    if k > 1:
        x, y = GX[:k], GY[:k]
        for lw, al in [(9, 0.06), (4.5, 0.16), (1.6, 0.9)]:
            dyn += ax.plot(x, y, color=CYAN, lw=lw, alpha=al, solid_capstyle="round", zorder=3)
        recent = GT[:k] > rev - 3 * 86400
        if recent.any():
            rx, ry = np.where(recent, x, np.nan), np.where(recent, y, np.nan)
            dyn += ax.plot(rx, ry, color="white", lw=2.2, alpha=0.9, solid_capstyle="round", zorder=3.5)

    # flights
    head = None
    for a in arcs:
        if rev <= a["t0"]:
            continue
        u = min(1.0, (rev - a["t0"]) / (a["t1"] - a["t0"]))
        n = max(2, int(u * len(a["bx"])))
        bx, by = a["bx"][:n], a["by"][:n]
        for lw, al in [(10, 0.07), (5, 0.18), (2, 0.95)]:
            dyn += ax.plot(bx, by, color=PINK, lw=lw, alpha=al, solid_capstyle="round", zorder=4)
        if u < 1:
            head = (bx[-1], by[-1], True)
    if head is None and k:
        j = k - 1
        while j > 0 and np.isnan(GX[j]):
            j -= 1
        head = (GX[j], GY[j], False)
    if head and s["name"] not in ("stats", "outro"):
        col = PINK if head[2] else "white"
        pulse = 1 + 0.35 * math.sin(t * 7)
        dyn.append(ax.scatter([head[0]], [head[1]], s=900 * pulse, color=col, alpha=0.12, linewidths=0, zorder=6))
        dyn.append(ax.scatter([head[0]], [head[1]], s=260, color=col, alpha=0.3, linewidths=0, zorder=6))
        dyn.append(ax.scatter([head[0]], [head[1]], s=70, color="white", edgecolors=col, linewidths=2.5, zorder=6.1))
        if head[2]:
            dyn.append(ftext(0.5, 0.36, "✈  FLYING", ha="center", fontsize=30, family="DejaVu Sans", color=PINK, weight="bold",
                                alpha=0.9 * fade(lt, 0, s["t1"] - s["t0"], 0.2, 0.2)))

    # place labels for this chapter
    dur = s["t1"] - s["t0"]
    la = fade(lt, 0.8, dur, 0.5, 0.4)
    if la > 0:
        shown = []
        for lx, ly, name in LABELS.get(s["name"], []):
            # skip labels that would collide with one already placed at this zoom
            if any(abs(lx - px) < w * 0.25 and abs(ly - py) < h * 0.03 for px, py in shown):
                continue
            if cx - w * 0.42 < lx < cx + w * 0.42 and cy - h * 0.40 < ly < cy + h * 0.22:
                shown.append((lx, ly))
                dyn.append(ax.scatter([lx], [ly], s=30, color=ACC, edgecolors="white", linewidths=1, alpha=la, zorder=7))
                dyn.append(ax.annotate(name, (lx, ly), xytext=(10, 8), textcoords="offset points", fontsize=21,
                                       weight="bold", color="white", alpha=la, zorder=7,
                                       path_effects=[pe.withStroke(linewidth=4, foreground=BG)]))

    # vignette bars for text legibility

    dur = s["t1"] - s["t0"]
    if s["name"] == "intro":
        a = fade(lt, 0, dur + 1, 0.6, 0.6) if lt < dur - 0.5 else max(0, (dur - lt) / 0.5)
        dyn.append(ftext(0.5, 0.60, "2026", ha="center", va="center", fontsize=210, weight="heavy", color=ACC, alpha=a))
        dyn.append(ftext(0.5, 0.505, "MY JOURNEY", ha="center", va="center", fontsize=64, weight="bold", color="white", alpha=a))
        dyn.append(ftext(0.5, 0.455, "one year, one map", ha="center", va="center", fontsize=30, color="#9fb2e0", alpha=a))
    elif s["title"]:
        a = fade(lt, 0.15, dur, 0.4, 0.35)
        dy = 0.012 * (1 - ease(lt / 0.5))
        dyn.append(ftext(0.07, 0.915 - dy, s["label"], fontsize=30, weight="bold", color=ACC, alpha=a))
        dyn.append(ftext(0.07, 0.895 - dy, s["title"], fontsize=60, weight="heavy", color="white", va="top", alpha=a, linespacing=1.05))
        dyn.append(ftext(0.07, 0.765 - dy, s["sub"], fontsize=28, color="#b9c6ea", va="top", alpha=a, linespacing=1.25))

    if s["name"] not in ("intro", "stats", "outro"):
        dt = datetime.utcfromtimestamp(rev + 8 * 3600)
        km = AK[np.searchsorted(AT, rev, side="right") - 1] if rev >= AT[0] else 0
        dyn.append(ftext(0.07, 0.085, f"{dt.day:02d} {MONTHS[dt.month - 1]} {dt.year}", fontsize=34, weight="bold", color="white"))
        dyn.append(ftext(0.07, 0.055, "date", fontsize=20, color="#7f8fbf"))
        dyn.append(ftext(0.93, 0.085, f"{fmt_int(km)} km", ha="right", fontsize=34, weight="bold", color=CYAN))
        dyn.append(ftext(0.93, 0.055, "total distance travelled", ha="right", fontsize=20, color="#7f8fbf"))
        # progress bar of the year
        prog = (rev - Y0) / (Y1 - Y0)
        dyn.append(fbox(Rectangle((0.07, 0.035), 0.86, 0.004, transform=fig.transFigure, color="#24305a", zorder=9)))
        dyn.append(fbox(Rectangle((0.07, 0.035), 0.86 * prog, 0.004, transform=fig.transFigure, color=ACC, zorder=9.1)))

    if s["name"] == "stats":
        a = fade(lt, 0, dur + 5, 0.5)
        dyn.append(fbox(Rectangle((0, 0), 1, 1, transform=fig.transFigure, color=BG, alpha=0.72 * a, zorder=8.5)))
        dyn.append(ftext(0.5, 0.905, "2026 RECAP", ha="center", fontsize=44, weight="heavy", color=ACC, alpha=a))
        items = [
            (TOTAL_KM, "km travelled", f"= {TOTAL_KM / 40075:.1f}x around the Earth", CYAN),
            (FLY_KM, "km in the air", f"{len(arcs)} flights", PINK),
            (N_PLACES, "places visited", "", ACC),
            (8, "countries & territories", "MY  ID  CN  HK  MO  AE  GB  ES", "white"),
        ]
        for i, (val, lab, sub, col) in enumerate(items):
            st = 0.3 + 0.55 * i
            u = ease((lt - st) / 1.2)
            ai = min(1, max(0, (lt - st) / 0.3)) * a
            yy = 0.80 - i * 0.135
            dyn.append(ftext(0.07, yy, fmt_int(val * u), fontsize=78, weight="heavy", color=col, alpha=ai))
            dyn.append(ftext(0.07, yy - 0.03, lab, fontsize=30, weight="bold", color="white", alpha=ai))
            if sub and i == 3:  # country codes go on their own line under the label
                dyn.append(ftext(0.07, yy - 0.058, sub, fontsize=22, color="#9fb2e0", alpha=ai))
            elif sub:
                dyn.append(ftext(0.93, yy - 0.03, sub, ha="right", fontsize=22, color="#9fb2e0", alpha=ai))
        # monthly bars
        bt = 2.8
        ab = min(1, max(0, (lt - bt) / 0.4)) * a
        if ab > 0:
            dyn.append(ftext(0.07, 0.235, "Distance per month", fontsize=26, weight="bold", color="white", alpha=ab))
            mx = MONTH_KM.max()
            for m in range(12):
                g = ease((lt - bt - 0.08 * m) / 0.8)
                bh = 0.14 * MONTH_KM[m] / mx * g
                x0 = 0.07 + m * (0.86 / 12)
                col = PINK if MONTH_KM[m] == mx else CYAN
                dyn.append(fbox(Rectangle((x0 + 0.006, 0.06), 0.86 / 12 - 0.012, max(bh, 0.002),
                                                    transform=fig.transFigure, color=col, alpha=0.9 * ab, zorder=9)))
                dyn.append(ftext(x0 + 0.86 / 24, 0.04, MONTHS[m][:3], ha="center", fontsize=15, color="#9fb2e0", alpha=ab, zorder=9))
            m = int(MONTH_KM.argmax())
            dyn.append(ftext(0.07 + (m + 0.5) * 0.86 / 12, 0.06 + 0.14 * ease((lt - bt - 0.08 * m) / 0.8) + 0.008,
                                f"{fmt_int(MONTH_KM[m])} km", ha="right", fontsize=18, weight="bold", color=PINK, alpha=ab, zorder=9))

    if s["name"] == "outro":
        a = fade(lt, 0, dur + 5, 0.6)
        dyn.append(ftext(0.5, 0.86, "Thank you, 2026", ha="center", fontsize=58, weight="heavy", color="white", alpha=a))
        dyn.append(ftext(0.5, 0.825, f"{fmt_int(TOTAL_KM)} km  ·  8 countries  ·  {fmt_int(N_PLACES)} places",
                            ha="center", fontsize=28, color="#b9c6ea", alpha=a))
        a2 = min(1, max(0, (lt - 1.2) / 0.6))
        dyn.append(ftext(0.5, 0.13, "Next stop: 2027", ha="center", fontsize=52, weight="heavy", color=ACC, alpha=a2))
        dyn.append(ftext(0.5, 0.095, "Where to next year?", ha="center", fontsize=28, color="white", alpha=a2))
        # fade to black at the very end
        fo = max(0, (lt - (dur - 0.7)) / 0.7)
        if fo > 0:
            dyn.append(fbox(Rectangle((0, 0), 1, 1, transform=fig.transFigure, color="black", alpha=fo, zorder=20)))

    # quick flash/whoosh between chapters
    if s["name"] != "intro" and lt < 0.12:
        dyn.append(fbox(Rectangle((0, 0), 1, 1, transform=fig.transFigure, color="white", alpha=0.18 * (1 - lt / 0.12), zorder=19)))
    return dyn


def render_chunk(args):
    idx, f0, f1, path = args
    fig, ax = make_fig()
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        dyn = draw_frame(fig, ax, fi)
        fig.canvas.draw()
        proc.stdin.write(bytes(fig.canvas.buffer_rgba()))
        for d in dyn:
            d.remove()
    proc.stdin.close()
    proc.wait()
    plt.close(fig)
    return path


if __name__ == "__main__":
    work = os.path.splitext(OUT)[0] + "_parts"
    os.makedirs(work, exist_ok=True)
    only = os.environ.get("ONLY_FRAME")
    if only:  # preview a single frame as PNG
        fig, ax = make_fig()
        for f in only.split(","):
            draw_frame(fig, ax, int(f))
            fig.savefig(f"{work}/frame_{int(f):04d}.png", facecolor=BG)
            plt.close(fig)
            fig, ax = make_fig()
        sys.exit(0)
    n = int(os.environ.get("JOBS", os.cpu_count() or 2))
    step = math.ceil(NFRAMES / (n * 2))
    chunks = [(i, f, min(f + step, NFRAMES), f"{work}/part{i:03d}.mp4") for i, f in enumerate(range(0, NFRAMES, step))]
    print(f"{NFRAMES} frames, {TOTAL:.1f}s, {len(chunks)} chunks", flush=True)
    with Pool(n) as pool:
        for p in pool.imap_unordered(render_chunk, chunks):
            print("done", p, flush=True)
    with open(f"{work}/list.txt", "w") as fh:
        for c in chunks:
            fh.write(f"file '{os.path.abspath(c[3])}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt",
                    "-c", "copy", f"{work}/video.mp4"], check=True)
    print("video ok", flush=True)
