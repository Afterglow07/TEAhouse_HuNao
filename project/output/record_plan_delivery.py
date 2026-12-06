from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
p=root/'data/tea_research/prototype-brief.json'
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['status']='详细策划与实施方案v1已交付待用户审阅，尚未开始3D与网页制作'
d['detailedPlan']={
 'date':'2026-11-25',
 'document':'output/胡闹茶楼策划与实施方案v1.docx',
 'status':'助手编制的建议工作稿，用户尚未逐项确认',
 'recommendedP0':['真实3D茶楼','时段座位停留三项条件及18种组合','带出处与适用范围的发现','AI检索解释及追问','异常回退与本地保存'],
 'firstMilestone':'粗模茶楼切换夜间，接入一条有出处的发现和一次追问',
 'unconfirmed':['团队人数与投入','最终美术样式','模型服务选择','费用上限','具体性能和体验测试结果']
}
tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
m=root/'memory-pending/2026-11-25-知乎黑客松S3-早茶API调研.md'
latest=m.read_text(encoding='utf-8-sig')
entry='''

## 详细策划与实施方案交付
- 用户明确要求详细策划案和实施方案。交付可编辑Word文件 output/胡闹茶楼策划与实施方案v1.docx，含产品定位、三轮探索脚本、条件变化、来源审核、3D资产、程序架构、接口、工作包、排期、验收和展示脚本。
- 文档中的桌面网页、三个条件18种状态、技术组合、50至80人时、初始性能预算及日期排期均为助手建议，不升级为用户已确认决定或已经实测的结果。
- 已有1279条回答摘要的口径保留，源页面核验仍有缺口。首个开发建议为夜茶主线的粗模完整小样。尚未生成实际3D模型或实施网页。
- 来源聊天01a21007-5143-7e80-8f2e-60b68c66a221，日期2026-11-25，范围《胡闹茶楼》，状态方案交付待审阅。Obsidian库在当前可写范围之外，本记录暂存待同步。
'''
if '## 详细策划与实施方案交付' not in latest:m.write_text(latest+entry,encoding='utf-8')
print('Project brief and pending memory updated')
