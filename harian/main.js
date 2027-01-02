const BG={krim:['#faedca','#f6e7bf'],hijau:['#dcefe3','#cfe6d8'],pink:['#fbe0e2','#f5d5d8'],oren:['#fbe3d3','#f5d9c6'],ungu:['#e6e4f4','#dbd8ee'],gelap:['#262a40','#2c3049']};
const $=i=>document.getElementById(i),mark=s=>s.replace(/\*(.+?)\*/g,'<b class=y>$1</b>').replace(/_(.+?)_/g,'<b class=g>$1</b>').replace(/\|/g,'<br>');
let n=0,last=-1;const SC=SKRIP.map(([h,cap,bg],i)=>{const c=cap.split('|').map(nyah),wt=c.map(x=>x.split(/\s+/).map(w=>{const a=MASA.w[n];n+=W_(sebutB(w));return a}));return{h:mark(h),c:c.map(x=>x.replace(/\^/g,'')),wt,bg,draw:LUKIS[i]}});
if(n!==MASA.w.length)throw Error('perkataan tak sepadan '+n+' vs '+MASA.w.length);
SC.forEach((q,i)=>q.t0=i?q.wt[0][0]-.14:0);SC.forEach((q,i)=>{q.d=(SC[i+1]?SC[i+1].t0:MASA.d)-q.t0;q.wt=q.wt.map(a=>a.map(x=>x-q.t0));q.p=q.wt.map((a,k)=>k?a[0]-.08:0)});
function render(g){let i=SC.length-1;while(i&&g<SC[i].t0)i--;const q=SC[i];t=g-q.t0;ps=q.p;first=!i;EV.clear();
 const z=1+.018*Math.min(1,t/q.d);
 $('s').innerHTML=`<g transform="translate(540 850) scale(${z}) translate(-540 -850)">${q.draw()}</g>`+`<text x="520" y="1735" font-size="30" style="font-weight:500;fill:${q.bg=='gelap'?'#c9cce0':'#6b6350'}">${window.NOTA||"Angka anggaran. Setiap orang berbeza."}</text>`;
 if(last!==i){$('t').innerHTML=q.h;const[a,b]=BG[q.bg];document.body.style.setProperty('--b1',a);document.body.style.setProperty('--b2',b);$('t').style.color=q.bg=='gelap'?'#fff':'';last=i}
 let k=q.p.length-1;while(k&&t<q.p[k])k--;const w=q.c[k].split(/\s+/);let j=0;while(j<w.length-1&&t>=q.wt[k][j+1])j++;
 $('c').innerHTML='<div>'+w.map((x,m)=>`<span class="${m==j?'on':''}">${x}</span>`).join(' ')+'</div>';
 return [...EV].map(x=>+x+q.t0)}
