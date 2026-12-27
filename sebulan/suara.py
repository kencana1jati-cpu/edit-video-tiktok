#!/usr/bin/env python3
"""Jana suara Daud (ElevenLabs) sekali sahaja bagi setiap video, kemudian tulis masa.js.
Guna: python3 suara.py 01-rts 02-ali-kelantan | python3 suara.py semua
Rakaman yang dah ada tak akan dijana semula (tak guna kredit)."""
import subprocess,json,sys,os,base64,re
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__));VOICE='VbhRlZCHaUh9hxeUyRBD'
js="const fs=require('fs'),vm=require('vm');const c={window:{}};vm.createContext(c);vm.runInContext(fs.readFileSync('engine.js','utf8')+fs.readFileSync('videos.js','utf8')+';globalThis.O=JSON.stringify(VIDEOS.map(v=>[v.id,v.s.map(s=>s[1].split(\"|\").map(x=>sebut(x.trim())).join(\" \")).join(String.fromCharCode(10,10))]))',c);console.log(c.O)"
TX=dict(json.loads(subprocess.check_output(['node','-e',js],cwd=D)))
def jana(i):
    m,j=f'{D}/suara/{i}.mp3',f'{D}/suara/{i}.json'
    if os.path.exists(j):
        if json.load(open(j))['text']!=TX[i]: return f'{i}: AMARAN skrip dah berubah, rakaman lama dikekalkan'
        return f'{i}: guna rakaman sedia ada'
    b=json.dumps({'text':TX[i],'model_id':'eleven_multilingual_v2','voice_settings':{'stability':.45,'similarity_boost':.8,'style':.15,'use_speaker_boost':True,'speed':1.12}})
    r=subprocess.run(['curl','-sS','-m','170',f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128','-H','Content-Type: application/json','--data-binary','@-'],input=b.encode(),capture_output=True)
    try:o=json.loads(r.stdout);a=o['alignment']
    except Exception:return f'{i}: GAGAL {r.stdout[:300]} {r.stderr[:200]}'
    open(m,'wb').write(base64.b64decode(o['audio_base64']))
    json.dump({'text':TX[i],'chars':a['characters'],'s':a['character_start_times_seconds'],'e':a['character_end_times_seconds']},open(j,'w'))
    return f'{i}: OK {len(TX[i])} aksara'
if __name__=='__main__':
    ids=list(TX) if sys.argv[1:]==['semua'] else sys.argv[1:]
    with ThreadPoolExecutor(2) as x:
        for l in x.map(jana,ids):print(l,flush=True)
    M={}
    for i in TX:
        j=f'{D}/suara/{i}.json'
        if not os.path.exists(j):continue
        a=json.load(open(j));t=''.join(a['chars'])
        M[i]={'d':round(a['e'][-1]+.9,3),'w':[round(a['s'][m.start()],3) for m in re.finditer(r'\S+',t)]}
        if t!=a['text']:print(i,'AMARAN: teks jajaran berbeza')
    open(f'{D}/masa.js','w').write('window.MASA='+json.dumps(M)+';\n')
