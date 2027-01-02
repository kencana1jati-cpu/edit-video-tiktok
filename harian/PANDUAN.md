# Video harian Kalau Studio

Format terbukti: dua pihak, kira satu-satu, baki berjalan, pemenang lewat (~70%), twist, soalan penutup. 80-95 saat.
(KL vs JB 113K, purata tonton 27s; Bujang vs Kahwin 12.1K dalam 3 hari, 28.6s. Video pendek 20-28s cuma ~500.)

1. Satu folder `harian/<slug>/`: `video.js` (SKRIP, nyah, sebutB, NOTA), `lukis.js` (LUKIS, satu fungsi setiap babak). Contoh: `spm-vs-degree`, `../bujang-vs-kahwin`.
2. Cari angka sebenar dulu, kira dengan kod, label anggaran dalam NOTA. Semua angka dalam skrip, kotak dan papan mesti sepadan.
3. `python3 anggar.py <slug>` (tanpa suara), `node gambar.js <slug> <folder>`, TENGOK gambar: tiada bertindih, tiada lajur kosong, dua pihak nampak dari saat 0.
4. Baru rakam: `python3 suara.py <slug>` (Daud, eleven_v3, ~490 kredit; tak ulang kalau suara.json ada). Jangan tukar suara.
5. `python3 potong.py <slug>`, `gambar.js` sekali lagi, `node render.js <slug>` (~80 saat).
6. Semak: whisper small untuk sebutan, decode 0 ralat, contact sheet.

Ayat: bahasa bersembang, kelakar sikit, [curious]/[chuckles]/[sighs] berpada. Elak KL vs JB (penonton dah bosan).
Penutup mesti soalan yang mudah dijawab dengan nombor atau pihak, sebab komen masih rendah.

## Kalau kredit ElevenLabs habis
Hantar teks skrip (nombor dieja) kepada pengguna; mereka jana audio Daud v4/v3 sendiri dan hantar MP3. Simpan sebagai `<slug>/suara.mp3`, kemudian `dengar.py`, `padan.py`, `potong.py`, `render.js`.

## Topik (ikut susunan)
1. [SIAP, dijadualkan post 2 Jan 2027 8 malam] spm-vs-degree. Caption:
   SPM terus kerja vs sambung degree, umur 30 siapa lagi kaya? 👀 Kiraan contoh, setiap orang berbeza. Gaji pertama kau berapa? 👇 #gaji #spm #degree #ptptn #kalaustudio
2. Suami seorang kerja vs dua-dua kerja (daripada komen penonton)
3. Gaji RM3,000 kampung vs RM5,000 KL
4. Kereta baru vs kereta second hand
5. Rider vs kerja ofis
6. Sewa rumah vs beli rumah
7. Kilang ada OT vs kerja degree

## Andaian spm-vs-degree
Simpan 15% gaji. SPM: 1,800 (18-22), 2,200 (22-25), 2,500 (25-30), 2,800 selepas 30.
Degree: hutang PTPTN 26,000, 2,400 (22-25), 3,800 (25-30), 4,700 selepas 30. Silang pada ~37.7 tahun.
Rujukan: gaji minimum RM1,700; median siswazah 24 tahun ke bawah RM2,369, semua siswazah RM4,781 (DOSM 2025, melalui media). Yang lain anggaran.
