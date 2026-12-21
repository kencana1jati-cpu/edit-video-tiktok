exec(open('segs.py').read())
O,TOT=offsets()
Y='&H00C8EB&';W='&HD8D8D8&'
def adj(t):return t-0.09 if t>23.36 else t
def ts(t):t=max(t,0);return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def color(txt):
    out='';i=0
    while i<len(txt):
        if txt[i]=='[': j=txt.index(']',i); out+='{\\c'+Y+'\\fscx112\\fscy112}'+txt[i+1:j]+'{\\c'+W+'\\fscx100\\fscy100}'; i=j+1
        else: out+=txt[i]; i+=1
    return out
CAPS=[
(0.00,1.52,"Dari umur [13]"),(1.52,2.80,"pun dah boleh [hadkan]"),
(2.82,4.68,"Apakah pandangan awak"),(4.68,6.74,"tentang had umur [media sosial]"),(6.74,8.45,"dinaikkan pada [16 tahun]?"),
(8.70,10.32,"Bagi saya, dinaikkan"),(10.32,11.70,"kepada [16 tahun] itu"),(11.70,12.08,"[bagus]"),(12.08,12.85,"kalau boleh"),
(12.88,14.20,"start dari awal pun tak apa"),(14.36,15.42,"Dari umur"),(15.42,17.10,"[13] pun dah boleh [hadkan]"),
(17.50,18.52,"Bila dah umur [18]"),(18.52,20.15,"baru [sesuai] guna"),
(20.52,21.24,"Murid ni dia"),(21.24,22.26,"terlalu [terikut-ikut]"),(22.26,23.30,"dengan [trend] sekarang"),
(23.80,24.92,"Media sosial ni dah"),(24.92,26.84,"terlalu [sebati] dengan murid"),(26.96,28.52,"Sebab kita tengok sekarang"),
(28.52,29.70,"dengan [iklan-iklan]"),(29.72,31.10,"yang [tak bermanfaat]"),
(31.44,32.64,"Jadi bagi saya"),(32.64,34.20,"kita perlu [hadkan]"),(34.38,35.92,"[Ibu bapa] sendiri pun kena [hadkan]"),
(35.92,37.45,"penggunaan media sosial anak-anak"),(37.66,39.10,"Tak elok untuk [budak-budak]"),
]
E=[]
def ev(st,en,style,text,layer=0):E.append(f"Dialogue: {layer},{ts(st)},{ts(en)},{style},,0,0,0,,{text}")
POP=r"\fscx70\fscy70\t(0,110,\fscx110\fscy110)\t(110,190,\fscx100\fscy100)"
END0=TOT  # end card start
for st,en,t in CAPS:
    st,en=adj(st),min(adj(en),END0)
    ev(st,en,'Cap','{\\an5\\pos(540,1340)'+POP+'}'+color(t.upper()))
# progress bar (top)
ev(0,END0,'Bar','{\\an7\\pos(40,148)\\p1}m 0 0 l 1000 0 l 1000 10 l 0 10{\\p0}',5)
ev(0,END0,'BarFill','{\\an7\\pos(40,148)\\clip(40,140,40,170)\\t(0,%d,\\clip(40,140,1040,170))\\p1}m 0 0 l 1000 0 l 1000 10 l 0 10{\\p0}'%int(END0*1000),6)
# HOOK
SH=r"\t(0,40,\frz-4)\t(40,80,\frz3)\t(80,120,\frz-2)\t(120,160,\frz1)\t(160,200,\frz0)"
ev(0.0,2.80,'HookS','{\\an5\\pos(540,250)\\fad(80,120)}PATUT DIHADKAN DARI',2)
ev(0.10,2.80,'HookB','{\\an5\\pos(540,395)\\fad(0,120)\\fscx30\\fscy30\\t(0,160,\\fscx115\\fscy115)\\t(160,260,\\fscx100\\fscy100)'+SH+'}UMUR 13?!',2)
ev(0.9,2.80,'Tag','{\\an5\\pos(540,530)\\fad(200,120)}PANDANGAN SEORANG PENDIDIK',2)
# question title after sting
q=O['q']
ev(q+1.75,O['c1'],'Label','{\\an5\\pos(540,265)\\fad(200,150)}HAD UMUR 16 TAHUN?',2)
# chapters
def chapter(t0,t1,num,title,lab):
    ev(t0+0.05,t0+1.95,'ChapN','{\\an4\\pos(330,300)\\fad(0,150)\\fscx40\\fscy40\\t(0,180,\\fscx105\\fscy105)\\t(180,260,\\fscx100\\fscy100)}BAB %d'%num,3)
    ev(t0+0.15,t0+1.95,'ChapT','{\\an4\\pos(318,395)\\fad(0,150)\\fscx40\\fscy40\\t(0,200,\\fscx105\\fscy105)\\t(200,280,\\fscx100\\fscy100)}%s'%title,3)
    ev(t0+1.95,t1,'Label','{\\an5\\pos(540,265)\\fad(200,150)}%d · %s'%(num,lab),2)
c1,c2,c3=O['c1'],O['a1'],O['b1']
chapter(c1,c2,1,'PANDANGAN','PANDANGAN')
chapter(c2,c3,2,'KENAPA?','KENAPA PERLU DIHADKAN?')
chapter(c3,END0,3,'PENYELESAIAN','PENYELESAIAN')
# BAB1 age chips (appear when spoken)
CH=r"\fscx50\fscy50\t(0,140,\fscx110\fscy110)\t(140,220,\fscx100\fscy100)"
for x,st,a,b in [(190,15.42,'13 TAHUN','MULA HADKAN'),(540,10.54,'16 TAHUN','HAD UMUR'),(890,18.22,'18 TAHUN','BEBAS GUNA')]:
    ev(st,c2,'ChipA','{\\an5\\pos(%d,365)\\fad(0,200)%s}%s'%(x,CH,a),3)
    ev(st,c2,'ChipB','{\\an5\\pos(%d,425)\\fad(0,200)%s}%s'%(x,CH,b),3)
# BAB2 reasons (swap)
R=[(21.30,24.92,'SEBAB 1: TERIKUT TREND'),(24.92,28.52,'SEBAB 2: TERLALU SEBATI'),(28.60,31.44,'SEBAB 3: IKLAN TAK BERMANFAAT')]
for st,en,t in R:
    st=max(adj(st),c2+1.95);ev(st,adj(en),'Pill','{\\an5\\pos(540,370)\\fad(0,100)%s}%s'%(CH,t),3)
# BAB3 actions
for st,en,t in [(32.64,34.38,'HADKAN MEDIA SOSIAL'),(34.38,37.60,'PERANAN IBU BAPA'),(37.60,39.20,'LINDUNGI KANAK-KANAK')]:
    st=max(adj(st),c3+1.95);ev(st,min(adj(en),END0),'Pill','{\\an5\\pos(540,370)\\fad(0,100)%s}%s'%(CH,t),3)
# END CARD texts (logo overlay drawn by ffmpeg above)
T=END0;E2=T+4.5
ev(T+0.55,E2,'EndT','{\\an5\\pos(540,1120)\\fad(250,0)\\fscx60\\fscy60\\t(0,220,\\fscx106\\fscy106)\\t(220,320,\\fscx100\\fscy100)}TANGGUNGJAWAB',4)
ev(T+0.75,E2,'EndT','{\\an5\\pos(540,1225)\\fad(250,0)\\fscx60\\fscy60\\t(0,220,\\fscx106\\fscy106)\\t(220,320,\\fscx100\\fscy100)}KITA SEMUA',4)
ev(T+1.40,E2,'EndS','{\\an5\\pos(540,1345)\\fad(300,0)}Lindungi anak-anak kita di alam maya',4)
ev(T+1.90,E2,'Tag','{\\an5\\pos(540,1450)\\fad(300,0)}#InternetSelamat',4)
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat Black,74,&H00D8D8D8,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: Bar,Montserrat Black,10,&H90101010,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: BarFill,Montserrat Black,10,&H0000C8EB,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: HookS,Montserrat ExtraBold,66,&H00D8D8D8,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,18,0,5,40,40,0,1
Style: HookB,Montserrat Black,170,&H0000C8EB,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,10,6,5,40,40,0,1
Style: Tag,Montserrat ExtraBold,46,&H00101010,&H00FFFFFF,&H00D8D8D8,&H00000000,0,0,0,0,100,100,2,0,3,14,0,5,40,40,0,1
Style: Label,Montserrat Black,60,&H0000C8EB,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,20,0,5,40,40,0,1
Style: ChapN,Montserrat Black,56,&H00101010,&H00FFFFFF,&H0000C8EB,&H00000000,0,0,0,0,100,100,4,0,3,16,0,4,40,40,0,1
Style: ChapT,Montserrat Black,80,&H00D8D8D8,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,8,5,4,40,40,0,1
Style: ChipA,Montserrat Black,54,&H00101010,&H00FFFFFF,&H0000C8EB,&H00000000,0,0,0,0,100,100,1,0,3,12,0,5,10,10,0,1
Style: ChipB,Montserrat ExtraBold,38,&H00D8D8D8,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,10,0,5,10,10,0,1
Style: Pill,Montserrat Black,54,&H00101010,&H00FFFFFF,&H0000C8EB,&H00000000,0,0,0,0,100,100,1,0,3,16,0,5,40,40,0,1
Style: EndS,Montserrat ExtraBold,46,&H00D8D8D8,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,3,3,5,40,40,0,1
Style: EndT,Montserrat Black,100,&H00D8D8D8,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,4,0,1,6,5,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open('overlay.ass','w').write(hdr+'\n'.join(E)+'\n')
import json
pops=[adj(10.54),adj(15.42),adj(18.22)]+[max(adj(a),c2+1.95) for a,_,_ in R]+[max(adj(a),c3+1.95) for a in (32.64,34.38,37.60)]
json.dump({'whoosh':[O['q'],c1,c2,c3,TOT-0.25],'pop':pops,'end':TOT},open('sfx.json','w'))
print('total',TOT,'chapters',c1,c2,c3,'pops',[round(p,2) for p in pops])
