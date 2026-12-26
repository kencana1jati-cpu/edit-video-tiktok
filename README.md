# edit-video-tiktok

## Pemantauan NADI Terengganu

Menilai risiko banjir bagi 72 NADI menggunakan data awam. Hanya perlukan Python 3.10+.

    python3 -m nadi_monitor             # papan pemuka di http://127.0.0.1:8000
    python3 -m nadi_monitor --buletin   # cetak buletin
    python3 -m unittest discover -s nadi_monitor/tests -t .

| Sumber | Status |
|---|---|
| JPS Public InfoBanjir (paras sungai) | Automatik |
| METMalaysia melalui data.gov.my (amaran) | Automatik |
| nadi.my (senarai dan koordinat) | Salinan dalam `data/nadi.csv` |
| JKM, KPM, NADMA/APM (PPS) | Belum disambung; isi `data/pps.csv` secara manual |
| TNB, Windy | Belum disambung |

Peraturan (andaian awal, ubah dalam `risk.py` mengikut SOP):

- **P1**: stesen Bahaya dalam 10 km, atau staf lapor air masuk/tutup
- **P2**: stesen Amaran dalam 10 km, PPS dalam 5 km, atau staf lapor air naik
- **P3**: stesen Waspada dalam 10 km, Amaran/Bahaya atau PPS lain dalam daerah, atau amaran cuaca daratan
- **TIDAK PASTI**: tiada isyarat tetapi ada data yang kurang. Ini bukan bermakna selamat.

Bacaan sungai lebih 3 jam, serta laporan staf dan PPS manual lebih 12 jam, diabaikan.
`masa_semak` dalam `pps.csv` ditulis seperti `2026-12-26T17:00`.
Jarak ialah garis lurus; aliran sungai dan ketinggian tanah tidak dikira.
Pelayan tiada log masuk, jadi ia hanya dibuka pada komputer sendiri (127.0.0.1).
