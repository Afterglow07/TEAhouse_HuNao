import av
from pathlib import Path
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parent;c=av.open(str(r.parents[1]/'录屏2026-12-06 22.59.19.mov'));s=c.streams.video[0]
times=list(range(112,143,2))+list(range(174,191,2))+list(range(198,219,2))
for j in range(0,len(times),12):
 sh=Image.new('RGB',(1470,1400),'#f3f3ed');d=ImageDraw.Draw(sh)
 for k,t in enumerate(times[j:j+12]):
  c.seek(int(t/float(s.time_base)),stream=s,backward=True)
  for f in c.decode(s):
   if f.time>=t:
    im=f.to_image();im.thumbnail((490,319));sh.paste(im,((k%3)*490,(k//3)*350+26));d.text(((k%3)*490+8,(k//3)*350+4),str(t)+'s',fill='black');break
 sh.save(r/'qa'/f'detail-{j//12+1}.jpg',quality=90)
