// Barang tambahan
const org=(x,y,s,m,arm,o={})=>at(x,y,s,man(m,arm,o));
const bayi=(x,y,s,m='happy')=>at(x,y+Math.sin(t*6)*4,s,L('M-30 -105L-85 -140M30 -105L85 -140M-22 -45L-55 0M22 -45L55 0')+`<ellipse cx="0" cy="-88" rx="46" ry="56" fill="#ffe7a8" ${K}/>`+F('M-52 -78H52Q48 -20 0 -20Q-48 -20 -52 -78Z',W)+C(0,-205,78,W)+L('M0 -283Q26 -318 -6 -322')+`<circle cx="-27" cy="-210" r="8"/><circle cx="27" cy="-210" r="8"/>`+(m=='happy'?L('M-24 -184Q0 -156 24 -184'):`<ellipse cx="0" cy="-172" rx="20" ry="16" fill="#1d1f27"/>`+`<path d="M-44 -190q-14 22 0 28q14 -6 0 -28M44 -190q-14 22 0 28q14 -6 0 -28" fill="#5aa9e6"/>`));
PR.motor=()=>C(-115,-55,52,'#fff')+C(115,-55,52,'#fff')+C(-115,-55,14,'#555')+C(115,-55,14,'#555')+F('M-150 -130H-20Q10 -80 50 -90L80 -190L108 -180L92 -75Q60 -35 -40 -45Q-70 -100 -135 -100Z',R)+Q(-150,-162,140,34,'#1d1f27',16)+L('M92 -188L60 -215M92 -188L128 -205');
PR.bilik=()=>L('M-170 -190V0M170 -60V0')+Q(-165,-120,335,75,B,18)+Q(-145,-165,105,52,W,20);
PR.botol=()=>Q(-58,-230,116,230,W,26)+`<path d="M-53 -130H53V-28Q53 -5 30 -5H-30Q-53 -5 -53 -28Z" fill="#fff1c9"/>`+L('M20 -180H50M20 -140H50M20 -100H50')+Q(-66,-268,132,42,B,10)+F('M-34 -270Q-30 -300 -14 -308Q-14 -345 0 -345Q14 -345 14 -308Q30 -300 34 -270Z','#ffc46b');
PR.lampin=()=>F('M-150 -190H150V-140Q80 -130 60 0H-60Q-80 -130 -150 -140Z',W)+Q(-150,-190,46,42,Y,6)+Q(104,-190,46,42,Y,6)+L('M-60 0Q0 -40 60 0');
PR.bil=()=>Q(-105,-290,210,290,W,8)+T(0,-232,42,'BIL')+L('M-70 -195H70M-70 -155H70M-70 -115H20')+C(55,-55,32,Y)+T(55,-45,28,'RM');
PR.taska=()=>Q(-200,-230,400,230,'#ffe7a8',6)+F('M-235 -225L0 -365L235 -225Z',B)+Q(-150,-190,300,58,W,8)+T(0,-146,46,'TASKA')+Q(-38,-112,76,112,R,6)+C(-120,-62,34,SKY)+C(120,-62,34,SKY);
PR.pinggan=()=>`<ellipse cx="0" cy="-60" rx="160" ry="58" fill="#fff" ${K}/>`+F('M-85 -65Q-60 -150 0 -145Q60 -150 85 -65Z','#fff7e0')+C(78,-62,24,'#e0a566')+C(-82,-55,20,'#63bf72')+C(0,-52,20,R);
PR.periuk=()=>L('M-150 -120H-195M150 -120H195')+Q(-150,-160,300,160,'#cdd3dc',26)+Q(-165,-190,330,38,'#aab3c0',14)+C(0,-206,16,'#1d1f27')+[-60,0,60].map((x,i)=>at(x,Math.sin(t*4+i)*8,1,L('M0 -245Q-22 -275 0 -300Q22 -325 0 -350'))).join('');
// Dua lajur: KI = bujang, KA = kahwin
const KI=285,KA=778;
const label=()=>G('BUJANG',KI,475,{f:B,z:50,w:380})+G('KAHWIN + 1 ANAK',KA,475,{f:N,z:50,w:470});
const harga=(s,x,a,f=Y)=>G(s,x,985,{a,f,z:84,w:420,r:-3});
// Baki berjalan: penonton nampak duit susut setiap babak
const rm=v=>(v<0?'-':'')+'RM'+Math.abs(Math.round(v)).toLocaleString('en-US');
function kotak(x,v0,v1,a){const p=ease((t-start(a)-.15)/.7),v=v0+(v1-v0)*p,g=p>0&&p<1;return at(x,1165,1+(g?.05:0),`<rect x="-205" y="-66" width="410" height="132" rx="22" fill="#fff" ${K}/>`+T(0,-22,30,'BAKI','#6b6350')+T(0,42,66,rm(v),g||v<0?'#d93a2b':undefined))}
// Orang berdiri sementara menunggu barang keluar
const tunggu=(a,b)=>(on(a)?'':org(KI,900,.72,'think','down'))+(on(b)?'':keluarga('think',.7,KA,900));
const baki=(a0,a1,sa,b0,b1,sb)=>kotak(KI,a0,a1,sa)+kotak(KA,b0,b1,sb);
const keluarga=(m,s=.72,x=KA,y=1240)=>org(x-120,y,s,m,'down')+org(x+30,y,s*.94,m,'down',{top:'#d56bb0',tudung:'#d56bb0'})+bayi(x+160,y,s*.62,m=='happy'?'happy':'nangis');
const LUKIS=[
()=>label()+org(KI,1180,1.25,on(2)?'think':'happy',on(1)?'shrug':'down')+keluarga(on(2)?'sad':'happy',1.06,KA,1180)+(on(2)?at(505,640,pop(2),T(0,60,170,'?')):''),
()=>G('RM3,000',540,560,{f:'#a9dcb0',z:120})+G('- KWSP',270,740,{a:.35,f:R,z:58,w:360,r:-4})+G('- PERKESO',810,740,{a:.7,f:R,z:58,w:400,r:4})+(on(1)?at(540,760,pop(1),L('M0 -80V70M-38 32L0 72L38 32')):'')+G('RM2,650',540,940,{a:1.35,f:N,z:140})+G('Jom kira!',540,1150,{a:2,f:Y,z:80,r:-3}),
()=>label()+tunggu(1,2)+P('bilik',KI,880,1,{a:1})+(on(2)&&!on(3)?P('bilik',KA,880,1,{a:2})+at(KA,880,pop(2.5)*.9,PR.pangkah()):'')+P('rumah',KA,890,.95,{a:3})+harga('RM600',KI,1.6)+harga('RM900',KA,3.5)+baki(2650,2050,1.6,2650,1750,3.5),
()=>label()+tunggu(1,2)+P('pinggan',KI,880,1.1,{a:1})+P('periuk',KA,880,.95,{a:2})+harga('RM650',KI,1.5)+harga('RM800',KA,3.5)+baki(2050,1400,1.5,1750,950,3.5),
()=>label()+tunggu(1,2)+at(KI+Math.sin(t*20)*2,880,pop(1)*1.25,PR.motor())+at(KA+Math.sin(t*18)*2,880,pop(2)*1.05,PR.kereta())+harga('RM300',KI,1.55)+harga('RM400',KA,2.6)+(on(3)?G('dah habis bayar',KA,585,{a:3,f:W,z:42,w:420}):'')+baki(1400,1100,1.55,950,550,2.6),
()=>label()+tunggu(1,2)+P('fon',KI-75,880,.85,{a:1})+P('duit',KI+90,880,.62,{a:1.4})+P('bil',KA-(on(3)?105:0),880,1.05,{a:2})+(on(3)?at(KA+110,880,pop(3)*.68,man('sad','down',{top:'#b08be0'})):'')+harga('RM360',KI,1.6)+(on(3)?'':harga('RM250',KA,2.6))+(on(3)?G('Mak ayah: RM0',KA,985,{a:3,f:R,z:60,w:440,r:3}):'')+baki(1100,740,1.6,550,300,2.6),
()=>label()+P('botol',KA-105,880,.92,{a:.3})+P('lampin',KA+85,880,.95,{a:.65})+org(KI,880,.68,'happy',on(2)?'up':'down')+harga('RM0',KI,2.5,N)+harga('RM350',KA,1)+kotak(KI,740,740,0)+kotak(KA,300,-50,1),
()=>[[KI,'BUJANG',740,1,B,'#9db8ee'],[KA,'KAHWIN',-50,2,N,'#d3f2d6']].map(([x,n,v,a,f])=>on(a)?at(x,620,pop(a),Q(-215,-150,430,330,W,26)+Q(-215,-150,430,92,f,26)+T(0,-86,52,n,f==B?'#fff':undefined)+T(0,0,34,'BAKI','#6b6350')+T(0,108,112,rm(v),v<0?'#d93a2b':undefined)):'').join('')+org(KI,1240,.95,on(1)?'happy':'think',on(1)?'up':'down')+keluarga(on(2)?'sad':'think',.86,KA)+'',
()=>`<circle cx="540" cy="860" r="${400*pop(0)}" fill="#ffd84d"/>`+org(440,1180,1.15,'shock','head')+org(660,1180,1.08,on(1)?'happy':'shock',on(1)?'point':'down',{top:'#d56bb0',tudung:'#d56bb0'})+G('Gaji x 2',540,560,{a:1.5,f:N,z:120,r:-3}),
()=>P('taska',310,1240,1.05,{a:.2})+G('RM700 / bulan',540,560,{a:.5,f:R,z:104,r:-2})+(on(2)?at(730+Math.min(110,(t-start(2))*32),1240,1,bayi(0,0,.95)+L('M-120 -40H-160M-110 -90H-150'))+G('Langkah pertama!',690,740,{a:2.1,f:W,z:52,w:560,r:2}):org(700,1240,.86,'happy','down',{top:'#d56bb0',tudung:'#d56bb0'})+bayi(870,1240,.62))+(on(1)&&!on(2)?G('Pagi',330,735,{a:1,f:Y,z:64})+G('Petang',620,735,{a:1.5,f:B,z:64}):''),
()=>org(KI,1240,1.15,'happy',on(2)?'up':'down')+keluarga('happy',.95,KA)+G('TEAM|BUJANG',KI,590,{a:0,f:B,w:430,z:86,r:-4})+G('TEAM|KAHWIN',KA,590,{a:1,f:N,w:430,z:86,r:4})+(on(2)?G('Komen team kau!',540,1300,{a:2.5,f:Y,z:62}):'')];
