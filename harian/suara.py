"""Rakam suara Daud (eleven_v3) sekali, simpan masa setiap perkataan. Tak jana semula kalau dah ada."""
import subprocess,json,os,sys,base64,re
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/'+sys.argv[1])
js="const fs=require('fs'),vm=require('vm'),c={};vm.createContext(c);vm.runInContext(fs.readFileSync('../../sebulan/engine.js','utf8')+fs.readFileSync('video.js','utf8')+';globalThis.O=SKRIP.map(s=>s[1].split(\"|\").map(x=>sebutB(x.trim())).join(\" \")).join(\"\\\\n\\\\n\")',c);process.stdout.write(c.O)"
T=subprocess.check_output(['node','-e',js]).decode();print(T);print(len(T),'aksara')
if not os.path.exists('suara.json'):
    r=subprocess.run(['curl','-sS','-m','115','https://api.elevenlabs.io/v1/text-to-speech/VbhRlZCHaUh9hxeUyRBD/with-timestamps?output_format=mp3_44100_128','-H','Content-Type: application/json','--data-binary','@-'],input=json.dumps(dict(text=T,model_id='eleven_v3',voice_settings=dict(stability=.5))).encode(),capture_output=True)
    try:o=json.loads(r.stdout);a=o['alignment']
    except Exception:raise SystemExit(f'GAGAL {r.stdout[:300]} {r.stderr[:200]}')
    open('suara.mp3','wb').write(base64.b64decode(o['audio_base64']))
    json.dump(dict(text=T,chars=a['characters'],s=a['character_start_times_seconds'],e=a['character_end_times_seconds']),open('suara.json','w'))
a=json.load(open('suara.json'));t=''.join(a['chars']);print('jajaran sama:',t==a['text'])
t2=re.sub(r'\[[^\]]*\]',lambda m:' '*len(m[0]),t)
w=[(m[0],round(a['s'][m.start()],3)) for m in re.finditer(r'\S+',t2)]
json.dump(dict(d=a['e'][-1],w=w),open('masa.json','w'));print(len(w),'perkataan',a['e'][-1])
