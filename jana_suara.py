"""Guna: python3 jana_suara.py <folder_kerja>. Suara asli Malaysia dari ElevenLabs."""
import json,urllib.request,urllib.error,base64,sys
from concurrent.futures import ThreadPoolExecutor
W=sys.argv[1]
lines=["Weh, ni yang orang tak nampak, sebelum Karnival Truly Terengganu start.",
"Pentas pun tengah siapkan lagi. Lampu, skrin, semua tengah test.",
"Penari pulak tengah raptai. Gendang? Dah ready dah!",
"Satu sampai lima Januari ni, kat Dataran Shahbandar, Kuala Terengganu.",
"Hari pertama je dah ada permainan tradisional, demonstrasi budaya, pertandingan mewarna, sampailah podcast malam tu.",
"So, korang nak pergi dengan siapa? Tag la dia sekarang."]
VOICES=dict(hadi="J7ugyyiFOUHAEhlwZk7R",dakstone="A25nd4FfvMM8RUpuDPmV",rizal="jtEc6V0BMZoMqpAMRJbl",
aisyah="qAJVXEQ6QgjOQ25KuoU8",aisyah2="qKNMkrcmsdf29T6K7Dbu",kasih="GlqBE2PF88HyOJJBxQ9T")
def go(kv):
    n,v=kv
    b=json.dumps(dict(text="\n\n".join(lines),model_id="eleven_v3",language_code="ms",voice_settings=dict(stability=0.5,similarity_boost=0.8))).encode()
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128",b,{"Content-Type":"application/json"})
    try: d=json.load(urllib.request.urlopen(r,timeout=100))
    except urllib.error.HTTPError as e: return n,e.code,e.read().decode()[:300]
    open(f"{W}/{n}.mp3","wb").write(base64.b64decode(d["audio_base64"]));json.dump(d["alignment"],open(f"{W}/{n}.json","w"))
    return n,"ok",d["alignment"]["character_end_times_seconds"][-1]
with ThreadPoolExecutor(3) as p:
    for x in p.map(go,VOICES.items()): print(*x)
