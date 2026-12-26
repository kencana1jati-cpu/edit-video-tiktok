import argparse
import json
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .risk import MYT, SUSUNAN, buletin, nilai, tahap
from .sources import DATA, kumpul, senarai_nadi

LAPORAN = DATA / "laporan.json"
STATUS_SAH = {"selamat", "air naik", "air masuk", "tutup"}
kunci, kunci_ambil = threading.Lock(), threading.Lock()
_cache = [0, None]


def data_semasa():
    with kunci_ambil:
        if _cache[1] is None or time.monotonic() - _cache[0] > 300:
            _cache[:] = [time.monotonic(), (datetime.now(MYT), *kumpul())]
        return _cache[1]


def baca_laporan():
    if not LAPORAN.exists():
        return {}
    d = json.loads(LAPORAN.read_text(encoding="utf-8"))
    return {k: {**v, "masa": datetime.fromisoformat(v["masa"])} for k, v in d.items()}


def simpan_laporan(id_, status):
    with kunci:
        d = json.loads(LAPORAN.read_text(encoding="utf-8")) if LAPORAN.exists() else {}
        d[id_] = {"status": status, "masa": datetime.now(MYT).isoformat()}
        tmp = LAPORAN.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        tmp.replace(LAPORAN)


def status():
    diambil, data, sumber, ok = data_semasa()
    kini, stesen = datetime.now(MYT), data["sungai"]
    pps = data["manual"] + data["pps"]
    lap = baca_laporan()
    hasil = [nilai(n, stesen, pps, data["cuaca"], lap, kini, ok) for n in senarai_nadi()]
    hasil.sort(key=lambda h: (SUSUNAN[h["tahap"]], h["cuaca_sahaja"], h["daerah"], h["nama"]))
    sungai = [{**s, "tahap": t} for s in stesen if (t := tahap(s, kini)) not in (None, "Normal")]
    sungai.sort(key=lambda s: (("Bahaya", "Amaran", "Waspada").index(s["tahap"]), s["daerah"]))
    return {"masa": diambil.strftime("%d/%m/%Y %H:%M MYT"), "sumber": sumber, "sumber_ok": ok, "nadi": hasil,
            "sungai": sungai, "pps": pps, "cuaca": data["cuaca"], "buletin": buletin(hasil, sumber, diambil)}


class H(BaseHTTPRequestHandler):
    def hantar(self, kod, badan, jenis="application/json"):
        badan = badan if isinstance(badan, bytes) else json.dumps(
            badan, ensure_ascii=False, default=lambda x: x.strftime("%d/%m %H:%M")).encode()
        self.send_response(kod)
        self.send_header("Content-Type", jenis + "; charset=utf-8")
        self.send_header("Content-Length", str(len(badan)))
        self.end_headers()
        self.wfile.write(badan)

    def do_GET(self):
        if self.path == "/":
            self.hantar(200, (Path(__file__).parent / "web/index.html").read_bytes(), "text/html")
        elif self.path == "/api/status":
            self.hantar(200, status())
        else:
            self.hantar(404, {"ralat": "tiada"})

    def do_POST(self):
        # Wajib JSON supaya laman lain tidak boleh menghantar borang rentas asal.
        if self.path != "/api/lapor" or self.headers.get("Content-Type") != "application/json":
            return self.hantar(404, {"ralat": "tiada"})
        try:
            d = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 10000)))
            id_, st = d["id"], d["status"]
        except (ValueError, KeyError, TypeError):
            return self.hantar(400, {"ralat": "permintaan tidak sah"})
        if st not in STATUS_SAH or id_ not in {n["id"] for n in senarai_nadi()}:
            return self.hantar(400, {"ralat": "id atau status tidak sah"})
        simpan_laporan(id_, st)
        self.hantar(200, {"ok": True})


p = argparse.ArgumentParser(prog="nadi_monitor")
p.add_argument("--buletin", action="store_true", help="cetak buletin dan keluar")
p.add_argument("--port", type=int, default=8000)
a = p.parse_args()
if a.buletin:
    print(status()["buletin"])
else:
    print(f"http://127.0.0.1:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
