import json,subprocess,concurrent.futures
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=Path(__file__).resolve().parent;src=r.parents[1]/'录屏2026-12-06 22.59.19.mov'
ff=next((r/'tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
for p in ['clips','graphics','composited']: (r/p).mkdir(exist_ok=True)
# target seconds, original source range(s), crop x/y/w/h, chapter, screen caption
full=(0,180,2940,1654);scene=(1000,600,1920,1080);menu=(400,220,2500,1406)
shots=[
 [1,0,3,[(49,52)],scene,'初到茶楼','第一次来广东饮早茶。'],
 [2,3,6,[(78,81)],scene,'初到茶楼','今天，体验一下本地人的生活。'],
 [3,6,8,[(109.5,111.5)],full,'初到茶楼','先从点单开始。'],
 [4,8,11,[(111,114)],menu,'点单困难症','这笼，来一份！'],
 [5,11,14,[(119.5,122.5)],menu,'点单困难症','那个，也要！'],
 [6,14,17,[(154,157)],full,'点单困难症','等等，推车来了？'],
 [7,17,20,[(198,201)],full,'点单困难症','直接拿？点心纸又怎么填？'],
 [8,20,22,[(200,200.2)],full,'点单困难症','第一次饮早茶，CPU已经烧了。'],
 [9,22,25,[(51,54)],scene,'把茶楼搬进游戏','别慌，我把茶楼搬进了游戏里。'],
 [10,25,29,[(121,123),(138.5,140.5)],full,'三桌 · 三种点法','第一桌，翻菜单，选好就上桌。'],
 [11,29,33,[(177,183)],full,'三桌 · 三种点法','第二桌，等推车，挑喜欢的。'],
 [12,33,37,[(198,201),(209.5,214.5)],full,'三桌 · 三种点法','第三桌，填份数，再交单。'],
 [13,37,40,[(213.5,216.5)],scene,'点单成功','三种点法，这次终于会了！'],
 [14,40,43,[(128,131)],full,'不只是吃','一笼点心，原来有这么多讲究。'],
 [15,43,46,[(82,85)],scene,'不只是吃','老茶楼的窗，又有什么来头？'],
 [16,46,49,[(300,303)],full,'知乎寻源','不知道？上知乎找找。'],
 [17,49,52,[(358,361)],full,'茶客接力','还想聊？留给下一位茶客。'],
 [18,52,55,[(400,403)],scene,'一盅两件','一盅两件里，原来都是故事。'],
 [19,55,57,[],full,'','胡闹茶楼。'],
 [20,57,60,[],full,'','一盅两件，慢慢发现。'],
]
font=lambda n,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
kai=lambda n:ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',n)
def center(d,y,text,f,fill,stroke=0):
 box=d.textbbox((0,0),text,font=f);x=(1920-box[2]+box[0])/2;d.text((x,y),text,font=f,fill=fill,stroke_width=stroke,stroke_fill=(18,24,19,230))
for shot in shots:
 i,start,end,ranges,crop,chapter,caption=shot
 im=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(im)
 if chapter:
  d.rounded_rectangle((64,50,440,110),radius=12,fill=(24,57,43,255));d.text((86,60),f'{chapter}',font=font(28,True),fill='#eee4c9')
  d.text((1685,63),'胡闹茶楼',font=kai(32),fill='#fff2d8',stroke_width=1,stroke_fill='#243e32')
  # A small bottom scrim protects readability without hiding the game.
  scrim=Image.new('RGBA',(1920,180));sd=ImageDraw.Draw(scrim)
  for y in range(180):sd.line((0,y,1920,y),fill=(12,22,17,int(y/179*175)))
  im.alpha_composite(scrim,(0,900));d=ImageDraw.Draw(im)
 if i==1:
  d.text((86,650),'第一次饮早茶',font=kai(100),fill='#fff0cf',stroke_width=2,stroke_fill='#223b2e')
  d.text((92,772),'我居然连点单都不会？',font=font(49,True),fill='#fff4db',stroke_width=2,stroke_fill='#223b2e')
 if i==8:
  d.rounded_rectangle((380,300,1540,750),radius=26,fill=(20,42,32,238),outline='#e1ca90',width=3)
  center(d,357,'点单？拿取？填份数？',font(54,True),'#f2e4bc')
  center(d,477,'CPU  暂停营业',font(76,True),'#ffe296')
  center(d,615,'第一次饮早茶的我：……',font(34),'#e2d6b7')
 if i in (10,11,12):
  name={10:'01  翻菜单',11:'02  等推车',12:'03  填点心纸'}[i]
  d.rounded_rectangle((70,139,430,210),radius=10,fill=(243,234,210,235));d.text((92,151),name,font=font(34,True),fill='#244637')
 if i==13:d.text((90,730),'点单成功！',font=font(76,True),fill='#f7e3a8',stroke_width=2,stroke_fill='#274635')
 if i==17:d.text((90,805),'让好奇，接着发生。',font=kai(60),fill='#f9edce',stroke_width=2,stroke_fill='#254233')
 im.save(r/'graphics'/f'decor-{i:02}.png')
 if chapter:center(d,965,caption,font(44,True),'#fff9e9',2)
 im.save(r/'graphics'/f'overlay-{i:02}.png')
# End title card uses actual recorded scenery, not invented game content.
bg=Image.open(r/'qa/source-080.jpg').convert('RGB').crop((260,145,735,412)).resize((1920,1080)).filter(ImageFilter.GaussianBlur(5)).convert('RGBA')
bg.alpha_composite(Image.new('RGBA',bg.size,(12,30,23,185)));d=ImageDraw.Draw(bg)
d.rectangle((75,64,1845,1016),outline='#ad9a6c',width=2)
center(d,210,'胡闹茶楼',kai(170),'#f5e7c7')
center(d,445,'一盅两件，慢慢发现。',kai(73),'#e8d7ae')
center(d,590,'一座可以走进去的广式早茶文化体验空间',font(35),'#d7d7bb')
d.rounded_rectangle((587,730,1333,840),radius=15,fill='#e9d9ac')
center(d,752,'现在，轮到你来点单了。',font(44,True),'#234333')
center(d,922,'HU NAO  ·  TEAHOUSE',font(23),'#a9b899')
bg.convert('RGB').save(r/'graphics/end-card.png')
(r/'timeline.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
(r/'edit-prompt.txt').write_text('制作《胡闹茶楼》第一人称轻喜剧宣传片。受众兼顾黑客松评委与普通玩家；60秒、1920×1080、30fps。使用本目录timeline.json列出的原录屏真实范围及裁切；原件只读。前8秒缓慢进入茶楼，8—22秒点单困惑并在20秒停顿；22—40秒用三种真实点法和上桌反馈构成递进；40—52秒知识、知乎检索与茶客提问；52—60秒收束邀请。使用audio/narration-plan.json中的已落地旁白，字幕与当前句对应；音乐五段安排参考用户截图，以明亮拨弦、木质打击和柔和笛声为合成配乐方向，旁白优先。原录屏无音轨，后加声音不称现场录音。不增加未实现的NPC、自由AI问答或固定十二褶知识断言。不使用参考片视频或音乐。保留干净视频、透明字幕图层、独立旁白和配乐，生成分轨草稿及成片；验证小样、完整解码、画面、字幕、时长、音频峰值和声画对应。仔细思考并核对后执行。',encoding='utf8')
def run(cmd,log):
 p=subprocess.run([str(ff),'-hide_banner','-loglevel','error','-y']+cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace'))
def build(shot):
 i,start,end,ranges,crop,chapter,caption=shot;dur=end-start;clean=r/'clips'/f'clip-{i:02}.mp4';comp=r/'composited'/f'shot-{i:02}.mp4'
 if not clean.exists():
  if not ranges:
   run(['-loop','1','-i',str(r/'graphics/end-card.png'),'-t',str(dur),'-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',str(clean)],i)
  elif i==8:
   run(['-ss',str(ranges[0][0]),'-i',str(src),'-t',str(dur),'-vf',f'crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},scale=1920:1080,fps=30,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',str(clean)],i)
  else:
   inputs=[];filters=[];total=sum(b-a for a,b in ranges);speed=total/dur
   for k,(a,b) in enumerate(ranges):
    inputs+=['-ss',str(a),'-t',str(b-a),'-i',str(src)]
    filters.append(f'[{k}:v]setpts=(PTS-STARTPTS)/{speed},crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{k}]')
   filters.append(''.join(f'[v{k}]' for k in range(len(ranges)))+f'concat=n={len(ranges)}:v=1:a=0[v]')
   run(inputs+['-filter_complex',';'.join(filters),'-map','[v]','-t',str(dur),'-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',str(clean)],i)
 if True:
  run(['-i',str(clean),'-loop','1','-i',str(r/'graphics'/f'overlay-{i:02}.png'),'-filter_complex','[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-t',str(dur),'-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',str(comp)],i)
 print('rendered',i,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(build,shots))
 (r/'concat.txt').write_text('\n'.join("file '"+str((r/'composited'/f'shot-{s[0]:02}.mp4')).replace('\\','/')+"'" for s in shots),encoding='utf8')
 run(['-f','concat','-safe','0','-i',str(r/'concat.txt'),'-c','copy',str(r/'picture-60s.mp4')],0)
