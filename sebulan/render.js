// Guna: node render.js [id ...]  -> mp4/<id>.mp4 (30 fps, suara Daud + bunyi kesan)
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const D=__dirname,FPS=30,N=4;process.chdir(D);
(async()=>{const b=await chromium.launch();const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('RALAT',e.message);process.exit(1)});await p.goto('file://'+D+'/index.html?r');await p.evaluate(()=>document.fonts.ready);return p};
const pages=await Promise.all([...Array(N)].map(open));
const all=await pages[0].evaluate(()=>VIDEOS.map(v=>v.id)),ids=process.argv[2]?process.argv.slice(2):all;fs.mkdirSync('mp4',{recursive:true});
const kerja=async(id,p)=>{if(!fs.existsSync(`suara/${id}.mp3`))return console.log(id,'TIADA SUARA, langkau');
 const n=Math.round(await p.evaluate(i=>load(i),id)*FPS),v=`mp4/.${id}.v.mp4`,ev=new Set();
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',''+FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-pix_fmt','yuv420p',v],{stdio:['pipe','inherit','inherit']});
 const done=new Promise((r,x)=>ff.on('close',c=>c?x(Error('ffmpeg '+c)):r()));
 for(let i=0;i<n;i++){const e=await p.evaluate(t=>render(t),i/FPS);e.forEach(x=>ev.add(x.toFixed(2)));if(!ff.stdin.write(await p.screenshot({type:'jpeg',quality:92})))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await done;const cuts=await p.evaluate(()=>SC.slice(1).map(q=>q.t0));
 fs.writeFileSync(`mp4/.${id}.json`,JSON.stringify({d:n/FPS,pop:[...ev].map(Number).filter(x=>x>.2),cuts}));
 execFileSync('python3',['bunyi.py',`mp4/.${id}.json`,`mp4/.${id}.wav`]);
 execFileSync('ffmpeg',['-y','-loglevel','error','-i',v,'-i',`suara/${id}.mp3`,'-i',`mp4/.${id}.wav`,'-filter_complex',`[1]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100,apad[a];[2]volume=0.5[s];[a][s]amix=2:normalize=0,alimiter=limit=0.89:level=0,atrim=0:${n/FPS}[o]`,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',`mp4/${id}.mp4`]);
 for(const e of['v.mp4','json','wav'])fs.unlinkSync(`mp4/.${id}.${e}`);console.log(id,'siap',(n/FPS).toFixed(1)+'s')};
const q=[...ids];await Promise.all(pages.map(async p=>{while(q.length)await kerja(q.shift(),p)}));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
