import av, json, hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
source=root.parents[1]/'录屏2026-12-06 22.59.19.mov'
out=root/'qa';out.mkdir(exist_ok=True)
c=av.open(str(source)); s=c.streams.video[0]
meta={'source':str(source),'duration':c.duration/1e6,'width':s.codec_context.width,'height':s.codec_context.height,'audio_streams':len(c.streams.audio),'samples':[]}
for t in range(0,414,10):
 c.seek(int(t/float(s.time_base)),stream=s,backward=True)
 for f in c.decode(s):
  if f.time is not None and f.time>=t:
   im=f.to_image();im.thumbnail((735,478));p=out/f'source-{t:03}.jpg';im.save(p,quality=88)
   meta['samples'].append({'target':t,'pts_time':f.time,'path':p.name});break
for j in range(0,len(meta['samples']),12):
 sheet=Image.new('RGB',(1470,4*510),'#f3f3ed');d=ImageDraw.Draw(sheet)
 for k,item in enumerate(meta['samples'][j:j+12]):
  x=(k%2)*735;y=(k//2)*340
  # compact overview; full evidence image retained separately
  im=Image.open(out/item['path']);im.thumbnail((490,319));x=(k%3)*490;y=(k//3)*350
  sheet.paste(im,(x,y+26));d.text((x+8,y+5),f"{item['target']}s (PTS {item['pts_time']:.3f})",fill='black')
 sheet.crop((0,0,1470,1400)).save(out/f'contact-{j//12+1}.jpg',quality=90)
(out/'source-metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in meta.items() if k!='samples'},ensure_ascii=False))
