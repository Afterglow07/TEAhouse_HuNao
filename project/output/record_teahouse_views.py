from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
p=root/'data/tea_research/prototype-brief.json';d=json.loads(p.read_text(encoding='utf-8-sig'))
d['visualWorkflow']['turnaround']={
 'requestedByUser':True,
 'type':'正视图、右侧视图、俯视图三张独立AI建模参考',
 'folder':'output/visual-concepts/三视图v1',
 'files':['茶楼正视图.png','茶楼右侧视图.png','茶楼俯视图.png'],
 'status':'已生成待用户审阅，俯视图已修正柜体投影。家具细节、位置与尺寸仍需建模时统一校准；非实测工程图，未生成3D网格。'
}
tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
m=root/'memory-pending/2026-11-25-知乎黑客松S3-早茶API调研.md';latest=m.read_text(encoding='utf-8-sig')
entry='''

## 茶楼三视图参考交付
- 用户要求为上一轮茶楼概念图生成三视图。内置图像生成基于原图制作正视、右侧视和俯视三张独立参考，项目路径output/visual-concepts/三视图v1。俯视图曾保留不合理的茶柜正面，已重新生成顶面投影修正版。
- 当前是AI生成的建模参考，多个视角的家具位置、数量细节与尺寸仍需统一校准，不可声称同一网格精确正交渲染或工程图。未调用Hi3D，未生成网格，用户尚未验收三视图。
- 来源聊天01a21007-5143-7e80-8f2e-60b68c66a221，延续2026-11-25茶楼视觉工作，用户环境更新为2026-11-26。范围本项目模型参考，记录暂存待同步Obsidian。
'''
if '## 茶楼三视图参考交付' not in latest:m.write_text(latest+entry,encoding='utf-8')
print('Three separate reference views saved')
