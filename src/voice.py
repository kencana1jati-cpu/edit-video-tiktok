#!/usr/bin/env python3
"""Jana suara Aisyah (ElevenLabs) ke vo/01.mp3 ... vo/15.mp3, satu fail setiap babak.
Kunci API melalui env ELEVENLABS_API_KEY (dalam sesi cloud, proxy menggantikannya)."""
import json, os, sys, urllib.request
VOICE=os.environ.get('VOICE_ID','XHHq0T7TrxYsw8u6d5SL')  # Aisyah - Warm, Relaxed Lifestyle Creator
L=["Pelajar UMT, UniSZA... masih cari rumah sewa?",
"Kenali, Kediaman Pelajar Sejati, di Kampung Jati, Gong Badak.",
"Empat bilik tidur. Dua katil setiap bilik.",
"Katil dan tilam, semuanya baharu.",
"Ada dapur, dan ruang makan untuk berkumpul.",
"Air fryer dan microwave pun ada.",
"Dapur gas dan peti ais.",
"Sinki berkembar.",
"Mesin basuh.",
"Dua tandas, satu bilik mandi.",
"Parking pun berbumbung.",
"Lebih kurang enam minit saja memandu, ke UMT dan UniSZA.",
"Sewanya, hanya dua ratus ringgit seorang sebulan.",
"Dua orang dah sewa. Tinggal enam kekosongan saja lagi.",
"WhatsApp kami sekarang, sebelum penuh."]
if __name__=='__main__':
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print('aksara:',sum(map(len,L)))
    for i,t in enumerate(L,1):
        p=f'{root}/vo/{i:02d}.mp3'
        if os.path.exists(p): continue
        r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128',
          json.dumps(dict(text=t,model_id='eleven_v3')).encode(),{'Content-Type':'application/json','xi-api-key':os.environ.get('ELEVENLABS_API_KEY','dummy')})
        try: d=urllib.request.urlopen(r).read()
        except urllib.error.HTTPError as e: sys.exit(e.read().decode())
        open(p,'wb').write(d); print(p)
