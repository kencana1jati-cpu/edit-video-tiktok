import unittest
from datetime import datetime, timedelta
from nadi_monitor.risk import MYT, nilai, tahap, buletin

K = datetime(2026, 1, 1, 8, tzinfo=MYT)
OK = {"sungai": True, "pps": True, "cuaca": True}
N = {"id": "1", "nama": "Contoh", "daerah": "Besut", "lat": 5.0, "lon": 103.0}


def S(paras, **k):
    return {"nama": "S", "lat": 5.01, "lon": 103.0, "paras": paras, "waspada": 33.0,
            "amaran": 34.0, "bahaya": 35.0, "masa": K, **k}


def R(st=(), pps=(), am=(), lap=None, n=N, ok=OK):
    return nilai(n, st, pps, am, lap or {}, K, ok)["tahap"]


class T(unittest.TestCase):
    def test_ambang(self):
        for p, t in ((32.9, "Normal"), (33, "Waspada"), (34, "Amaran"), (35, "Bahaya"), (-9999, None)):
            self.assertEqual(tahap(S(p), K), t)

    def test_lapuk(self):
        self.assertIsNone(tahap(S(36, masa=K - timedelta(hours=4)), K))
        self.assertEqual(R([S(36, masa=K - timedelta(hours=4))]), "TIDAK PASTI")

    def test_keutamaan(self):
        self.assertEqual(R([S(35)]), "P1")
        self.assertEqual(R([S(34)]), "P2")
        self.assertEqual(R([S(33)]), "P3")
        self.assertEqual(R([S(30)]), "TIADA ISYARAT")
        self.assertEqual(R([S(30), S(35, lat=6.0)]), "TIADA ISYARAT")

    def test_daerah(self):
        self.assertEqual(R([S(30), S(35, lat=6.0, daerah="Besut")]), "P3")
        self.assertEqual(R([S(36, bahaya=33.5)]), "TIDAK PASTI")

    def test_pps_dan_cuaca(self):
        q = {"nama": "SK", "daerah": "Besut", "lat": 5.01, "lon": 103.0}
        self.assertEqual(R([S(30)], [q]), "P2")
        self.assertEqual(R([S(30)], [{**q, "lat": None, "lon": None}]), "P3")
        w = {"tajuk": "Ribut", "daerah": ["besut"], "mula": K, "tamat": K}
        self.assertEqual(R([S(30)], am=[w]), "P3")

    def test_laporan(self):
        self.assertEqual(R([S(30)], lap={"1": {"status": "tutup", "masa": K}}), "P1")
        # Laporan selamat tidak memadam isyarat bahaya
        self.assertEqual(R([S(35)], lap={"1": {"status": "selamat", "masa": K}}), "P1")

    def test_sumber_gagal_bukan_selamat(self):
        self.assertEqual(R([S(30)], ok={**OK, "pps": False}), "TIDAK PASTI")
        self.assertEqual(R(n={**N, "lat": None, "lon": None}), "TIDAK PASTI")

    def test_buletin_kosong(self):
        self.assertIn("Senarai NADI kosong", buletin([], {}, K))


if __name__ == "__main__":
    unittest.main()
