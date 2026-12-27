const fs=require('fs'),vm=require('vm');const c={window:{}};vm.createContext(c);
vm.runInContext(fs.readFileSync('engine.js','utf8')+fs.readFileSync('videos.js','utf8')+';globalThis.O=JSON.stringify(VIDEOS.map(v=>[v.id,v.s[0][0].replace(/[*_]/g,"").replace(/\\|/g," "),v.cap]))',c);
const h=['Ahad','Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu'];let o='# Jadual Kalau Studio: 30 hari\n\nCadangan masa: 8 malam. Tukar ikut waktu pengikut paling aktif dalam Analytics.\n\n';
JSON.parse(c.O).forEach(([id,t,cap],i)=>{const d=new Date(Date.UTC(2026,11,27+i));o+=`## ${i+1}. ${h[d.getUTCDay()]}, ${d.getUTCDate()}/${d.getUTCMonth()+1}/${d.getUTCFullYear()}: ${t}\n\nFail: \`mp4/${id}.mp4\`\n\n\`\`\`\n${cap} #kalaustudio\n\`\`\`\n\n`});fs.writeFileSync('JADUAL.md',o);
