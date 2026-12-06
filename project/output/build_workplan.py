from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '胡闹茶楼分工执行方案_zcs_rwn.docx'
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
sec.left_margin, sec.right_margin = Cm(2.1), Cm(2.1)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3']:
    s=doc.styles[name]
    s.font.name='Microsoft YaHei'
    s.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'微软雅黑')
    s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.space_after=Pt(5)
normal=doc.styles['Normal']
normal.font.size=Pt(10.5)
normal.paragraph_format.line_spacing=1.12
doc.styles['Title'].font.size=Pt(23)
doc.styles['Title'].paragraph_format.space_after=Pt(10)
doc.styles['Heading 1'].font.size=Pt(17)
doc.styles['Heading 1'].paragraph_format.space_after=Pt(9)
doc.styles['Heading 2'].font.size=Pt(11.5)
doc.styles['Heading 2'].paragraph_format.space_before=Pt(8)
doc.styles['Heading 2'].paragraph_format.space_after=Pt(4)
for name in ['Heading 1','Heading 2']:
    doc.styles[name].paragraph_format.keep_with_next=True
doc.core_properties.title='胡闹茶楼分工执行方案'
doc.core_properties.author='zcs 和 rwn'
doc.core_properties.subject='发现变化玩法的制作步骤与交付安排'

def para(text='',boldlead=None):
    p=doc.add_paragraph()
    if boldlead and text.startswith(boldlead):
        p.add_run(boldlead).bold=True
        p.add_run(text[len(boldlead):])
    else:p.add_run(text)
    return p

def table(headers,rows,widths):
    t=doc.add_table(rows=1, cols=len(headers))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    for c,text in zip(t.rows[0].cells,headers):c.text=text
    repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        cells=t.add_row().cells
        for c,text in zip(cells,row):c.text=str(text)
    for ri,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr()
        trpr.append(OxmlElement('w:cantSplit'))
        for ci,c in enumerate(row.cells):
            c.width=Cm(widths[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=c._tc.get_or_add_tcPr()
            borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge)
                for k,v in [('val','single'),('sz','4'),('color','D9D9D9')]:e.set(qn('w:'+k),v)
                borders.append(e)
            pr.append(borders)
            margins=OxmlElement('w:tcMar')
            for edge,val in [('top','85'),('bottom','85'),('left','110'),('right','110')]:
                e=OxmlElement('w:'+edge);e.set(qn('w:w'),val);e.set(qn('w:type'),'dxa');margins.append(e)
            pr.append(margins)
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2' if ri==0 else 'FFFFFF');pr.append(shade)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0)
                p.paragraph_format.line_spacing=1.08
                if ci==0:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.size=Pt(10)
                    if ri==0:run.bold=True
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    return t

def step(title,action,deliver):
    doc.add_heading(title,2)
    para(action)
    para('交付与验收：'+deliver,boldlead='交付与验收：')

doc.add_paragraph('胡闹茶楼分工执行方案','Title')
para('负责人 zcs 与 rwn　｜　2026年11月28日制定　｜　12月7日提交')
para('主玩法：进入3D茶楼，点开物件，拖动对照发现变化，再查看解释、来源并继续探索。本文按菜单、茶具、点心三组内容安排制作。')
doc.add_heading('负责人和工作边界',2)
table(['负责人','主要工作','投入安排'],[
    ['zcs','接续现有原型，负责交互、画面、AI接入、上线与整合；Codex协助代码和排错。','约24小时\n另留最多6小时'],
    ['rwn','负责资料核实、三组内容包、画面审校、真人试玩和产品说明初稿。','约24小时\n另留最多6小时'],
],[2,11.3,3.5])
para('本次包含：三组局部对照、菜单组一段完整操作、来源查看、AI追问和简单探索记录。',boldlead='本次包含：')
para('本次暂缓：整楼三时空、人物表演、自由聊天NPC、用户上传和复杂知识图谱。',boldlead='本次暂缓：')
doc.add_heading('共同时间节点',2)
table(['日期','必须完成的结果'],[
    ['11月29日','rwn交菜单内容包；zcs跑通交互小样并验证AI接口。'],
    ['12月1日','菜单组完整跑通，能从茶楼进入、操作、看解释和来源。'],
    ['12月3日','菜单、茶具、点心三组正式内容和画面全部接入。'],
    ['12月4日','完整网站上线；停止增加功能。'],
    ['12月5日','完成真人试玩、主要修复和产品说明初稿。'],
    ['12月6日','核对正式链接与材料并提交；给12月7日留出余地。'],
],[3.1,13.7])
para('工时为预算，不代表已验证工期。先做好菜单小样，再依据实际进度调整装饰效果和其他可选项。')

doc.add_page_break()
doc.add_heading('zcs 制作步骤',1)
step('1 跑通菜单小样  11月29日前',
     '① 确定茶楼中的菜单入口，不好直接选中时先放点击标记。② 打开详情页，放入两张临时图并做出拖动对照。③ 加入一个差异点、说明和返回按钮。④ 同时验证AI接口能实际调用。',
     '连续完成“点菜单 → 拖动 → 点差异 → 看说明 → 返回”。接口可用；临时图只验证功能。')
step('2 完成菜单体验  12月1日前',
     '① 接收rwn的菜单内容包，确定两边画面内容。② 根据真实参考制作对照图，统一视角、大小和布局。③ 标出一处变化，接入问题、说明和来源。④ 按资料还原一次简短点单操作，并给出结果。',
     '菜单组可以独立演示，不需要口头解释怎么玩；结束后能继续查看对应点心。')
step('3 扩展茶具与点心  12月3日前',
     '① 接收另外两组内容包。② 复用菜单详情页，替换对照图、差异点、说明和来源。③ 添加茶楼中的对应入口。④ 为各组安排一个相关物件入口，检查跳转。',
     '三组都能进入、比较、阅读、查来源和返回；茶具与点心先不新增复杂小游戏。')
step('4 接入追问与记录  12月4日前',
     '① 将各组审核过的材料分别接入AI。② 每组显示两个对应追问，点击后实际调用并附来源。③ 对资料不足和请求失败给出清楚提示。④ 保存看过的物件，支持再次打开。',
     '回答与当前物件及材料对应；请求失败时基础图文仍可阅读。此项可与前几步交错推进。')
step('5 部署与修复  12月4日至5日',
     '① 部署公网链接，用另一台设备检查加载。② 在手机上测试拖动、点击和关闭。③ 按rwn的试玩清单修复问题。④ 先解决打不开、点不到、不知道下一步做什么，再调整字号和装饰。',
     '别人拿到链接就能完成核心体验；蒸汽、音效和转场按剩余时间处理。')
step('6 演示与提交  12月6日',
     '① 完整走一遍正式网站。② 录制茶楼、对照、菜单操作和AI追问。③ 核对产品说明与实际功能。④ 检查正式链接和附件，完成提交并确认状态。',
     '正式链接、产品说明与演示一致；材料齐全并已提交。')

doc.add_page_break()
doc.add_heading('rwn 内容和测试步骤',1)
step('1 先交菜单内容包  11月29日前',
     '① 在已有早茶资料中查找点心单、印章、点单、记账、推车，再补充搜索。② 保存能看清细节的实物照片或可靠材料。③ 记录时期、地区或店铺。④ 选一处可解释的变化，判断能否还原一次操作。',
     '交第一份菜单内容包，不等三组全部完成；先找资料再写故事，印章材料不足就换题。')
step('2 查茶具与点心  12月1日前',
     '① 每组找到两种可比较的实际样子或做法。② 写清差别在哪里。③ 查找相关解释和知乎经历。④ 标明可核实事实与个人经验，判断差异能否用图片表现。',
     '每组至少一处清楚、有依据、能画出的变化；资料不足及时换题，不硬凑旧今对照。')
step('3 整理正式文案  12月2日前',
     '① 按下一页模板补齐三组内容。② 每组写一句点击问题、80—150字说明及两个追问。③ 每个追问附对应的回答依据。④ 菜单组写清操作顺序和每一步反馈。',
     '内容可直接接入网站；来源链接、相关原文和画面要求齐全。')
step('4 审核对照画面  12月3日前',
     '① 检查关键差异是否准确。② 核对文字、印章、器物等细节。③ 检查图片是否支持旁边的解释。④ 检查生成画面标注和来源对应关系。',
     '给出具体修改意见，例如“左侧单据缺少计价记录”，不只写“感觉不对”。')
step('5 找人试玩  12月5日',
     '① 找2—3位不了解项目的人，给链接并请其自行体验，先不教操作。② 记录第一处点击、停住或点错的位置。③ 看其是否发现变化，能否复述一个发现，是否主动查来源或继续探索。',
     '提交问题清单，写明位置、实际情况、是否影响继续玩；保留参与者原话。')
step('6 说明与材料核对  12月5日至6日',
     '① 核对提交页面实际字段。② 写清目标用户、玩法、AI与知乎的作用。③ 补充运行方式及来源说明。④ 交zcs核对技术内容，最后共同检查链接、文件和提交状态。',
     '产品说明与网站一致，提交字段和材料完整。')

doc.add_page_break()
doc.add_heading('交接模板和验收清单',1)
doc.add_heading('每组内容包',2)
para('菜单先交，茶具和点心陆续交。三组统一使用以下字段，避免反复补问。')
table(['字段','填写要求'],[
    ['对照对象','两边各是什么，分别对应哪个时期、地区或实际场景。'],
    ['变化位置','用户应注意哪个细节；说明变化的相关依据。'],
    ['画面要求','参考图、必须出现的细节，以及不能自行添加的内容。'],
    ['点击问题','一句自然、具体的问题，让用户愿意点开。'],
    ['简短说明','80—150字，先解释眼前的变化。'],
    ['追问和依据','两个追问；每个问题附相应材料和可回答的范围。'],
    ['来源','作者、标题、链接、相关原文；区分事实、个人经历与传说。'],
    ['菜单操作','仅菜单组：操作顺序、结果及每一步的反馈。'],
],[3.1,13.7])
doc.add_heading('协作规则',2)
for text in [
    '1. 每天结束前同步一次：完成什么、现在能看什么、下一步缺什么。',
    '2. rwn维护内容，zcs维护网站；所有问题进入同一张清单，写明负责人和处理状态。',
    '3. 不等全部素材齐备再开工；zcs先用临时图搭功能，rwn分组交内容。',
    '4. 12月4日后只修复、补内容和完善展示，不增加新功能。',
    '5. 时间紧先减装饰，保住对照可操作、解释有依据、链接可访问。',
]:para(text)
doc.add_heading('提交前共同验收',2)
para('逐项确认：三组流程完整；菜单操作反馈清楚；来源可打开；AI真实调用且有失败提示；新设备可访问；产品说明与演示对应正式版本；提交状态已确认。')
para('当前先做：zcs与Codex跑通菜单小样；rwn查清第一处有依据、能表现出来的点单变化。',boldlead='当前先做：')

# Simple page numbers help the four-page execution document stay navigable.
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=footer.add_run();run.font.size=Pt(9)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');run._r.addnext(field)
for tree in [doc.element, doc.styles.element]:
    for border in tree.xpath('.//w:pBdr'):
        border.getparent().remove(border)
doc.save(OUT)
print(OUT)
