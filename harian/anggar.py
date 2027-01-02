"""Masa anggaran (tanpa suara) untuk semak lukisan sebelum rakam: python3 anggar.py <slug>"""
import subprocess,sys,os,json,re
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/'+sys.argv[1])
js="const fs=require('fs'),vm=require('vm'),c={};vm.createContext(c);vm.runInContext(fs.readFileSync('../../sebulan/engine.js','utf8')+fs.readFileSync('video.js','utf8')+';globalThis.O=SKRIP.map(s=>s[1].split(\"|\").map(x=>sebutB(nyah(x))).join(\" \")).join(\"\\\\n\")',c);process.stdout.write(c.O)"
t=0;w=[]
for l in subprocess.check_output(['node','-e',js]).decode().split('\n'):
    for x in l.split(): w.append(round(t,3));t+=.12+.06*len(x)+(.2 if x[-1] in '.,?!' else 0)
    t+=.15
open('masa.js','w').write('window.MASA='+json.dumps(dict(d=round(t+.7,2),w=w))+';\n');print('anggaran',round(t),'s')
