"""Pendekkan jeda sahaja (tiada perubahan kelajuan) dan alih masa perkataan -> suara-potong.wav, masa.js"""
import json,re,os,sys,subprocess,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/'+sys.argv[1])
SR=44100
x=np.frombuffer(subprocess.check_output('ffmpeg -v error -i suara.mp3 -ac 1 -ar 44100 -f s16le -'.split()),np.int16).astype(float)
log=subprocess.run('ffmpeg -hide_banner -i suara.mp3 -af silencedetect=n=-35dB:d=0.24 -f null -'.split(),capture_output=True,text=True).stderr
S=list(zip(map(float,re.findall(r'silence_start: (\S+)',log)),map(float,re.findall(r'silence_end: (\S+)',log))))
A=json.load(open('suara.json'));t=''.join(A['chars']);par=[A['s'][m.start()] for m in re.finditer(r'\n\n',t)]
cut=[]
for a,b in S:
    keep=.34 if any(a-.4<p<b+.4 for p in par) else .2
    if b-a>keep: m=(b-a-keep)/2;c=(a+b)/2;cut.append((c-m,c+m))
out=[];p=0;f=int(.008*SR)
for a,b in cut+[(len(x)/SR,None)]:
    s=x[int(p*SR):int(a*SR)].copy()
    if len(s)>2*f: s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f)
    out.append(s);p=b
y=np.concatenate(out)
new=lambda q:q-sum(min(q,b)-a for a,b in cut if q>a)
w=[round(new(v),3) for _,v in json.load(open('masa.json'))['w']];d=len(y)/SR+.7
subprocess.run('ffmpeg -v error -y -f s16le -ar 44100 -ac 1 -i - suara-potong.wav'.split(),input=y.astype('<i2').tobytes(),check=True)
open('masa.js','w').write('window.MASA='+json.dumps(dict(d=round(d,3),w=w))+';\n');print('panjang',round(d,1))
