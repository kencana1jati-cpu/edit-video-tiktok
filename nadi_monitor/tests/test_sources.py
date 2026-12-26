import unittest
from nadi_monitor.sources import DAERAH, daerah_terjejas, senarai_nadi, urai_cuaca, urai_jps


class T(unittest.TestCase):
    def test_daerah(self):
        self.assertEqual(daerah_terjejas("negeri Terengganu • Pahang (Kuantan)"), sorted(DAERAH))
        self.assertEqual(daerah_terjejas("Terengganu (Besut dan Hulu Terengganu) • Pahang"), ["besut", "hulu terengganu"])
        self.assertEqual(daerah_terjejas("Pahang (Kuantan)"), [])

    def test_laut_tidak_menaikkan(self):
        w = {"warning_issue": {"title_bm": "Amaran Laut Bergelora"}, "text_bm": "perairan Terengganu",
             "valid_from": "2026-01-01T00:00:00", "valid_to": "2026-01-02T00:00:00"}
        self.assertEqual(urai_cuaca([w])[0]["daerah"], [])

    def test_jps(self):
        td = "".join(f"<td>{x}</td>" for x in ["1", "9", "Sg. X", "Besut", "b", "s", "01/01/2026 08:00",
             "<a href='/index.php/wl-graph/?stationid=77' id='wl'>\n 3.5</a>", "-", "3.0", "4.0", "5.0"])
        s = urai_jps(f"<tr  class='item'>{td}</tr>", [{"a": "77", "c": "5.1", "d": "102.5"}])[0]
        self.assertEqual((s["paras"], s["amaran"], s["lat"]), (3.5, 4.0, 5.1))
        with self.assertRaises(ValueError):
            urai_jps("<html>", [])

    def test_senarai(self):
        n = senarai_nadi()
        self.assertEqual((len(n), len({x["id"] for x in n})), (72, 72))
        self.assertTrue(all(x["lat"] and x["lon"] and x["daerah"].lower() in DAERAH for x in n))
