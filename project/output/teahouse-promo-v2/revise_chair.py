import sys,json,wave,subprocess,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;old=r.with_name('teahouse-promo-v1')
ff=next((old/'tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
text='老茶楼的椅子，又有什么来头？'
sys.path.insert(0,r'D:\ai项目\Qwen3-TTS')
from qwen_local import LocalTTS
voicefile=r/'audio/voice-15.wav';tts=LocalTTS()
if not voicefile.exists():
 try:tts.generate('clone',text,reference=old/'audio/voice-reference.wav',ref_text='第一次来广东饮早茶。今天，体验一下本地人的生活。',seed=20261206,max_tokens=450,output=voicefile)
 finally:tts.release()
def command(args):subprocess.run([str(ff),'-hide_banner','-loglevel','error','-y']+args,check=True)
sr=48000
def read(path):
 with wave.open(str(path),'rb') as w:
  rate=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768
 if rate!=sr:a=np.interp(np.arange(round(len(a)*sr/rate))*rate/sr,np.arange(len(a)),a)
 return a
def write(path,a):
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.rint(np.clip(a,-1,32767/32768)*32768).astype('<i2').tobytes())
a=read(voicefile);active=np.flatnonzero(abs(a)>.008)
if len(active):a=a[max(0,active[0]-1920):min(len(a),active[-1]+4800)]
tempo=1
if len(a)/sr>2.65:
 tempo=len(a)/sr/2.65;fitted=r/'audio/fitted-15.wav';command(['-i',str(voicefile),'-af',f'atempo={tempo:.7f}','-ar',str(sr),str(fitted)]);a=read(fitted)
a*=min(2.8,.105/max(np.sqrt(np.mean(a*a)),1e-6));a*=min(1,.72/max(abs(a)));fade=min(480,len(a)//5);a[:fade]*=np.linspace(0,1,fade);a[-fade:]*=np.linspace(1,0,fade)
start=round(43.15*sr);count=min(len(a),round(45.92*sr)-start);a=a[:count];write(r/'audio/placed-15.wav',a)
oldvoice=read(old/'audio/narration.wav');voice=oldvoice.copy();lo=43*sr;hi=46*sr;voice[lo:hi]=0;voice[start:start+count]=a
write(r/'audio/narration.wav',voice)
oldmix=read(old/'audio/mix.wav');mix=oldmix.copy();mix[lo:hi]=oldmix[lo:hi]-oldvoice[lo:hi]+voice[lo:hi]
write(r/'audio/mix.wav',mix)
im=Image.open(old/'graphics/decor-15.png').convert('RGBA');draw=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',44);box=draw.textbbox((0,0),text,font=font);draw.text(((1920-box[2]+box[0])/2,965),text,font=font,fill='#fff9e9',stroke_width=2,stroke_fill=(18,24,19,230));im.save(r/'graphics/overlay-15.png')
shot=r/'shot-15.mp4'
command(['-i',str(old/'clips/clip-15.mp4'),'-loop','1','-i',str(r/'graphics/overlay-15.png'),'-filter_complex','[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-t','3','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',str(shot)])
concat=r/'concat.txt';concat.write_text('\n'.join("file '"+str(shot if i==15 else old/'composited'/f'shot-{i:02}.mp4').replace('\\','/')+"'" for i in range(1,21)),encoding='utf8')
command(['-f','concat','-safe','0','-i',str(concat),'-i',str(r/'audio/mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t','60','-movflags','+faststart',str(r/'胡闹茶楼_60秒宣传片_v2_椅子修正版.mp4')])
subs=(old/'subtitles.srt').read_text(encoding='utf8').replace('老茶楼的窗，又有什么来头？',text);(r/'subtitles.srt').write_text(subs,encoding='utf8')
timeline=json.loads((old/'timeline.json').read_text(encoding='utf8'));timeline[14][-1]=text;(r/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding='utf8')
draftold=old/'jianying-draft-ready/胡闹茶楼-60秒-POV宣传片-v1';draftnew=r/'jianying-draft/胡闹茶楼-60秒-椅子修正版-v2';draftnew.mkdir(parents=True,exist_ok=True)
data=json.loads((draftold/'draft_content.json').read_text(encoding='utf8'))
for mat in data['materials'].get('texts',[]):
 if '老茶楼的窗' in mat.get('content',''):
  content=json.loads(mat['content']);content['text']=content['text'].replace('老茶楼的窗','老茶楼的椅子')
  for style in content.get('styles',[]):
   if 'range' in style:style['range']=[0,len(content['text'])]
  mat['content']=json.dumps(content,ensure_ascii=False)
for mat in data['materials'].get('audios',[]):
 if Path(mat.get('path','')).name=='placed-15.wav':mat['path']=str(r/'audio/placed-15.wav');mat['duration']=round(count/sr*1e6)
for track in data['tracks']:
 for seg in track['segments']:
  if track['type']=='audio' and seg['target_timerange']['start']==43150000:
   duration=int(count/sr*1e6)//1000*1000;seg['target_timerange']['duration']=duration;seg['source_timerange']['duration']=duration
(draftnew/'draft_content.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
meta=json.loads((draftold/'draft_meta_info.json').read_text(encoding='utf8'));meta.update(draft_name=draftnew.name,draft_fold_path=str(draftnew),draft_root_path=str(draftnew.parent));(draftnew/'draft_meta_info.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
report={'changed_window':[43,46],'replacement_text':text,'voice_duration':count/sr,'voice_atempo':tempo,'outside_window_voice_identical':bool(np.array_equal(oldvoice[:lo],voice[:lo]) and np.array_equal(oldvoice[hi:],voice[hi:])),'outside_window_mix_identical':bool(np.array_equal(oldmix[:lo],mix[:lo]) and np.array_equal(oldmix[hi:],mix[hi:])),'other_19_video_segments':'Referenced original composited files directly; stream copied.'}
(r/'qa/revision-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False))
