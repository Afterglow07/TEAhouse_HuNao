import json,wave,subprocess,math
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parent;sr=48000;n=sr*60
ff=next((r/'tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
def read(p):
 with wave.open(str(p),'rb') as w:
  rate=w.getframerate();channels=w.getnchannels();a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768
  a=a.reshape(-1,channels).mean(axis=1)
 if rate!=sr:a=np.interp(np.arange(round(len(a)*sr/rate))*rate/sr,np.arange(len(a)),a)
 return a
def write(p,a):
 with wave.open(str(p),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-.999,.999)*32767).astype('<i2').tobytes())
voice=np.zeros(n);plan=json.loads((r/'audio/narration-plan.json').read_text(encoding='utf8'));report=[]
for ident,start,end,text in plan:
 p=r/'audio'/f'voice-{ident}.wav';a=read(p)
 active=np.flatnonzero(np.abs(a)>.008)
 if len(active):a=a[max(0,active[0]-int(.04*sr)):min(len(a),active[-1]+int(.10*sr))]
 allowed=end-start-.35;tempo=1
 if len(a)/sr>allowed:
  tempo=(len(a)/sr)/allowed
  fitted=r/'audio'/f'fitted-{ident}.wav'
  subprocess.run([str(ff),'-hide_banner','-loglevel','error','-y','-i',str(p),'-af',f'atempo={tempo:.5f}','-ar',str(sr),str(fitted)],check=True)
  a=read(fitted)
 rms=np.sqrt(np.mean(a*a));a*=min(2.8,.105/max(rms,1e-6));a*=min(1,.72/max(abs(a)))
 fade=min(480,len(a)//5);a[:fade]*=np.linspace(0,1,fade);a[-fade:]*=np.linspace(1,0,fade)
 pos=int((start+.15)*sr);count=min(len(a),int((end-.08)*sr)-pos);voice[pos:pos+count]+=a[:count]
 write(r/'audio'/f'placed-{ident}.wav',a[:count])
 report.append({'id':ident,'text':text,'start':start+.15,'end':(pos+count)/sr,'atempo':tempo,'duration':count/sr})
write(r/'audio/narration.wav',voice)
rng=np.random.default_rng(20261206);music=np.zeros(n);sfx=np.zeros(n)
def add(dest,t,a,gain):
 pos=round(t*sr);length=min(len(a),len(dest)-pos)
 if length>0:dest[pos:pos+length]+=a[:length]*gain
def pluck(freq,dur=1.7):
 t=np.arange(int(sr*dur))/sr
 a=sum((1/k**1.65)*np.sin(2*np.pi*freq*k*t)*np.exp(-t*(2.6+k*.55)) for k in range(1,9))
 a*=np.minimum(1,t/.004);return a
def flute(freq,dur=1.5):
 t=np.arange(int(sr*dur))/sr;phase=2*np.pi*freq*t+0.018*np.sin(2*np.pi*5*t)
 env=np.minimum(1,t/.12)*np.minimum(1,(dur-t)/.25)
 return (.82*np.sin(phase)+.12*np.sin(phase*2)+.04*np.sin(phase*3))*env
def wood():
 t=np.arange(int(.14*sr))/sr
 return (np.sin(2*np.pi*930*t)+.5*np.sin(2*np.pi*1510*t))*np.exp(-t*48)
def ceramic():
 t=np.arange(int(.65*sr))/sr
 return sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in [(1830,12),(2760,18),(4150,25)])*.3
notes=[60,64,67,69,67,64,62,64,67,72,69,67,64,62,60,67]
freq=lambda midi:440*2**((midi-69)/12)
for section,a,b,step,gain in [('opening',0,8,1.25,.035),('comic',8,20,.625,.030),('showcase',22,40,.4166667,.035),('knowledge',40,52,.8333333,.027),('ending',52,60,1.25,.028)]:
 for j,t in enumerate(np.arange(a,b,step)):
  add(music,t,pluck(freq(notes[j%len(notes)]+12)),gain)
  if section in ('comic','showcase') and j%2==0:add(music,t+.02,wood(),.020)
  if section=='showcase' and j%4==0:add(music,t,pluck(freq(48+(7 if j%8 else 0))),.035)
for t,m in [(1.2,76),(4.0,79),(41,76),(45,79),(53,76),(55,74),(57,72)]:add(music,t,flute(freq(m)),.016)
for t in [1,6.4,8.4,11.5,25.7,28.2,30.7,32.1,34.7,36.3,40.2,43.2,46.2]:add(sfx,t,ceramic(),.035)
# Comic interruption is an authored effect, not field-recorded game audio.
t=np.arange(int(.20*sr))/sr;add(sfx,20.0,np.sin(2*np.pi*(450*t-550*t*t))*np.exp(-t*13),.055)
music[int(19.8*sr):int(22*sr)]*=.08
music[:sr]*=np.linspace(0,1,sr);music[-int(2*sr):]*=np.linspace(1,0,int(2*sr))
# Duck the instruments around every spoken line with smooth 80ms ramps.
duck=np.ones(n)
for item in report:
 a=max(0,round((item['start']-.08)*sr));b=min(n,round((item['end']+.10)*sr));duck[a:b]=.55
music*=duck*3.0
write(r/'audio/music.wav',music);write(r/'audio/sfx.wav',sfx)
mix=voice+music+sfx;mix*=min(1,.89/max(abs(mix)))
write(r/'audio/mix.wav',mix)
reportdata={'sample_rate':sr,'seconds':60,'peak_dbfs':20*math.log10(max(abs(mix))),'voice_rms_dbfs':20*math.log10(np.sqrt(np.mean(voice**2))),'music_rms_dbfs':20*math.log10(np.sqrt(np.mean(music**2))),'voices':report,'music_source':'Original local numerical synthesis: major-pentatonic plucked harmonics, airy flute-like sine harmonics, wood percussion; not a sampled guzheng recording.','sfx_source':'Original synthesized ceramic/wood/comic cues; source video has no audio.'}
(r/'audio/mix-report.json').write_text(json.dumps(reportdata,ensure_ascii=False,indent=2),encoding='utf8')
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(r/'subtitles.srt').write_text('\n\n'.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{text}' for j,(_,a,b,text) in enumerate(plan)),encoding='utf8')
print(json.dumps({k:v for k,v in reportdata.items() if k!='voices'},ensure_ascii=False))
