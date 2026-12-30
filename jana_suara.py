"""Guna: python3 jana_suara.py <folder_kerja> <suara> <nama_fail>. Jana SATU suara sahaja (jimat kredit). Suara asli Malaysia dari ElevenLabs."""
import json,urllib.request,urllib.error,base64,sys
W,PILIH,NAMA=sys.argv[1:4]
lines=["[curious] Weh, cuba teka. Apa benda kat belakang diorang ni?",
"Siapa tahu jawapan dia, komen!"]
VOICES=dict(hadi="J7ugyyiFOUHAEhlwZk7R",dakstone="A25nd4FfvMM8RUpuDPmV",rizal="jtEc6V0BMZoMqpAMRJbl",
aisyah="qAJVXEQ6QgjOQ25KuoU8",aisyah2="qKNMkrcmsdf29T6K7Dbu",kasih="GlqBE2PF88HyOJJBxQ9T")
def go(n,v):
    b=json.dumps(dict(text="\n\n".join(lines),model_id="eleven_v3",language_code="ms",voice_settings=dict(stability=0.5,similarity_boost=0.8))).encode()
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128",b,{"Content-Type":"application/json"})
    try: d=json.load(urllib.request.urlopen(r,timeout=100))
    except urllib.error.HTTPError as e: return n,e.code,e.read().decode()[:300]
    open(f"{W}/{n}.mp3","wb").write(base64.b64decode(d["audio_base64"]));json.dump(d["alignment"],open(f"{W}/{n}.json","w"))
    return n,"ok",d["alignment"]["character_end_times_seconds"][-1]
print(*go(NAMA,VOICES[PILIH]))
