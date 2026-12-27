// Semakan pantas: satu gambar bagi setiap babak + jumlah aksara suara
const {chromium}=require('playwright');(async()=>{const out=process.argv[2],b=await chromium.launch();
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:.3});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/index.html?r');await p.evaluate(()=>document.fonts.ready);return p};
const p0=await open(),ids=await p0.evaluate(()=>VIDEOS.map(v=>v.id));
console.log(await p0.evaluate(()=>{let n=0;const r=VIDEOS.map(v=>{const c=v.s.map(s=>s[1].split('|').map(x=>sebut(x.trim())).join(' ')).join('\n').length;n+=c;return v.id+' '+load(v.id).toFixed(0)+'s '+c}).join('\n');return r+'\nJUMLAH '+n}));
await Promise.all([0,1,2,3].map(async k=>{const p=await open();for(let i=k;i<ids.length;i+=4){const n=await p.evaluate(id=>{load(id);return SC.length},ids[i]);for(let j=0;j<n;j++){await p.evaluate(j=>{const q=SC[j];render(q.t0+q.d-.25)},j);await p.screenshot({path:`${out}/${ids[i].slice(0,2)}_${j}.png`})}}}));await b.close()})()
