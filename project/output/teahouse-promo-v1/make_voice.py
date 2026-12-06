import sys,json
from pathlib import Path
sys.path.insert(0,r'D:\ai项目\Qwen3-TTS')
from qwen_local import LocalTTS
r=Path(__file__).resolve().parent
lines=[
('01',0,3,'第一次来广东饮早茶。'),('02',3,6,'今天，体验一下本地人的生活。'),
('04',8,11,'这笼，来一份！'),('05',11,14,'那个，也要！'),
('06',14,17,'等等，推车来了？'),('07',17,20,'直接拿？点心纸又怎么填？'),
('09',22,25,'别慌，我把茶楼搬进了游戏里。'),
('10',25,29,'第一桌，翻菜单，选好就上桌。'),
('11',29,33,'第二桌，等推车，挑喜欢的。'),
('12',33,37,'第三桌，填份数，再交单。'),
('13',37,40,'三种点法，这次终于会了！'),
('14',40,43,'一笼点心，原来有这么多讲究。'),
('15',43,46,'老茶楼的窗，又有什么来头？'),
('16',46,49,'不知道？上知乎找找。'),
('17',49,52,'还想聊？留给下一位茶客。'),
('18',52,55,'一盅两件里，原来都是故事。'),
('19',55,57,'胡闹茶楼。'),('20',57,60,'一盅两件，慢慢发现。')]
(r/'audio'/'narration-plan.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf8')
tts=LocalTTS();ref=r/'audio'/'voice-reference.wav';reftext='第一次来广东饮早茶。今天，体验一下本地人的生活。'
try:
 if not ref.exists():tts.generate('design',reftext,instruct='年轻成年中国女性，明亮清晰的中音，亲切自然，像朋友分享第一次玩游戏的经历，轻松带笑意，略有俏皮感，标准普通话，语速轻快但吐字清楚，不要播音腔，不要耳语，不要拖长句尾。',seed=20261206,max_tokens=650,output=ref)
 for ident,start,end,text in lines:
  path=r/'audio'/f'voice-{ident}.wav'
  if not path.exists():tts.generate('clone',text,reference=ref,ref_text=reftext,seed=20261206,max_tokens=450,output=path)
finally:tts.release()
