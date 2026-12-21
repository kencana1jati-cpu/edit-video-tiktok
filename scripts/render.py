import subprocess,sys
exec(open('segs.py').read())
OUT=sys.argv[1]; PRESET=sys.argv[2] if len(sys.argv)>2 else 'slow'
V='../vid/video.bin'
args=['ffmpeg','-hide_banner','-v','warning','-stats','-y'];fc=[];t=0
def ev(x):return int(round(x/2))*2
for i,(s,e,z,fx,fy) in enumerate(SEGS):
    d=e-s
    args+=['-ss',str(s),'-t',f'{d:.3f}','-i',V]
    w=ev(1080/z);h=ev(1920/z)
    x=min(max(ev(fx-w/2),0),1080-w); y=min(max(ev(fy-0.32*h),0),1920-h)
    fc.append(f'[{i}:v]crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p10le[v{i}]')
    fc.append(f'[{i}:a]aresample=48000,afade=t=in:d=0.015,afade=t=out:st={d-0.025:.3f}:d=0.025[a{i}]')
    t+=d
n=len(SEGS);T=t;TOT=T+END
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[vc][ac]')
# end card: freeze last frame, blur + darken
fc.append(f"[vc]tpad=stop_mode=clone:stop_duration={END},gblur=sigma=30:enable='gte(t,{T:.3f})',"
          f"eq=brightness=-0.12:saturation=0.8:enable='gte(t,{T:.3f})',"
          f"ass=overlay.ass:fontsdir=../fonts[vo]")
# sfx: whoosh at start & end card, soft chime on end card
fc.append(f"anoisesrc=color=pink:d=0.6:a=0.5:r=48000,highpass=f=400,lowpass=f=5000,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.25,volume=0.35,asplit=2[w1][w2]")
fc.append(f"[w2]adelay={int((T-0.35)*1000)}[w2d]")
fc.append(f"sine=f=880:d=1.6:r=48000,afade=t=out:st=0.05:d=1.5,volume=0.12[c1];sine=f=1318.5:d=1.4:r=48000,afade=t=out:st=0.05:d=1.3,volume=0.08,adelay=120[c2];[c1][c2]amix=2:normalize=0,adelay={int((T+0.25)*1000)}[ch]")
fc.append(f"[ac]apad=whole_dur={TOT:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[vox]")
fc.append(f"[vox][w1][w2d][ch]amix=inputs=4:normalize=0:duration=first,atrim=0:{TOT:.3f}[ao]")
x265='colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:hdr10=0:repeat-headers=1:aq-mode=3'
cmd=args+['-filter_complex',';'.join(fc),'-map','[vo]','-map','[ao]','-t',f'{TOT:.3f}',
  '-c:v','libx265','-preset',PRESET,'-crf','18','-pix_fmt','yuv420p10le','-profile:v','main10','-x265-params',x265,
  '-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv','-tag:v','hvc1',
  '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT]
print('timeline',T,'total',TOT)
subprocess.run(cmd,check=True)
