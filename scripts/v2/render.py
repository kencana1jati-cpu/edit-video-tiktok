import subprocess,sys,json,math
exec(open('segs.py').read())
O,T=offsets();S=json.load(open('sfx.json'));TOT=T+END
OUT=sys.argv[1];PRESET=sys.argv[2] if len(sys.argv)>2 else 'slow'
V='../vid/video.bin'
args=['ffmpeg','-hide_banner','-nostdin','-v','warning','-stats','-y'];fc=[];vl=[];al=[]
def ev(x):return int(round(x/2))*2
def cropf(z,fx,fy,shake=False):
    w=ev(1080/z);h=ev(1920/z)
    x=min(max(ev(fx-w/2),0),1080-w);y=min(max(ev(fy-0.32*h),0),1920-h)
    if shake:
        return f"crop={w}:{h}:'min(max({x}+16*sin(t*70)*max(0,1-t/0.7),0),{1080-w})':'min(max({y}+12*cos(t*55)*max(0,1-t/0.7),0),{1920-h})'"
    return f"crop={w}:{h}:{x}:{y}"
POST="scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p10le"
idx=0
for i,(n,s,e,z,fx,fy,fxk) in enumerate(SEGS):
    d=e-s;args+=['-ss',str(s),'-t',f'{d:.3f}','-i',V];idx+=1
    fc.append(f'[{i}:a]aresample=48000,afade=t=in:d=0.01,afade=t=out:st={d-0.02:.3f}:d=0.02[a{i}]')
    if fxk in('punch','shake'):
        N=8;fc.append(f'[{i}:v]fps=30,split={N+1}'+''.join(f'[p{i}_{k}]' for k in range(N+1)))
        parts=[]
        for k in range(N):
            zz=z/(1+0.22*(1-k/N)**3) if False else z*(1+0.22*(1-k/N)**3)
            fc.append(f'[p{i}_{k}]trim=start_frame={k}:end_frame={k+1},setpts=PTS-STARTPTS,{cropf(zz,fx,fy)},{POST}[q{i}_{k}]');parts.append(f'[q{i}_{k}]')
        fc.append(f'[p{i}_{N}]trim=start_frame={N},setpts=PTS-STARTPTS,{cropf(z,fx,fy,fxk=="shake")},{POST}[q{i}_{N}]');parts.append(f'[q{i}_{N}]')
        fc.append(''.join(parts)+f'concat=n={N+1}:v=1:a=0[v{i}]')
    else:
        fc.append(f'[{i}:v]fps=30,{cropf(z,fx,fy)},{POST}[v{i}]')
n=len(SEGS)
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[vc][ac]')
q=O['q']
fc.append(f"[vc]eq=brightness=-0.10:saturation=0.85:enable='between(t,{q:.3f},{q+1.75:.3f})',"
          f"tpad=stop_mode=clone:stop_duration={END},gblur=sigma=30:enable='gte(t,{T:.3f})',"
          f"eq=brightness=-0.14:saturation=0.75:enable='gte(t,{T:.3f})'[vb]")
# overlays (HLG pre-encoded RGBA)
def ovin(raw,w,h,off):
    global idx
    args.extend(['-itsoffset',f'{off:.3f}','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-framerate','30','-i',raw]);idx+=1;return idx-1
cur='vb';k=0
for raw,w,h,off,x,y in [('sting.raw',1000,640,q,40,440)]+[('mascot.raw',380,380,t0,0,250) for t0 in (O['c1'],O['a1'],O['b1'])]+[('endlogo.raw',1040,560,T,20,480)]:
    j=ovin(raw,w,h,off)
    fc.append(f'[{j}:v]scale=out_color_matrix=bt2020:out_range=tv,format=yuva444p10le[o{k}]')
    fc.append(f'[{cur}][o{k}]overlay={x}:{y}:eof_action=pass:format=yuv420p10[m{k}]');cur=f'm{k}';k+=1
fc.append(f'[{cur}]ass=overlay.ass:fontsdir=../fonts,format=yuv420p10le[vo]')
# audio: voice + sfx
fc.append(f"[ac]apad=whole_dur={TOT:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[vox]")
sfx=[]
def add(expr,d,t,vol):
    sfx.append(f"aevalsrc='{expr}':s=48000:d={d},volume={vol},adelay={int(max(t,0)*1000)}:all=1")
add('sin(2*PI*(95-70*t)*t)*exp(-4*t)+0.3*(random(0)-0.5)*exp(-25*t)',0.9,0.0,0.9)   # boom on hook
for t in S['whoosh']:
    sfx.append(f"anoisesrc=color=pink:d=0.55:a=0.6:r=48000,bandpass=f=1800:w=2500,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.25,volume=0.5,adelay={int(max(t-0.25,0)*1000)}:all=1")
for t in S['pop']:add('sin(2*PI*(1500-9000*t)*t)*exp(-35*t)',0.12,t,0.22)
add('0.5*sin(2*PI*880*t)*exp(-2.5*t)+0.35*sin(2*PI*1318.5*t)*exp(-2.2*t)+0.25*sin(2*PI*1760*t)*exp(-3*t)',1.8,T+0.4,0.22)
for m,sx in enumerate(sfx):fc.append(sx+f'[s{m}]')
fc.append('[vox]'+''.join(f'[s{m}]' for m in range(len(sfx)))+f'amix=inputs={len(sfx)+1}:normalize=0:duration=first,alimiter=limit=0.89,atrim=0:{TOT:.3f}[ao]')
x265='colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:aq-mode=3:log-level=error'
cmd=args+['-filter_complex',';'.join(fc),'-map','[vo]','-map','[ao]','-t',f'{TOT:.3f}',
 '-c:v','libx265','-preset',PRESET,'-crf','18','-pix_fmt','yuv420p10le','-profile:v','main10','-x265-params',x265,
 '-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv','-tag:v','hvc1',
 '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT]
print('total',TOT)
subprocess.run(cmd,check=True)
