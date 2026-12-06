import av,json,wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
r=Path(__file__).resolve().parent;old=r.with_name('teahouse-promo-v1');p=r/'胡闹茶楼_60秒宣传片_v2_椅子修正版.mp4'
c=av.open(str(p));duration=c.duration/1e6;count=0;shown=False
for f in c.decode(video=0):
 count+=1
 if not shown and f.time>=44.2:f.to_image().save(r/'qa/chair-frame.jpg',quality=93);shown=True
c=av.open(str(p));samples=sum(f.samples for f in c.decode(audio=0))
def pcm(p):
 with wave.open(str(p),'rb') as w:return np.frombuffer(w.readframes(w.getnframes()),'<i2')
a=pcm(old/'audio/mix.wav');b=pcm(r/'audio/mix.wav');outside=bool(np.array_equal(a[:43*48000],b[:43*48000]) and np.array_equal(a[46*48000:],b[46*48000:]))
cache=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots';modeldir=next(p for p in cache.iterdir() if (p/'model.bin').exists())
model=WhisperModel(str(modeldir),device='cpu',compute_type='int8',local_files_only=True,cpu_threads=6)
audio=pcm(r/'audio/placed-15.wav').astype(np.float32)[::3]/32768
segments,info=model.transcribe(audio,language='zh',beam_size=5,initial_prompt='老茶楼的椅子，又有什么来头？');transcript=''.join(s.text for s in segments)
draft=json.loads(next((r/'jianying-draft').glob('*/draft_content.json')).read_text(encoding='utf8'))
texts=[json.loads(m['content'])['text'] for m in draft['materials']['texts']]
report={'duration':duration,'frames_decoded':count,'audio_samples_decoded':samples,'pcm_mix_identical_outside_43_46':outside,'new_line_asr':transcript,'new_line_in_draft':any('椅子' in t for t in texts),'old_line_in_draft':any('老茶楼的窗' in t for t in texts),'visual_check':'chair-frame.jpg requires actual viewing','subjective_listening':False}
(r/'qa/final-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False))
assert duration==60 and count==1800 and outside
