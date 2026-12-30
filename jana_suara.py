import json,urllib.request,base64
lines=["[excited] Ni yang orang tak nampak, sebelum Karnival Truly Terengganu bermula!",
"Pentas tengah disiapkan. Lampu, skrin, semua tengah diuji.",
"Penari pun tengah raptai. Gendang? Dah sedia!",
"[excited] Satu sampai lima Januari, dekat Dataran Shahbandar, Kuala Terengganu!",
"Hari pertama je dah ada permainan tradisional, demonstrasi budaya, pertandingan mewarna, sampailah podcast waktu malam.",
"[curious] So... korang nak datang dengan siapa? Tag orang tu sekarang!"]
for name,v in dict(lelaki="TX3LPaxmHKxFdv7VOQHJ",wanita="cgSgspJ2msm6clMCkdW9").items():
    b=json.dumps(dict(text="\n\n".join(lines),model_id="eleven_v3",language_code="ms",seed=7,voice_settings=dict(stability=0.5,similarity_boost=0.8))).encode()
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128",b,{"Content-Type":"application/json"})
    try: d=json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: print(name,e.read());continue
    open(name+".mp3","wb").write(base64.b64decode(d["audio_base64"]));json.dump(d["alignment"],open(name+".json","w"))
    a=d["alignment"];print(name,a["character_end_times_seconds"][-1]);s="".join(a["characters"]);print(repr(s))
