const L2=()=>label2('SPM','DEGREE');
const topi=(x,y,s)=>at(x,y,s,F('M-120 -30L0 -80L120 -30L0 20Z','#1d1f27')+L('M100 -28V35')+C(100,42,9,Y));
const spm=(m,arm='down',s=.95,y=900,x=KI)=>org(x,y,s,m,arm)+at(x,y-385*s,s,F('M-78 -5Q-70 -80 0 -80Q70 -80 78 -5Z',Y)+Q(-92,-14,184,22,Y,10));
const deg=(m,arm='down',s=.95,y=900,x=KA,tp=true)=>org(x,y,s,m,arm,{top:'#3fa45b'})+(tp?topi(x,y-410*s,s):'');
const S=(a,b,sa,c,d,sb)=>kotak(KI,a,b,sa,'SIMPANAN')+kotak(KA,c,d,sb,'SIMPANAN');
// garis umur 18 -> 38
const umur=(u0,u1,a=0)=>{const u=u0+(u1-u0)*ease((t-start(a))/1.2),x=v=>190+(v-18)/20*700;return L('M190 345H890')+[18,22,25,30,38].map(v=>C(x(v),345,13,u>=v-.01?Y:W)).join('')+at(x(u),345,1,Q(-46,-34,92,68,R,18)+T(0,16,46,Math.round(u),'#fff'))};
const teka=x=>at(x,1150,1,Q(-215,-66,430,132,W,22)+T(0,-22,30,'SIMPANAN UMUR 30','#6b6350')+T(0,42,66,t<.9||on(2)?'RM ? ? ?':'RM'+(10+Math.floor((t*17+x)%89))+',000'));
const LUKIS=[
()=>L2()+spm(on(2)?'think':'happy',on(1)?'up':'down',1.05,1040)+deg(on(2)?'think':'happy',on(1)?'down':'down',1.05,1040)+teka(KI)+teka(KA)+(on(2)?at(531,800,pop(2),T(0,60,180,'?')):''),
()=>spm('happy','down',.95,1180)+deg('happy','down',.95,1180)+P('tabung',531,1180,.62,{a:1})+G('15% gaji',540,560,{a:1,f:Y,z:140})+G('sama-sama simpan',540,365,{a:1.4,f:N,z:60}),
()=>umur(18,22,2)+L2()+spm(on(2)?'happy':'think',on(2)?'up':'down',.8)+deg(on(3)?'sad':'think',on(3)?'head':'down',.8,900,KA,false)+(on(3)?'':P('buku',KA+165,905,.45))+(on(3)?harga('PTPTN',KA,3.1,R):'')+harga('RM1,800',KI,1.5)+S(0,13000,2.5,0,-26000,3.5),
()=>umur(22,22)+L2()+spm(on(3)?'happy':'think',on(3)?'shrug':'down',.8)+deg(on(1)?'shock':'happy',on(1)?'down':'up',.8)+harga('RM2,400',KA,1.5)+harga('RM2,200',KI,2.6)+(on(3)?G('Beza RM200!',531,800,{a:3,f:R,z:72,r:-4}):'')+S(13000,13000,0,-26000,-26000,0),
()=>umur(22,25)+L2()+spm('happy','up',.8,960)+deg(on(2)?'sad':'think',on(2)?'shrug':'down',.8,960)+S(13000,25000,1.3,-26000,-13000,2.3),
()=>umur(25,30)+L2()+spm('think','down',.8)+deg('happy',on(1)?'up':'down',.8)+harga('RM3,800',KA,1,N)+harga('RM2,500',KI,2.3)+S(25000,47000,2.3,-13000,21000,1),
()=>[[KI,'SPM',47000,2,B],[KA,'DEGREE',21000,1,N]].map(([x,n,v,a,f])=>at(x,620,1,Q(-220,-150,440,330,W,26)+Q(-220,-150,440,92,f,26)+T(0,-86,52,n,f==B?'#fff':undefined)+T(0,0,34,'SIMPANAN','#6b6350')+T(0,106,74,on(a)?rm(v*ease((t-start(a))/.9)):'RM ?'))).join('')+spm(on(2)?'happy':'think',on(2)?'up':'down',.95,1240)+deg(on(2)?'shock':'think',on(2)?'head':'down',.95,1240)+(on(3)?G('SPM MENANG!',531,378,{a:3,f:Y,z:76,r:-2}):''),
()=>`<circle cx="540" cy="860" r="${410*pop(0)}" fill="#ffd84d"/>`+spm(on(2)?'shock':'think',on(2)?'head':'down',1,1160,370)+deg(on(1)?'happy':'think',on(1)?'up':'down',1,1160,710)+G('RM4,700',765,560,{a:1.4,f:N,z:86,w:380,r:3})+G('RM2,800',305,560,{a:2.4,f:W,z:86,w:380,r:-3}),
()=>umur(30,38)+L2()+spm(on(1)?'think':'shock',on(1)?'shrug':'down',.9,1040)+deg(on(2)?'think':'happy',on(2)?'shrug':'up',.9,1040)+(on(0.6)?at(KA,1170,pop(.6),Q(-215,-60,430,120,N,22)+T(0,18,54,'POTONG!')):'')+(on(1)?G('20 tahun!',KI,1170,{a:1,f:R,z:70}):'')+(on(2)?G('kerja ikut bidang?',531,965,{a:2.2,f:W,z:54,r:-2}):''),
()=>spm('happy',on(1)?'up':'down',1,1200)+deg('happy',on(1)?'up':'down',1,1200)+G('TERUS|KERJA',KI,590,{a:0,f:B,w:430,z:86,r:-4})+G('SAMBUNG|BELAJAR',KA,590,{a:1.3,f:N,w:430,z:80,r:4})+(on(2)?G('Gaji pertama kau?',540,1290,{a:2.2,f:Y,z:62}):'')];
