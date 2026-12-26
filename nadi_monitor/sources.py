"""Pengambilan data. Setiap sumber gagal secara berasingan dan melaporkan ralatnya."""
import csv
import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from .risk import MYT

DATA = Path(__file__).parent / "data"
JPS = "https://publicinfobanjir.water.gov.my"
DAERAH = ["besut", "setiu", "kuala nerus", "kuala terengganu", "hulu terengganu", "marang", "dungun", "kemaman"]
PPS_LAPUK = timedelta(hours=12)


def ambil(url):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (nadi-monitor)"})
    with urllib.request.urlopen(r, timeout=30) as f:
        return f.read().decode("utf-8", "replace")


def nombor(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def urai_jps(jadual, peta):
    koord = {x["a"]: (nombor(x["c"]), nombor(x["d"])) for x in peta}
    keluar = []
    for baris in re.findall(r"<tr\s+class='item'>(.*?)</tr>", jadual, re.S):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
             for x in re.findall(r"<td[^>]*>(.*?)</td>", baris, re.S)]
        if len(c) < 12:
            continue
        try:
            masa = datetime.strptime(c[6], "%d/%m/%Y %H:%M").replace(tzinfo=MYT)
        except ValueError:
            masa = None
        g = re.search(r"stationid=([^'\"]*)", baris)
        lat, lon = koord.get(g[1] if g else None, (None, None))
        keluar.append({"nama": c[2], "daerah": c[3], "masa": masa, "paras": nombor(c[7]),
                       "waspada": nombor(c[9]), "amaran": nombor(c[10]), "bahaya": nombor(c[11]),
                       "lat": lat, "lon": lon})
    if not keluar:
        raise ValueError("tiada stesen ditemui; format JPS mungkin berubah")
    return keluar


def sungai():
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(ambil, JPS + "/aras-air/data-paras-air/aras-air-data/?state=TRG&district=ALL&station=ALL&lang=ms")
        b = ex.submit(ambil, JPS + "/wp-content/themes/enlighten/data/latestreadingstrendabc.json")
        return urai_jps(a.result(), json.loads(b.result()))


def daerah_terjejas(teks):
    """Daerah Terengganu dalam teks METMalaysia; tanpa kurungan = seluruh negeri."""
    kena = set()
    for m in re.finditer(r"(?<!hulu )(?<!kuala )terengganu(?:\s*\(([^)]*)\)|:\s*([^.•]*))?", teks.lower()):
        butir = m[1] or m[2]
        kena |= {d for d in DAERAH if d in butir} if butir else set(DAERAH)
    return sorted(kena)


def urai_cuaca(data):
    keluar = []
    for x in data:
        teks, tajuk = x.get("text_bm") or "", x["warning_issue"]["title_bm"]
        if not (x.get("valid_from") and x.get("valid_to")) or "terengganu" not in teks.lower():
            continue
        laut = "laut" in tajuk.lower()  # amaran perairan tidak menaikkan tahap NADI
        keluar.append({"tajuk": tajuk, "daerah": [] if laut else daerah_terjejas(teks),
                       "mula": datetime.fromisoformat(x["valid_from"]).replace(tzinfo=MYT),
                       "tamat": datetime.fromisoformat(x["valid_to"]).replace(tzinfo=MYT)})
    return keluar


def cuaca():
    return urai_cuaca(json.loads(ambil("https://api.data.gov.my/weather/warning?limit=100")))


def pps_manual():
    kini, keluar = datetime.now(MYT), []
    with open(DATA / "pps.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            masa = datetime.fromisoformat(r["masa_semak"])
            masa = masa if masa.tzinfo else masa.replace(tzinfo=MYT)
            if kini - masa <= PPS_LAPUK:
                keluar.append({**r, "lat": nombor(r["lat"]), "lon": nombor(r["lon"])})
    return keluar


def belum(sebab):
    def f():
        raise RuntimeError(sebab)
    return f


SUMBER = {
    "JPS Public InfoBanjir": ("sungai", sungai),
    "METMalaysia (data.gov.my)": ("cuaca", cuaca),
    "PPS manual (pps.csv)": ("manual", pps_manual),
    "InfoBencana JKM": ("pps", belum("belum disambung: portal memutuskan sambungan dari pelayan ujian")),
    "iBencana KPM": ("pps", belum("belum disambung: portal memutuskan sambungan dari pelayan ujian")),
    "NADMA/APM": ("pps", belum("belum disambung: API perlukan akaun rasmi")),
    "TNB Power Alert": ("tenaga", belum("belum disambung: tiada API awam disahkan")),
}


def kumpul():
    def satu(item):
        nama, (jenis, f) = item
        try:
            return nama, jenis, f(), None
        except Exception as e:  # satu sumber gagal tidak menghentikan yang lain
            return nama, jenis, [], f"{type(e).__name__}: {e}" if not isinstance(e, RuntimeError) else str(e)
    data, status, ok = {}, {}, {"sungai": False, "cuaca": False, "pps": False}
    with ThreadPoolExecutor(len(SUMBER)) as ex:
        for nama, jenis, item, ralat in ex.map(satu, SUMBER.items()):
            data.setdefault(jenis, []).extend(item)
            status[nama] = {"ok": ralat is None, "bilangan": len(item), "ralat": ralat or ""}
            if jenis in ok and ralat is None:
                ok[jenis] = True
    return data, status, ok


def senarai_nadi():
    with open(DATA / "nadi.csv", encoding="utf-8") as f:
        return [{**r, "lat": nombor(r["lat"]), "lon": nombor(r["lon"])} for r in csv.DictReader(f)]
