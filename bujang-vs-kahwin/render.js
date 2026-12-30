// node render.js -> bujang-vs-kahwin.mp4 (30 fps). Dibahagi 4 bahagian serentak. Fail kerja dalam folder sementara.
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');process.chdir(__dirname);
const W=fs.mkdtempSync(path.join(os.tmpdir(),'bvk-'));
(async()=>{const F=30,N=4,b=await chromium.launch();const P=await Promise.all([...Array(N)].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);return p}));
const d=await P[0].evaluate(()=>MASA.d),n=Math.round(d*F),ev=new Set();
await Promise.all(P.map(async(p,k)=>{const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',''+F,'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-pix_fmt','yuv420p',`${W}/p${k}.mp4`],{stdio:['pipe','inherit','inherit']}),done=new Promise((r,x)=>ff.on('close',c=>c?x(Error('ffmpeg')):r()));
for(let i=Math.round(n*k/N);i<Math.round(n*(k+1)/N);i++){(await p.evaluate(t=>render(t),i/F)).forEach(x=>ev.add(x.toFixed(2)));if(!ff.stdin.write(await p.screenshot({type:'jpeg',quality:93})))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await done}));
fs.writeFileSync(W+'/l.txt',[...Array(N)].map((_,k)=>`file 'p${k}.mp4'`).join('\n'));const cuts=await P[0].evaluate(()=>SC.slice(1).map(q=>q.t0));await b.close();
fs.writeFileSync(W+'/e.json',JSON.stringify({d:n/F,pop:[...ev].map(Number).filter(x=>x>.2),cuts}));execFileSync('python3',['../sebulan/bunyi.py',W+'/e.json',W+'/e.wav']);
execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',W+'/l.txt','-i','suara-potong.wav','-i',W+'/e.wav','-filter_complex',`[1]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100,apad[a];[2]volume=0.38[s];[a][s]amix=2:normalize=0,alimiter=limit=0.89:level=0,atrim=0:${n/F}[o]`,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','bujang-vs-kahwin.mp4']);
console.log('siap',n/F)})().catch(e=>{console.error(e);process.exit(1)})
