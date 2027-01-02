"""Transkrip rakaman yang dihantar pengguna: python3 dengar.py <slug> -> dengar.json (perkataan + masa)"""
import whisper,json,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/'+sys.argv[1])
r=whisper.load_model(sys.argv[2] if len(sys.argv)>2 else 'small').transcribe('suara.mp3',language='ms',fp16=False,word_timestamps=True)
json.dump([(w['word'].strip(),round(w['start'],3),round(w['end'],3)) for s in r['segments'] for w in s['words']],open('dengar.json','w'))
for s in r['segments']:print(f"{s['start']:.1f} {s['text']}")
