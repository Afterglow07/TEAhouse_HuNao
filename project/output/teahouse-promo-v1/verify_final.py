import av,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
r=Path(__file__).resolve().parent;p=r/'胡闹茶楼_60秒宣传片_v1.mp4'
c=av.open(str(p));s=c.streams.video[0];count=0;dark=[];samples=[]
targets=[1,4,7,9,12,15,18,21,23,26,28,30,32,34,36,38,41,44,47,50,53,56,59]
last=None
for f in c.decode(s):
 count+=1
 if targets and f.time>=targets[0]:
  t=targets.pop(0);im=f.to_image();im.save(r/'qa'/f'final-{t:02}.jpg',quality=90);samples.append((f.time,im.copy()))
 if count%30==0:
  a=np.array(f.to_image().resize((160,90)));mean=float(a.mean())
  if mean<3:dark.append(f.time)
 last=f.time
for j in range(0,len(samples),8):
 sh=Image.new('RGB',(1280,4*390),'#f3f3eb');d=ImageDraw.Draw(sh)
 for k,(t,im) in enumerate(samples[j:j+8]):
  im.thumbnail((640,360));x=k%2*640;y=k//2*390;sh.paste(im,(x,y+25));d.text((x+8,y+4),f'{t:.2f}s',fill='black')
 sh.save(r/'qa'/f'final-sheet-{j//8+1}.jpg',quality=90)
audio_frames=0;c=av.open(str(p));a=c.streams.audio[0]
for f in c.decode(a):audio_frames+=f.samples
report={'file':str(p),'bytes':p.stat().st_size,'duration':c.duration/1e6,'video_frames_decoded':count,'last_video_pts':last,'width':s.codec_context.width,'height':s.codec_context.height,'audio_codec':a.codec_context.name,'audio_rate':a.codec_context.sample_rate,'audio_samples_decoded':audio_frames,'black_sample_times':dark,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'visual_review':'Contact sheets require actual visual inspection; decode alone is not viewing.','audio_review':'ASR transcript checked; subjective listening not completed by assistant.'}
(r/'qa/final-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False))
