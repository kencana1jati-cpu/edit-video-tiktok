Y='&H00C8EB&'   # yellow (BGR)
W='&HD8D8D8&'   # HDR-friendly white (~85%)
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
def hl(txt):  # {word} -> yellow
    return txt.replace('{','{\\c'+Y+'}').replace('}','{\\c'+W+'}') if False else txt
def color(txt):
    out='';i=0
    while i<len(txt):
        if txt[i]=='[': j=txt.index(']',i); out+='{\\c'+Y+'}'+txt[i+1:j]+'{\\c'+W+'}'; i=j+1
        else: out+=txt[i]; i+=1
    return out
CAPS=[
(0.00,1.88,"Apakah pandangan awak"),
(1.88,3.92,"tentang had umur [media sosial]"),
(3.92,5.70,"dinaikkan pada [16 tahun]?"),
(6.02,7.68,"Bagi saya, dinaikkan"),
(7.68,9.12,"kepada [16 tahun] itu"),
(9.12,9.64,"[bagus] dah,"),
(9.64,10.46,"tapi kalau boleh"),
(10.46,11.98,"start dari awal pun tak apa"),
(11.98,13.58,"Kira-kira dari umur"),
(13.58,15.56,"[13 tahun] pun dah boleh [hadkan]"),
(15.56,16.84,"Bila dah umur [18]"),
(16.84,18.56,"baru sesuailah guna"),
(18.56,20.18,"sebab kita tengok sekarang"),
(20.18,22.60,"dengan [iklan-iklan]"),
(22.60,24.62,"yang [tak bermanfaat]"),
(24.70,26.52,"Murid ni dia terlalu..."),
(27.70,29.50,"terlalu [terikut-ikut]"),
(29.50,30.70,"dengan [trend] sekarang"),
(30.90,32.36,"Media sosial ni dah"),
(32.36,34.28,"terlalu [sebati] dengan murid"),
(34.40,35.78,"Jadi bagi saya, kita perlu"),
(35.78,37.94,"[hadkan]"),
(38.10,39.62,"[Ibu bapa] sendiri pun kena [hadkan]"),
(39.62,41.24,"penggunaan media sosial anak-anak"),
(41.34,42.70,"Tak elok untuk [budak-budak]"),
]
E=[]
def ev(st,en,style,text,layer=0):E.append(f"Dialogue: {layer},{ts(st)},{ts(en)},{style},,0,0,0,,{text}")
POP=r"\fscx70\fscy70\t(0,120,\fscx108\fscy108)\t(120,200,\fscx100\fscy100)"
for st,en,t in CAPS:
    ev(st,en,'Cap','{\\an5\\pos(540,1340)'+POP+'}'+color(t.upper()))
# --- hook
ev(0.0,5.70,'HookS','{\\an5\\pos(540,250)\\fad(150,200)}HAD UMUR MEDIA SOSIAL',1)
ev(0.25,5.70,'HookB','{\\an5\\pos(540,385)\\fad(0,200)\\frz-3\\fscx40\\fscy40\\t(0,180,\\fscx112\\fscy112)\\t(180,280,\\fscx100\\fscy100)}16 TAHUN?',1)
ev(1.2,5.70,'Tag','{\\an5\\pos(540,510)\\fad(250,200)}SETUJU ATAU TIDAK?',1)
# --- age ladder (appears as mentioned)
for y,st,txt in [(250,13.58,'13 TAHUN  ·  MULA HADKAN'),(345,7.90,'16 TAHUN  ·  HAD UMUR'),(440,16.56,'18 TAHUN  ·  BOLEH GUNA')]:
    ev(st,24.62,'Pill','{\\an5\\pos(540,%d)\\fad(0,250)\\fscx60\\fscy60\\t(0,150,\\fscx105\\fscy105)\\t(150,230,\\fscx100\\fscy100)}%s'%(y,txt),1)
# --- section labels
ev(24.70,34.30,'Label','{\\an5\\pos(540,260)\\fad(200,150)}KENAPA PERLU DIHADKAN?',1)
ev(34.30,41.25,'Label','{\\an5\\pos(540,260)\\fad(150,200)}APA PERLU DIBUAT?',1)
ev(38.10,41.25,'Pill','{\\an5\\pos(540,365)\\fad(150,200)}PERANAN IBU BAPA',1)
# --- end card (42.73 - 46.73)
T=42.73;END=46.73
ev(T+0.15,END,'EndS','{\\an5\\pos(540,700)\\fad(300,0)}KEMPEN',2)
ev(T+0.25,END,'EndB','{\\an5\\pos(540,840)\\fscx50\\fscy50\\t(0,250,\\fscx106\\fscy106)\\t(250,350,\\fscx100\\fscy100)}INTERNET',2)
ev(T+0.40,END,'EndB','{\\an5\\pos(540,1000)\\fscx50\\fscy50\\t(0,250,\\fscx106\\fscy106)\\t(250,350,\\fscx100\\fscy100)}SELAMAT',2)
ev(T+1.10,END,'EndT','{\\an5\\pos(540,1200)\\fad(300,0)\\fscx80\\fscy80\\t(0,300,\\fscx100\\fscy100)}TANGGUNGJAWAB',2)
ev(T+1.30,END,'EndT','{\\an5\\pos(540,1295)\\fad(300,0)\\fscx80\\fscy80\\t(0,300,\\fscx100\\fscy100)}SEMUA',2)
ev(T+2.00,END,'Tag','{\\an5\\pos(540,1440)\\fad(300,0)}#InternetSelamat',2)
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat Black,74,&H00D8D8D8,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: HookS,Montserrat ExtraBold,70,&H00D8D8D8,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,18,0,5,40,40,0,1
Style: HookB,Montserrat Black,150,&H0000C8EB,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1
Style: Tag,Montserrat ExtraBold,50,&H00101010,&H00FFFFFF,&H00D8D8D8,&H00000000,0,0,0,0,100,100,2,0,3,14,0,5,40,40,0,1
Style: Pill,Montserrat ExtraBold,54,&H00101010,&H00FFFFFF,&H0000C8EB,&H00000000,0,0,0,0,100,100,1,0,3,16,0,5,40,40,0,1
Style: Label,Montserrat Black,64,&H0000C8EB,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,20,0,5,40,40,0,1
Style: EndS,Montserrat ExtraBold,56,&H00D8D8D8,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,14,0,1,0,0,5,40,40,0,1
Style: EndB,Montserrat Black,170,&H0000C8EB,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,6,6,5,20,20,0,1
Style: EndLine,Montserrat Black,10,&H00D8D8D8,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: EndT,Montserrat Black,92,&H00D8D8D8,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,4,0,1,4,4,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open('overlay.ass','w').write(hdr+'\n'.join(E)+'\n')
