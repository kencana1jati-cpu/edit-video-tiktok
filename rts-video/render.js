// Usage: node render.js <frames-dir>; then encode with ffmpeg at 24 fps
const {chromium}=require('playwright'),N=Math.min(4,require('os').cpus().length);
(async()=>{const out=process.argv[2];const counts=await Promise.all([...Array(N).keys()].map(async k=>{
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html?r');await p.evaluate(()=>document.fonts.ready);
const n=Math.round(await p.evaluate(()=>DUR)*24);
for(let i=k;i<n;i+=N){await p.evaluate(t=>render(t),i/24);await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}
await b.close();return n}));console.log(counts[0],'frames')})()
