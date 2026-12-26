"""Penilaian risiko NADI. Tiada rangkaian di sini; semua fungsi boleh diuji."""
from datetime import datetime, timedelta, timezone
from math import asin, cos, radians, sin, sqrt

MYT = timezone(timedelta(hours=8))
# Andaian awal - sesuaikan dengan SOP TSO.
RADIUS_SUNGAI_KM = 10
RADIUS_PPS_KM = 5
BACAAN_LAPUK = timedelta(hours=3)
LAPORAN_LAPUK = timedelta(hours=12)
SUSUNAN = {"P1": 0, "P2": 1, "P3": 2, "TIDAK PASTI": 3, "TIADA ISYARAT": 4}


def jarak_km(a, b, c, d):
    a, b, c, d = map(radians, (a, b, c, d))
    h = sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2
    return 12742 * asin(sqrt(h))


def tahap(s, kini):
    """Tahap stesen dikira daripada ambang; None jika lapuk atau tidak sah."""
    paras, masa = s.get("paras"), s.get("masa")
    ambang = [s.get("bahaya"), s.get("amaran"), s.get("waspada")]
    if paras is None or paras <= -100 or masa is None or None in ambang:
        return None
    if not ambang[2] <= ambang[1] <= ambang[0]:
        return None
    if not timedelta(minutes=-10) <= kini - masa <= BACAAN_LAPUK:
        return None
    for nama, had in zip(("Bahaya", "Amaran", "Waspada"), ambang):
        if paras >= had:
            return nama
    return "Normal"


def nilai(nadi, stesen, pps, amaran, laporan, kini, sumber_ok):
    """sumber_ok: {'sungai': bool, 'pps': bool, 'cuaca': bool}"""
    sebab, had = [], "TIADA ISYARAT"

    def naik(p, teks):
        nonlocal had
        sebab.append(f"{p}: {teks}")
        had = min(had, p, key=SUSUNAN.get)

    lap = laporan.get(nadi["id"])
    if lap and kini - lap["masa"] <= LAPORAN_LAPUK:
        if lap["status"] in ("air masuk", "tutup"):
            naik("P1", f"staf lapor {lap['status']}")
        elif lap["status"] == "air naik":
            naik("P2", "staf lapor air naik")
        else:
            sebab.append("staf lapor selamat")

    daerah = nadi["daerah"].lower()
    ada_koordinat = nadi.get("lat") is not None and nadi.get("lon") is not None
    sah = 0
    if ada_koordinat:
        for s in stesen:
            if s.get("lat") is None or s.get("lon") is None:
                continue
            km = jarak_km(nadi["lat"], nadi["lon"], s["lat"], s["lon"])
            t = tahap(s, kini) if km <= RADIUS_SUNGAI_KM else None
            if t is None:
                continue
            sah += 1
            if t != "Normal":
                p = {"Bahaya": "P1", "Amaran": "P2", "Waspada": "P3"}[t]
                naik(p, f"{s['nama']} {t} {s['paras']:.2f} m ({km:.1f} km)")
        for q in pps:
            if q.get("lat") is None or q.get("lon") is None:
                continue
            km = jarak_km(nadi["lat"], nadi["lon"], q["lat"], q["lon"])
            if km <= RADIUS_PPS_KM:
                naik("P2", f"PPS {q['nama']} dibuka ({km:.1f} km)")
    # Stesen di luar radius: hanya yang terburuk dalam daerah, sebagai P3.
    if not any(x.startswith(("P1", "P2")) for x in sebab):
        teruk = [(t, s) for s in stesen if s.get("daerah", "").lower() == daerah
                 and (t := tahap(s, kini)) in ("Bahaya", "Amaran")]
        if teruk:
            t, s = min(teruk, key=lambda x: (x[0] != "Bahaya", x[1]["bahaya"] - x[1]["paras"]))
            naik("P3", f"dalam daerah: {s['nama']} {t} {s['paras']:.2f} m")
    cuaca_sahaja = had == "TIADA ISYARAT"
    for q in pps:
        if q.get("lat") is None and q["daerah"].lower() == daerah:
            cuaca_sahaja = False
            naik("P3", f"PPS {q['nama']} dibuka dalam daerah")
    for w in amaran:
        if w["mula"] <= kini <= w["tamat"] and daerah in w["daerah"]:
            naik("P3", f"amaran cuaca: {w['tajuk']}")

    # Ketiadaan data bukan bukti selamat.
    kurang = [k for k, ok in sumber_ok.items() if not ok]
    if not ada_koordinat:
        kurang.append("koordinat NADI")
    elif not sah:
        kurang.append("bacaan sungai sah berdekatan")
    if had == "TIADA ISYARAT" and kurang:
        had = "TIDAK PASTI"
    sebab.sort(key=lambda x: x[:2])  # P1 dahulu; laporan "staf" di hujung
    return {**nadi, "tahap": had, "sebab": sebab, "data_kurang": kurang,
            "cuaca_sahaja": cuaca_sahaja and had == "P3"}


def buletin(hasil, sumber, kini):
    b = ["PEMAKLUMAN PEMANTAUAN NADI TERENGGANU", kini.strftime("%d/%m/%Y | Semakan %H:%M MYT"), ""]
    for p, ikon in (("P1", "🔴"), ("P2", "🟠"), ("P3", "🟡"), ("TIDAK PASTI", "⚪")):
        kena = [h for h in hasil if h["tahap"] == p]
        b.append(f"{ikon} {p}: {len(kena)} NADI")
        cuaca = [h for h in kena if h["cuaca_sahaja"]]
        kena = [h for h in kena if not h["cuaca_sahaja"]]
        if cuaca:
            b.append(f"• {len(cuaca)} daripadanya kerana amaran cuaca sahaja")
        if p in ("P1", "P2"):
            b += [f"• {h['nama']} ({h['daerah']}): "
                  + "; ".join(x[4:] for x in h["sebab"] if x.startswith(p)) for h in kena]
        elif p == "P3":
            for d in sorted({h["daerah"] for h in kena}):
                b.append(f"• {d}: " + ", ".join(h["nama"] for h in kena if h["daerah"] == d))
    if not hasil:
        b.append("Senarai NADI kosong; tiada penilaian dibuat.")
    b += ["", "SUMBER"]
    b += [f"• {n}: {'OK ' + str(s['bilangan']) + ' rekod' if s['ok'] else 'TIADA DATA - ' + s['ralat']}" for n, s in sumber.items()]
    b.append("Isyarat risiko sahaja; keadaan sebenar perlu disahkan staf NADI/TSO.")
    return "\n".join(b)
