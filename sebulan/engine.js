// Enjin lukisan Kalau Studio. Setiap video ditakrif dalam videos.js.
const K='stroke="#1d1f27" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"';
const Y='#ffd84d',N='#86d991',R='#ff7b6b',B='#4c86d9',W='#fff',SKY='#cfe8ff';
const cl=x=>Math.max(0,Math.min(1,x)),popf=x=>{x=cl(x);return x==0?0:1+2.7*(x-1)**3+1.7*(x-1)**2},ease=x=>1-(1-cl(x))**3;
const at=(x,y,s,h,r=0)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})">${h}</g>`;
const T=(x,y,z,s,f='#1d1f27')=>`<text x="${x}" y="${y}" font-size="${z}" style="fill:${f}">${s}</text>`;
const L=d=>`<path d="${d}" fill="none" ${K}/>`,F=(d,f)=>`<path d="${d}" fill="${f}" ${K}/>`;
const Q=(x,y,w,h,f,r=12)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${K}/>`;
const C=(x,y,r,f)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${K}/>`;
// --- masa: t = saat dalam babak, ps = masa mula setiap bahagian sari kata
let t=0,ps=[0],first=false;const EV=new Set();
const start=a=>{const i=Math.floor(a),n=ps.length-1;return ps[Math.min(i,n)]+(a-i)*((ps[i+1]??ps[n]+2)-ps[Math.min(i,n)])};
const pop=a=>{if(a<=0&&first)return 1;const s=start(a)+.08;EV.add(s.toFixed(2));return popf((t-s)/.35)};
const on=a=>t>=start(a);
// --- papan teks yang muat sendiri
const wd=s=>[...String(s)].reduce((a,c)=>a+('iljI.,|\':'.includes(c)?.36:'!“”'.includes(c)?.52:c==' '?.3:'mwMW'.includes(c)?.95:/[A-Z0-9$?≈+]/.test(c)?.72:.62),0);
function G(s,x,y,{a=0,f=W,z=110,w=760,r=0,c}={}){const ls=String(s).split('|'),m=Math.max(...ls.map(wd));z=Math.min(z,(w-70)/m);const W2=m*z+70,H=ls.length*z*1.12+56;
 return at(x,y,pop(a),`<rect x="${-W2/2}" y="${-H/2}" width="${W2}" height="${H}" rx="28" fill="${f}" ${K}/>`+ls.map((l,i)=>T(0,(i-(ls.length-1)/2)*z*1.12+z*.36,z,l,c||(f==B?'#fff':undefined))).join(''),r)}
const AB=(a,b,o=0)=>G('A|'+a,275,600,{a:o,f:B,w:430,z:62,r:-4})+G('B|'+b,800,600,{a:o+.5,f:Y,w:430,z:62,r:4});
const count=(from,to,pre='',suf='',a=0,dur=1.6,f=Y,y=590,z=150)=>{const p=ease((t-start(a))/dur),v=Math.round(from+(to-from)*p).toLocaleString('en-US');const s=pre+v+suf,m=wd(pre+Math.max(from,to).toLocaleString('en-US')+suf);z=Math.min(z,820/m);const w=m*z+90;return at(540,y,1,`<rect x="${-w/2}" y="${-z*.8}" width="${w}" height="${z*1.6}" rx="28" fill="${f}" ${K}/>`+T(0,z*.36,z,s),-2)};
function resit(title,rows,tot,x=670){const h=170+rows.length*88+(tot?150:20),y0=1200-h-40;let o=`<path d="M${x-300} ${y0}H${x+300}V${y0+h}l-60 -36l-60 36l-60 -36l-60 36l-60 -36l-60 36l-60 -36l-60 36l-60 -36l-60 36Z" fill="#fff" ${K}/>`+T(x,y0+80,50,title)+L(`M${x-250} ${y0+112}H${x+250}`);
 rows.forEach(([k,v,a],i)=>{const q=y0+180+i*88;if(on(a)){EV.add((start(a)+.08).toFixed(2));o+=`<text x="${x-250}" y="${q}" font-size="44" style="text-anchor:start;font-weight:700">${k}</text><text x="${x+250}" y="${q}" font-size="44" style="text-anchor:end">${v}</text>`}});
 if(tot){const q=y0+180+rows.length*88;o+=on(tot[1])?L(`M${x-250} ${q-40}H${x+250}`)+at(x,q+48,pop(tot[1]),T(0,0,Math.min(92,500/wd(tot[0])),tot[0],tot[2]||'#d93a2b')):''}return o}
// --- orang
function man(m,arm='down',o={}){const b=Math.sin(t*5)*4,top=o.top||B;
 const mo={happy:L('M-28 -346Q0 -312 28 -346'),shock:`<ellipse cx="0" cy="-332" rx="15" ry="21" fill="#1d1f27"/>`,think:L('M-20 -334L22 -342'),sad:L('M-26 -322Q0 -350 26 -322'),sleep:L('M-14 -334H14')}[m];
 const br=m=='shock'?L('M-38 -393L-18 -400M38 -393L18 -400'):m=='sad'?L('M-40 -400L-18 -392M40 -400L18 -392').replace('-400L-18 -392','-392L-18 -402').replace('-400L18 -392','-392L18 -402'):'';
 const eye=m=='sleep'?L('M-36 -368H-16M16 -368H36'):`<circle cx="-25" cy="-368" r="8"/><circle cx="25" cy="-368" r="8"/>`;
 const arms={down:'M0 -255L-60 -165M0 -255L60 -165',up:'M0 -255L-85 -330M0 -255L85 -330',head:'M0 -255L-95 -270L-68 -345M0 -255L95 -270L68 -345',shrug:'M0 -255L-65 -205L-115 -260M0 -255L65 -205L115 -260',point:'M0 -255L-60 -165M0 -255L115 -300'}[arm];
 const hair=o.tudung?`<path d="M-74 -365Q-80 -458 0 -458Q80 -458 74 -365Q95 -270 45 -270Q80 -340 48 -400Q0 -430 -48 -400Q-80 -340 -45 -270Q-95 -270 -74 -365Z" fill="${o.tudung}" stroke="#1d1f27" stroke-width="7"/>`:`<path d="M-72 -385Q-70 -455 0 -452Q72 -452 72 -385Q40 -425 10 -412Q-30 -400 -72 -385Z" fill="#1d1f27"/>`;
 return `<g transform="translate(0 ${b})">${L(arms)}${Q(-24,-275,48,140,top,20)}${C(0,-365,74,W)}${hair}${eye}${br}${mo}</g>${L('M-12 -138L-42 0M12 -138L42 0')}`}
// M(x, mood, arm, {then:[mood,arm], a:bahagian bertukar, s:skala})
const M=(x,m,arm,o={})=>{const k=o.then&&on(o.a??1);return at(x,o.y||1240,o.s||1.05,man(k?o.then[0]:m,k?o.then[1]:arm,o))};
// --- barang (asal di tengah bawah)
const train=()=>F('M-330 -200H190Q310 -190 345 -50Q345 -25 315 -25H-330Z',W)+`<path d="M-326 -75H335L340 -45Q335 -30 315 -30H-326Z" fill="#e23b3b"/>`+[0,1,2,3].map(i=>Q(-285+i*125,-165,90,70,SKY)).join('')+F('M215 -165Q275 -150 300 -95H215Z',SKY)+[-240,-130,130,240].map(x=>C(x,-14,22,'#555')).join('');
const palmf=()=>L('M0 0Q25 -170 0 -330')+['M0 -330Q-90 -400 -140 -300','M0 -330Q90 -400 140 -300','M0 -330Q-60 -450 -130 -410','M0 -330Q60 -450 130 -410'].map(d=>`<path d="${d}" fill="none" stroke="#1d1f27" stroke-width="32" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#4fae62" stroke-width="16" stroke-linecap="round"/>`).join('');
const PR={train,palm:palmf,
 bas:()=>Q(-190,-230,380,195,Y,26)+[-160,-50,60].map(x=>Q(x,-200,90,75,SKY,10)).join('')+C(-105,-28,30,'#555')+C(105,-28,30,'#555'),
 kereta:()=>F('M-190 -50V-125L-115 -145L-65 -225H75L125 -145L190 -122V-50Z',R)+F('M-85 -148L-48 -200H0V-148Z',SKY)+F('M22 -148V-200H62L92 -148Z',SKY)+C(-105,-42,40,'#555')+C(105,-42,40,'#555'),
 rumah:()=>Q(-150,-210,300,210,'#fff1d6',6)+F('M-200 -200L0 -355L200 -200Z','#b8503f')+Q(-38,-125,76,125,'#7a4a2b',4)+Q(-125,-165,62,60,SKY,4)+Q(63,-165,62,60,SKY,4),
 kl:()=>{let o='';for(const[x,w,h,f]of[[-210,80,200,'#9db8ee'],[130,80,240,B]]){o+=Q(x,-h,w,h,f,4);for(let y=-h+40;y<-30;y+=45)o+=`<path d="M${x+16} ${y}H${x+w-16}" stroke="#fff" stroke-width="7"/>`}for(const x of[-105,20])o+=F(`M${x} 0V-280L${x+20} -325L${x+42} -385L${x+64} -325L${x+85} -280V0Z`,'#d5dde8')+L(`M${x+8} -200H${x+77}M${x+8} -110H${x+77}`);return o+Q(-22,-190,44,20,'#d5dde8',4)},
 mamak:()=>Q(-200,-250,400,60,'#157a3c',6)+T(0,-205,40,'MAMAK','#ffe66b')+[0,1,2,3,4,5,6,7].map(i=>F(`M${-200+i*50} -190H${-150+i*50}V-155Q${-175+i*50} -125 ${-200+i*50} -155Z`,i%2?W:'#e23b3b')).join('')+L('M-190 -140V0M190 -140V0')+Q(-130,-80,260,20,'#e0a566',6)+L('M-100 -60V0M100 -60V0'),
 lampu:()=>L('M0 -330V-280')+C(0,-190,92,Y)+Q(-40,-105,80,60,'#bbb',10)+L('M-25 -185L0 -150L25 -185M-150 -190H-120M120 -190H150M-105 -290L-125 -312M105 -290L125 -312'),
 lampumati:()=>C(0,-190,92,'#8b8f9c')+Q(-40,-105,80,60,'#bbb',10)+L('M-35 -225L35 -155M35 -225L-35 -155'),
 lilin:()=>Q(-35,-170,70,170,W,8)+L('M0 -170V-195')+at(0,-195,1+.08*Math.sin(t*14),F('M0 0Q-45 -50 0 -120Q45 -50 0 0Z',Y)),
 peti:()=>Q(-110,-340,220,340,'#dfe8f2',18)+L('M-110 -220H110M70 -300V-255M70 -190V-110'),
 katil:()=>L('M-210 -190V0M210 -60V0')+Q(-205,-120,415,75,B,18)+Q(-185,-165,120,55,W,20),
 jam:()=>C(0,-170,150,W)+L('M0 -170V-270M0 -170L65 -135M0 -305V-290M0 -50V-35M-135 -170H-120M120 -170H135'),
 kopi:()=>F('M-85 -230H85L60 0H-60Z',W)+F('M-79 -170H79L69 -70H-69Z','#a9744f')+Q(-98,-260,196,36,'#7a4a2b',10),
 bumi:()=>C(0,-175,170,'#5aa9e6')+F('M-120 -250Q-60 -320 -10 -270Q-30 -210 -80 -190Q-130 -190 -120 -250Z','#63bf72')+F('M20 -190Q90 -230 130 -170Q110 -80 50 -70Q10 -120 20 -190Z','#63bf72')+F('M-80 -120Q-30 -130 -30 -80Q-60 -40 -90 -80Z','#63bf72'),
 bulan:()=>C(0,-150,140,'#e9e4d0')+C(-45,-190,26,'#cfc8ad')+C(50,-130,34,'#cfc8ad')+C(-30,-85,18,'#cfc8ad'),
 bintang:()=>[[-150,-260],[0,-330],[160,-250],[-80,-120],[110,-90]].map(([x,y],i)=>at(x,y,.8+.2*Math.sin(t*4+i),F('M0 -40L11 -12L40 -10L17 9L25 38L0 21L-25 38L-17 9L-40 -10L-11 -12Z',Y))).join(''),
 ombak:()=>F('M-230 0V-110Q-170 -190 -115 -110Q-60 -190 0 -110Q60 -190 115 -110Q170 -190 230 -110V0Z','#5aa9e6'),
 angin:()=>L('M-200 -240H90Q150 -240 150 -290Q150 -330 105 -325M-160 -160H170Q220 -160 215 -105Q205 -70 165 -80M-200 -80H40'),
 duit:()=>[0,1,2,3].map(i=>Q(-140+i*8,-90-i*42,280,80,'#a9dcb0',10)+C(i*8,-50-i*42,24,W)).join('')+T(24,-164,30,'RM'),
 syiling:()=>[0,1,2,3,4].map(i=>`<ellipse cx="0" cy="${-35-i*42}" rx="100" ry="32" fill="${Y}" ${K}/>`).join(''),
 tabung:()=>`<ellipse cx="0" cy="-150" rx="160" ry="115" fill="#ff9ebb" ${K}/>`+Q(-105,-60,45,60,'#ff9ebb',8)+Q(60,-60,45,60,'#ff9ebb',8)+C(150,-150,38,'#ffc1d4')+L('M-40 -268H40M142 -155V-145M160 -155V-145')+`<circle cx="85" cy="-190" r="9"/>`,
 dompet:()=>Q(-160,-210,320,210,'#a9744f',24)+Q(60,-140,120,75,'#8a5a3a',16)+C(105,-103,12,Y),
 kad:()=>Q(-190,-240,380,235,B,22)+`<path d="M-186 -190H186V-140H-186Z" fill="#1d1f27"/>`+Q(-150,-105,70,50,Y,8)+T(60,-55,36,'•••• 1234','#fff'),
 fon:()=>Q(-100,-370,200,370,'#1d1f27',30)+`<rect x="-82" y="-345" width="164" height="310" rx="14" fill="#cfe8ff"/>`+L('M-20 -20H20').replace('#1d1f27','#fff'),
 wifi:()=>L('M-150 -210Q0 -340 150 -210M-95 -145Q0 -225 95 -145M-45 -80Q0 -115 45 -80')+C(0,-30,16,'#1d1f27'),
 cincin:()=>`<circle cx="0" cy="-110" r="95" fill="none" stroke="#1d1f27" stroke-width="40"/><circle cx="0" cy="-110" r="95" fill="none" stroke="${Y}" stroke-width="22"/>`+F('M-50 -260L-25 -300H25L50 -260L0 -200Z',SKY),
 buku:()=>F('M-170 -190L0 -260L170 -190L0 -120Z','#1d1f27')+F('M-95 -150V-70Q0 -10 95 -70V-150L0 -112Z',B)+L('M150 -185V-90')+C(150,-80,12,Y),
 tilam:()=>Q(-210,-150,420,110,W,34)+L('M-210 -95H210')+L('M-170 -40V0M170 -40V0')+at(-20,-10,.5,Q(-70,-60,140,70,'#a9dcb0',8)),
 nyamuk:()=>at(0,-160+Math.sin(t*22)*7,1.25,`<ellipse cx="-50" cy="-62" rx="24" ry="68" fill="#e8f3ff" ${K} transform="rotate(-35 -50 -62)"/><ellipse cx="35" cy="-66" rx="24" ry="68" fill="#e8f3ff" ${K} transform="rotate(30 35 -66)"/><ellipse cx="0" cy="0" rx="85" ry="24" fill="#555" ${K}/>`+C(-98,-6,27,'#555')+L('M-120 8L-172 58M-45 20L-70 85M0 24L5 92M45 20L78 85')),
 katak:()=>`<ellipse cx="0" cy="-75" rx="130" ry="72" fill="#63bf72" ${K}/>`+C(-60,-155,36,'#63bf72')+C(60,-155,36,'#63bf72')+`<circle cx="-60" cy="-158" r="13"/><circle cx="60" cy="-158" r="13"/>`+L('M-60 -85Q0 -45 60 -85'),
 tingkap:()=>Q(-150,-420,300,400,'#e6e9ef',120)+Q(-110,-380,220,320,'#8cc8f5',90)+F('M-85 -190Q-60 -240 -20 -210Q20 -250 50 -200Q90 -200 80 -165H-85Z',W)+`<circle cx="0" cy="-92" r="9" fill="#1d1f27"/>`,
 lapis:()=>[[-130,'LUAR',B],[0,'TENGAH',Y],[130,'DALAM',N]].map(([x,s,f])=>Q(x-28,-360,56,300,f,14)+T(x,-15,26,s)).join('')+C(0,-120,9,'#1d1f27'),
 kapal:()=>F('M-230 -130Q-200 -190 -100 -190H120Q220 -180 235 -130Q220 -90 120 -90H-180Z',W)+F('M-215 -160L-250 -270H-190L-130 -190Z',R)+F('M-20 -120L-90 -10H-30L70 -120Z','#9db8ee')+[0,1,2,3,4].map(i=>C(-80+i*48,-152,10,SKY)).join(''),
 lif:()=>L('M0 -520V-380')+Q(-140,-380,280,380,'#cdd3dc',8)+Q(-112,-330,108,322,W,4)+Q(4,-330,108,322,W,4)+Q(-45,-370,90,32,'#1d1f27',6),
 lubang:()=>`<ellipse cx="0" cy="-35" rx="200" ry="48" fill="#1d1f27"/>`+L('M-215 -30Q-230 -75 -165 -80M215 -30Q230 -75 165 -80'),
 otak:()=>F('M-130 -120Q-170 -190 -110 -230Q-90 -300 -10 -280Q70 -310 105 -240Q170 -200 130 -120Q110 -60 30 -70Q-40 -40 -80 -70Q-120 -70 -130 -120Z','#ff9ebb')+L('M-60 -220Q-20 -180 -60 -140M20 -240Q0 -190 50 -170Q80 -150 50 -115'),
 beg:()=>Q(-140,-200,280,195,'#a9744f',18)+L('M-55 -202V-245H55V-202M-140 -110H140')+Q(-22,-128,44,36,Y,6),
 gunung:()=>F('M-230 0L-60 -330L0 -270L50 -340L230 0Z','#8aa0b8')+F('M-60 -330L-100 -250L-60 -270L-25 -235L0 -270Z',W),
 matahari:()=>[0,1,2,3,4,5,6,7].map(i=>at(0,-170,1,L('M0 -135V-170'),i*45+t*12)).join('')+C(0,-170,105,Y),
 jambatan:()=>L('M-240 -80H240M-110 0V-300M110 0V-300M-240 -90L-110 -300L0 -90L110 -300L240 -90M-60 -190V-80M60 -190V-80')+F('M-250 0Q-190 -30 -125 0T0 0T125 0T250 0V20H-250Z','#5aa9e6'),
 nasi:()=>[0,1,2].map(i=>at(-120+i*120,0,.9,F('M-75 0L-50 -100Q0 -150 50 -100L75 0Z','#c99560')+L('M-60 -50H60M0 -122V0'))).join(''),
 mee:()=>F('M-170 -130H170Q150 0 0 0Q-150 0 -170 -130Z',W)+L('M-130 -135Q-100 -190 -60 -140Q-20 -200 20 -140Q60 -195 90 -140Q120 -180 140 -135')+L('M60 -150L150 -300M95 -150L190 -290'),
 sup:()=>F('M-170 -130H170Q150 0 0 0Q-150 0 -170 -130Z',R)+L('M-60 -170Q-90 -210 -60 -250M0 -170Q-30 -210 0 -250M60 -170Q30 -210 60 -250'),
 ramai:()=>[-170,-85,0,85,170].map((x,i)=>at(x,-Math.abs(Math.sin(t*6))*30*(i%2?1:.9),.5,man(i%2?'happy':'shock','up',{top:[B,R,N,Y,'#b08be0'][i]}))).join(''),
 pejabat:()=>Q(-130,-380,260,380,'#9db8ee',6)+[0,1,2,3].map(j=>[-90,-25,40].map(x=>Q(x,-345+j*70,48,42,W,4)).join('')).join('')+Q(-30,-62,60,62,'#1d1f27',4),
 graf:()=>L('M-200 -330V0H210')+[[-160,90],[-60,150],[40,225],[140,310]].map(([x,h],i)=>Q(x-35,-h,70,h,[N,N,Y,R][i],4)).join(''),
 surat:()=>Q(-130,-330,260,330,W,8)+T(0,-265,42,'NOTIS')+L('M-90 -225H90M-90 -180H90M-90 -135H90M-90 -90H20'),
 bola:()=>C(0,-120,115,W)+F('M0 -165L43 -134L27 -83H-27L-43 -134Z','#1d1f27')+L('M0 -165V-232M43 -134L105 -155M27 -83L65 -30M-27 -83L-65 -30M-43 -134L-105 -155'),
 pangkah:()=>`<path d="M-130 -290L130 -40M130 -290L-130 -40" stroke="#d93a2b" stroke-width="42" stroke-linecap="round"/>`,
 naik:()=>F('M-55 0V-150H-120L0 -290L120 -150H55V0Z',R),turun:()=>F('M-55 -290V-140H-120L0 0L120 -140H55V-290Z',N),
 // jaring lapisan bumi untuk video lubang
 terowongtengah:()=>PR.terowong().replace(/<g transform="translate\(0 [^)]*\)/,`<g transform="translate(0 ${-165+Math.sin(t*30)*6})`),
 terowong:()=>C(0,-200,200,'#63bf72')+C(0,-200,150,'#e0a566')+C(0,-200,75,R)+`<rect x="-24" y="-404" width="48" height="408" fill="#1d1f27"/>`+at(0,-200-Math.cos(t*1.5)*170,.16,man('shock','up'),0)};
const P=(n,x,y=1240,s=1,o={})=>at(x,y,s*(o.a===undefined?1:pop(o.a)),PR[n](),o.r||0);
const X=(x,y,s,a)=>at(x,y,s*pop(a),PR.pangkah());
const Z=(s,x,y,z,a,r=0,f='#d93a2b')=>at(x,y,pop(a),T(0,0,z,s,f),r);
const ground=()=>L('M60 1240H1020');
// --- nombor ke sebutan Melayu untuk skrip suara
const SA=['kosong','satu','dua','tiga','empat','lima','enam','tujuh','lapan','sembilan'];
function kata(n){n=+n;if(n<10)return SA[n];if(n==10)return'sepuluh';if(n==11)return'sebelas';if(n<20)return SA[n-10]+' belas';const j=(d,u,se)=>(n<2*d?se:kata(Math.floor(n/d))+' '+u)+(n%d?' '+kata(n%d):'');
 return n<100?SA[Math.floor(n/10)]+' puluh'+(n%10?' '+SA[n%10]:''):n<1e3?j(100,'ratus','seratus'):n<1e6?j(1e3,'ribu','seribu'):j(1e6,'juta','satu juta')}
const sebut=s=>s.replace(/(\d),(?=\d{3})/g,'$1').replace(/RM(\d+) juta/g,(_,n)=>kata(n)+' juta ringgit').replace(/RM(\d+)/g,(_,n)=>kata(n)+' ringgit').replace(/S\$(\d+)/g,(_,n)=>kata(n)+' dolar Singapore').replace(/(\d+)%/g,(_,n)=>kata(n)+' peratus').replace(/ke-(\d+)/g,(_,n)=>'ke '+kata(n)).replace(/\d+/g,n=>kata(n));
const W_=s=>s.trim().split(/\s+/).length;
