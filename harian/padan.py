"""Padankan dengar.json dengan skrip -> suara.json + masa.json (untuk rakaman yang dihantar pengguna)."""
import json,re,os,sys,subprocess,difflib
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/'+sys.argv[1])
js="const fs=require('fs'),vm=require('vm'),c={D:JSON.parse(fs.readFileSync('dengar.json'))};vm.createContext(c);vm.runInContext(fs.readFileSync('../../sebulan/engine.js','utf8')+fs.readFileSync('video.js','utf8')+';globalThis.O=JSON.stringify({s:SKRIP.map(s=>s[1].split(\"|\").map(x=>sebutB(nyah(x))).join(\" \")),d:D.map(([w,a,b])=>[/\\\\d/.test(w)?sebutB(w.replace(/[.,?!]+$/,\"\").replace(/^(\\\\d\\\\d?)-\\\\1$/,\"$1 $1\")):w,a,b])})',c);process.stdout.write(c.O)"
o=json.loads(subprocess.check_output(['node','-e',js]))
n=lambda x:re.sub(r'\W','',x).lower().replace('okey','okay').replace('koment','komen')
H=[]
for w,a,b in o['d']:
    p=w.split();L=sum(map(len,p)) or 1;q=a
    for x in p:H.append((n(x),q));q+=(b-a)*len(x)/L
S=[];P=[]
for l in o['s']:P.append(len(S));S+=l.split()
T=[None]*len(S)
def put(i,j):T[i]=H[j][1]
sm=difflib.SequenceMatcher(None,[n(x) for x in S],[h[0] for h in H],autojunk=False)
bad=[]
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag=='equal':
        for k in range(i2-i1):put(i1+k,j1+k)
    else:
        bad.append((S[i1:i2],[h[0] for h in H[j1:j2]]))
        if j2>j1:
            a=H[j1][1];b=H[j2][1] if j2<len(H) else a+.5
            for k in range(i1,i2):T[k]=a+(b-a)*(k-i1)/(i2-i1)
for i,v in enumerate(T):
    if v is None:
        k=next((k for k in range(i,len(T)) if T[k] is not None),None);T[i]=(T[i-1]+.15) if k is None or not i else T[i-1]+(T[k]-T[i-1])/(k-i+1)
assert all(a<=b+.001 for a,b in zip(T,T[1:])),'masa tak menaik'
d=float(subprocess.check_output('ffprobe -v error -show_entries format=duration -of csv=p=0 suara.mp3'.split()))
json.dump(dict(d=d,w=[[s,round(t,3)] for s,t in zip(S,T)]),open('masa.json','w'))
ch=[];st=[]
for i,(s,t) in enumerate(zip(S,T)):
    if i in P[1:]:ch+=['\n','\n'];st+=[t,t]
    ch.append(s+' ');st.append(t)
# potong.py hanya perlukan kedudukan perenggan
json.dump(dict(chars=sum([list(c) for c in ch],[]),s=sum([[t]*len(c) for c,t in zip(ch,st)],[]),sumber='rakaman pengguna'),open('suara.json','w'))
print(len(S),'perkataan; tak sama:',bad)
