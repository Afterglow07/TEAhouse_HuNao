from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
p=root/'data/tea_research/prototype-brief.json'
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['currentImplementation']={
 'date':'2026-11-25','scope':'先制作时间要素，座位与停留方式暂缓',
 'scopeStatus':'用户明确',
 'team':{'members':2,'userTools':'用户自述有GPT会员','teammateTools':'用户自述队友没有GPT会员，可能使用免费国产模型'},
 'proposedRoles':{'user':'产品与视觉决定，和Codex协作开发及集成','teammate':'时间主题的知识策展、原文核对、测试与展示材料'},
 'rolesStatus':'助手建议，尚未由两名成员确认',
 'proposedFirstSlice':'白天改为夜里，3D立即变光，一条带出处的发现，一个可选经历入口和一次比较追问',
 'laterTimeOptions':['清早','近午','夜里']
}
tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
sources=d['cases'][0]['sources']
text='''胡闹茶楼 时间主题首轮内容交接
2026年11月25日

已确认范围
先做时间，座位和停留方式稍后制作。团队两人。

本轮建议目标
为“把早茶开到晚上”整理三条可展示的材料，形成一条主发现和两个可选探索方向。
主问题是饮茶一定要一大早吗。进一步查找不同时间段的具体经历，以及来源明确提到的变化或条件。

内容负责人建议任务
1 阅读下方现成候选，尽可能打开原回答核对上下文。打不开就记录全文未核，不补写。
2 从现有材料或进一步查阅中选择三条具体经历。每条记录原链接、支持该经历的原文段落、地点与年代、50字以内的概述、不能推广的范围。
3 给出一条80字以内的首屏发现，以及两条能由材料回答或明确有待验证的追问。
4 免费模型可辅助分类与压缩，最终内容逐项对照真实材料。原作者信息未知时留空。

交回格式
材料编号
原链接
支持的原文段落或接口摘要
50字以内经历概述
地点和年代及未知项
个人回忆或观点等性质
可以说明什么
不能据此说明什么
原文核验状态

现有候选
以下为接口摘要，尚不等同完整原文。精确时刻与当前营业状态不能从这些材料直接推断。
'''
for i,s in enumerate(sources,1):
 text+=f"\n候选{i}\n{s['url']}\n{s['returnedSummary']}\n状态 {s['status']}\n"
text+='''
交接验收
至少三条候选材料有上述完整字段，不能找到第三条时明确写缺口。首屏文案每个实质判断均能指向材料；不把过去经历写成当前店铺营业事实。
以上是建议分工，不要求队友购买会员或独自开发完整网页。
'''
(root/'output/时间主题首轮内容交接.txt').write_text(text,encoding='utf-8-sig')
m=root/'memory-pending/2026-11-25-知乎黑客松S3-早茶API调研.md'
latest=m.read_text(encoding='utf-8-sig')
entry='''

## 正式启动先做时间与两人团队
- 用户明确正式开始制作，先从时间要素开始，座位和停留方式稍后。当前实施范围覆盖原先三要素并行建议，其他要素保留为后续。
- 用户自述团队两人，自己有GPT会员，队友没有，可能只能使用免费国产模型。不据此推断队友技术能力或模型使用权限。
- 助手建议用户负责产品视觉判断并与Codex协作开发集成，队友负责时间主题知识策展、原文核对和体验测试。此分工尚未由两人确认。
- 已更新prototype-brief.json的currentImplementation，并整理output/时间主题首轮内容交接.txt，附现有两条时间材料摘要与明确的交回字段。首个小样建议白天切夜里、一条发现、一个可选经历入口和一次比较追问。
- 来源聊天01a21007-5143-7e80-8f2e-60b68c66a221，日期2026-11-25，范围《胡闹茶楼》第一阶段。Obsidian在可写范围之外，本记录暂存待同步。
'''
if '## 正式启动先做时间与两人团队' not in latest:m.write_text(latest+entry,encoding='utf-8')
print('Time scope recorded and content handoff prepared')
