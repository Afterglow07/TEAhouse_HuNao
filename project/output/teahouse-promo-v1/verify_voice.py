from pathlib import Path
import json,wave,numpy as np
from faster_whisper import WhisperModel
r=Path(__file__).resolve().parent
cache=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots'
modeldir=next(p for p in cache.iterdir() if (p/'model.bin').exists())
model=WhisperModel(str(modeldir),device='cpu',compute_type='int8',local_files_only=True,cpu_threads=6)
with wave.open(str(r/'audio/narration.wav'),'rb') as w: waveform=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)[::3]/32768
segments,info=model.transcribe(waveform,language='zh',beam_size=5,vad_filter=True,initial_prompt='胡闹茶楼，广东早茶，点心纸，知乎，一盅两件。')
items=[{'start':s.start,'end':s.end,'text':s.text} for s in segments]
(r/'qa/narration-asr.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(items,ensure_ascii=False))
