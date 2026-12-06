from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
p=root/'data/tea_research/prototype-brief.json'
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['status']='三层知识探索方案已获用户确认，策划案v1.1已据此更新；网页与3D尚待制作'
d['knowledgeExploration']={
 'status':'用户明确确认',
 'sourceChat':'01a21007-5143-7e80-8f2e-60b68c66a221',
 'date':'2026-11-25',
 'layers':['改造后默认出现一条具体且有出处的发现','物件承载可选的真实经历，轻提示并按需展开','追问比较不同经验或成立条件，突出相应场景位置'],
 'defaultDepth':'每次改造一条发现和两条可选探索方向，深入至少看见另一种经历或一个成立条件',
 'experience':'无强制长文和答题，随时退出深入内容并继续改造',
 'save':['改过的规矩','遇见的经历及来源','未解决的问题'],
 'boundaries':['资料不足时明确标注，不补写观点','人物物件上的讲述注明根据真实回答整理','场景演绎不等于来源事实或因果证明']
}
d['detailedPlan']['document']='output/胡闹茶楼策划与实施方案v1.1.docx'
d['detailedPlan']['status']='三层知识探索已确认并纳入v1.1，其他尚未确认项保持原状态'
d['detailedPlan']['firstMilestone']='粗模夜间切换、一条具体发现、一个可选物件经历入口、一次有场景定位和材料比较的追问'
tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
m=root/'memory-pending/2026-11-25-知乎黑客松S3-早茶API调研.md'
latest=m.read_text(encoding='utf-8-sig')
entry='''

## 用户确认三层知识探索为制作基准
- 用户对上一轮三层知识探索方案明确表示“以这个为准”。确认范围包括改造后默认一条具体发现、物件承载可选经历、追问比较不同经验与成立条件，并保持随时退出和继续改造。
- 每次改造一条发现与两条可选探索方向，深入后至少另一种经历或一个成立条件。保存茶楼时保留改造、已遇见经历及未解决问题。资料不足不编造观点，虚构人物物件明确是对来源的整理或演绎。
- 已同步更新策划案 output/胡闹茶楼策划与实施方案v1.1.docx、功能范围、知识流程、保存结构和验收项。v1保留为历史版本。技术选型、团队、美术、费用与性能结果仍未确认，不能将本次确认扩张为全部细节获批。
- 日期2026-11-25，来源聊天01a21007-5143-7e80-8f2e-60b68c66a221，状态用户已确认，范围《胡闹茶楼》。Obsidian在可写范围之外，记录暂存待同步。
'''
if '## 用户确认三层知识探索为制作基准' not in latest:m.write_text(latest+entry,encoding='utf-8')
print('Confirmed baseline recorded')
