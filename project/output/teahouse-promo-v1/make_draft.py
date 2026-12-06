import sys,json,time,uuid
from pathlib import Path
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r/'tools'))
import pyJianYingDraft as d
root=r/'jianying-draft-ready';root.mkdir(exist_ok=True)
name='胡闹茶楼-60秒-POV宣传片-v1'
folder=d.DraftFolder(str(root))
if (root/name).exists():
 script=d.ScriptFile(1920,1080,30,True);script.save_path=str(root/name/'draft_content.json')
else:script=folder.create_draft(name,1920,1080,fps=30)
video,graphic,caption,voice,music,sfx=script.append_tracks([
 d.TrackSpec(d.TrackType.video,'实机画面'),d.TrackSpec(d.TrackType.video,'标题与图形'),
 d.TrackSpec(d.TrackType.text,'可编辑字幕'),d.TrackSpec(d.TrackType.audio,'中文旁白'),
 d.TrackSpec(d.TrackType.audio,'原创合成配乐'),d.TrackSpec(d.TrackType.audio,'后加提示音')])
shots=json.loads((r/'timeline.json').read_text(encoding='utf8'))
for i,a,b,source,crop,chapter,text in shots:
 tr=d.trange_seconds(a,duration=b-a)
 script.add_segment(d.VideoSegment(str(r/'clips'/f'clip-{i:02}.mp4'),tr,volume=0),video)
 script.add_segment(d.VideoSegment(str(r/'graphics'/f'decor-{i:02}.png'),tr),graphic)
 if chapter:
  seg=d.TextSegment(text,tr,style=d.TextStyle(size=8.5,bold=True,color=(1,.976,.914),align=1),border=d.TextBorder(width=.035),clip_settings=d.ClipSettings(transform_y=-.81))
  script.add_segment(seg,caption)
report=json.loads((r/'audio/mix-report.json').read_text(encoding='utf8'))
for item in report['voices']:
 material=d.AudioMaterial(str(r/'audio'/f"placed-{item['id']}.wav"))
 duration=min(item['duration'],material.duration/1000000)
 script.add_segment(d.AudioSegment(material,d.trange_seconds(item['start'],duration=duration)),voice)
script.add_segment(d.AudioSegment(str(r/'audio/music.wav'),d.trange_seconds(0,duration=60)),music)
script.add_segment(d.AudioSegment(str(r/'audio/sfx.wav'),d.trange_seconds(0,duration=60)),sfx)
script.save()
path=root/name;meta=json.loads((path/'draft_meta_info.json').read_text(encoding='utf8'))
meta.update(draft_name=name,draft_id=str(uuid.uuid4()).upper(),draft_fold_path=str(path),draft_root_path=str(root),tm_duration=60000000,tm_draft_create=int(time.time()*1e6),tm_draft_modified=int(time.time()*1e6))
(path/'draft_meta_info.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print(str(path))
