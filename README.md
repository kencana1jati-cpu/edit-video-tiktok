# edit-video-tiktok

Video TikTok **Kediaman Pelajar Sejati**: `output/kediaman-pelajar-sejati.mp4`

```
pip install numpy scipy pillow opencv-python-headless
src/prep.sh FOLDER_MOV FOLDER_SDR                 # klip iPhone HDR -> SDR
python src/voice.py                               # suara Aisyah (perlu kredit ElevenLabs)
python src/build.py --clips FOLDER_SDR --work FOLDER_KERJA --out output/video.mp4
```

Jika fail `vo/01.mp3` hingga `vo/15.mp3` wujud, suara dimasukkan dan durasi babak menyesuaikan diri.
Teks dan potongan setiap babak berada dalam senarai `S` di `src/build.py`.

Versi moody (gelap, sinematik, lo-fi): tambah `GAYA=moody` sebelum arahan `python src/build.py`.
Hasil: `output/kediaman-pelajar-sejati-moody.mp4`

Gambar Facebook: `python src/gambar.py FOLDER_SDR FOLDER_KERJA` menghasilkan `output/gambar-fb/`.
