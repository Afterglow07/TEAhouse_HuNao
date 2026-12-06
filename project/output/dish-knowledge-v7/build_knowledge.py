from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2];SRC=Path(__file__).parent/'sources'
def source(file,index,kind=''):
 d=json.loads((SRC/(file+'.json')).read_text(encoding='utf-8'))['Data']['Items'][index]
 return {'title':d.get('Title') or {'har-gow-answers':'大家觉得虾饺怎么样？','lo-mai-gai-answers':'糯米鸡里为什么没有鸡？','spare-ribs-answers':'早茶为什么凤爪配花生而排骨配芋头？'}[file], 'url':d['Url'],'author':d.get('AuthorName',''),'kind':kind or ('知乎专栏' if '/p/' in d['Url'] else '知乎回答'),'evidence':'回答摘要' if 'Summary' in d else '搜索返回内容片段','record':file+'.json'}
entries=[
('har-gow','虾饺为什么总被拿来评价一家茶楼？','从一笼点心，看见手艺的评价标准。','这组回答把虾饺视为广式早茶的代表，也把薄皮、韧性、虾肉口感列为评价线索。另一则食客经历还比较了薄皮、调味与不同店铺的出品：文化印象和个人口味并不总是同一个标准。','皮薄，就一定更好吗？','继续读时，可以把皮的薄厚、韧性与馅料口感分开看：哪些是答主的偏好，哪些是你下次吃虾饺时想亲自比较的？', [('har-gow-answers',0,''),('har-gow-answers',2,'')]),
('siu-mai','“干蒸”和“烧卖”，到底是不是两道菜？','同一类点心，名字会随地方改变。','问题下有答主解释：广式“干蒸”也是干蒸烧卖的简称，黄色薄皮、顶部敞开，是人们常见的外观。另一篇文章还比较了各地馅料，让这个名字从地方习惯变成可以对照的问题。','为什么不能简单说“南方都放糯米”？','不同回答提到两广、江南等地做法的差别。可以沿着馅料与地方称呼继续读，留意“南方”这个范围是否说得太大。', [('siu-mai',2,'知乎专栏'),('siu-mai',0,'知乎回答')]),
('char-siu-bao','叉烧包为什么要“开口笑”？','外形也能成为人们辨认味道的线索。','这篇回答从思乡和学做叉烧包的经历说起，把顶部裂开的“笑口”当作熟悉的点心特征。它讲的是个人的制作经验与家乡记忆。','这个开口，是捏出来还是蒸出来？','答主把开口与面团发酵、收口和入笼蒸制联系起来。可以沿着这些步骤继续读，比较配方与操作如何共同影响外观。', [('char-siu-bao',0,'')]),
('cheung-fun','都是肠粉，为什么还分“布拉”和“抽屉”？','一道日常点心，也藏着工具与手势的差别。','地道风物描述的布拉肠工序，是把米浆摊在布上，加馅蒸制后再揭布卷起；抽屉式则用另一种承托与蒸制工具。工具和手势，也成为人们谈论肠粉的一部分。','工具改变之后，口感和制作节奏怎样变化？','可以对照布上蒸制、揭布卷起与抽屉式蒸制的描述，再看食客如何谈薄厚与口感。文章讨论肠粉工艺，不代表模型里的鲜虾肠粉对应某家店的固定配方。', [('cheung-fun',0,''),('cheung-fun',1,'')]),
('spare-ribs','排骨旁边的芋头，也值得专门聊吗？','从主角之外的配菜，重新看一道点心。','这条知乎问题把排骨与芋头的搭配单独提了出来。它提醒我们：理解点心时，还可以问配菜、调味与吃法，知识不只来自点心的名字。','熟悉的搭配，怎样从经验变成解释？','当前回答摘要较短，只能作为讨论入口。带着“口感如何互补、有没有其他配菜”的问题读原文，比直接把固定搭配写成唯一规则更合适。', [('spare-ribs-answers',0,'知乎问题讨论')]),
('lo-mai-gai','糯米鸡里，真的会没有鸡吗？','同一个名字，可以指向不同地方的食物。','这个问题下的回答区分了广东与武汉的糯米鸡：荷叶包裹的蒸制点心，与另一种油炸小吃，不应仅凭同名就当成同一道食物。','地方版本，为什么会改变我们对名字的理解？','继续读时，可以比较包裹方式、烹调方式与馅料。场景里是荷叶糯米鸡；回答中涉及的其他版本是延伸知识，不是桌上模型的配方说明。', [('lo-mai-gai-answers',1,''),('lo-mai-gai-answers',0,'')]),
('turnip-cake','萝卜糕，为什么也能让人想到过年？','茶楼里的点心，也可能是家里的年味。','答主从广州家庭过年蒸萝卜糕的记忆说起，联系到“糕”与“高”的吉祥寓意。一碟点心，也可以成为讲述家人、节日与做饭经历的起点。','同一道糕，在家和在茶楼有什么不同？','可以继续读材料准备与蒸糕过程，比较整块糕的制作与切片煎香的上桌形式。个人家庭记忆不等于每个家庭都采用同一种做法。', [('turnip-cake',0,''),('turnip-cake',1,'')]),
('egg-tart','港式、葡式、酥皮、牛油皮，怎么分？','“蛋挞”两个字下面，还有不同的分类线索。','郑小塔从自己的蛋挞经历写起，讨论不同地方的蛋挞与做法。读这类故事时，可以先把挞皮、蛋液与表面烘烤状态分开观察。','为什么不能把所有蛋挞写成一条起源故事？','文章包含传播与起源的叙述，其中有以“据说”引出的故事。可以把亲历、制作描述与历史说法分开读，再寻找其他材料互相核对。', [('egg-tart',0,''),('egg-tart',1,'')]),
('spring-roll','春卷的“酥脆”，只取决于炸多久吗？','从一种熟悉的炸物，看见外皮处理的差别。','这篇早茶文章的春卷一节提到包馅后挂脆浆的做法。它提供了一种制作线索：看起来相近的春卷，外皮处理也可能不同。','“广式春卷”会不会也有不同做法？','可以从文章的春卷段落继续读，比较挂浆、外皮和馅料。该链接是综合早茶文章，春卷是其中一节，不把它包装成专门的春卷历史研究。', [('spring-roll-targeted',0,'知乎专栏·春卷段落')]),
('ham-sui-gok','咸水“角”，和水“饺”是一回事吗？','一道点心的名字，还连着方言里的声音。','答主讲述了在茶楼把“咸水角”听成“咸水饺”的经历，并比较普通话与粤语里的字音。另一篇回答则从吃过的点心写到糯米外皮与咸馅。','听懂一个名字，会怎样改变认识食物的方式？','可以同时看方言叙事与食客的口感描述。故事中的个人经历归答主本人，不当成所有茶楼的服务惯例。', [('ham-sui-gok-targeted',0,''),('ham-sui-gok-targeted',1,'')]),
('taro-puff','芋角外面的“蜂巢”，是怎样做出来的？','这层外壳，让一块芋头也能变成手艺问题。','茶苏苏的制作文章把蜂巢外壳与芋角皮配方、澄面的处理及油温联系起来。另一位食客则写到在外生活时，对这种点心的惦念。','同一道点心，制作经验与味觉记忆怎样相遇？','可以一边读制作过程，一边读食客为什么想念它。配方是作者的实践方案；对年代和发明地点的说法，还需要独立材料支持。', [('taro-puff-targeted',1,''),('taro-puff-targeted',0,'')]),
('sesame-ball','为什么一颗煎堆，也能装下新年祝愿？','从茶楼点心，读到节日里的吉祥话。','这篇文章把煎堆放进春节炸物的介绍中，谈到圆形、金黄色与祝福的联系。食物的意义，有时也来自人们在制作、赠送和相聚时说的话。','同样的糯米炸物，不同地方怎样命名和赋予意义？','可以沿着煎堆、麻团等叫法与不同馅料继续比较。文章中的年俗描述提供阅读线索，不意味着所有地区都共享完全相同的仪式。', [('sesame-ball-targeted',1,'知乎专栏·煎堆段落')])
]
data={}
for id,hook,lead,culture,deep,knowledge,refs in entries:
 data[id]={'hook':hook,'lead':lead,'culture':culture,'deep':deep,'knowledge':knowledge,'sources':[source(*s) for s in refs]}
# Keep the teammate's exact dedicated answer for this dish, verified via answers API.
raw=json.loads((SRC/'siu-mai.json').read_text(encoding='utf-8'))
data['siu-mai']['sources'][1]={'title':'广东茶点中干蒸和烧卖有什么不同？','url':'https://www.zhihu.com/question/20901027/answer/256785079','author':'','kind':'知乎回答','evidence':'官方回答摘要已核对，来源为队友链接','record':'teammate-and-answers-api'}
target=ROOT/'playcanvas-shell/food-knowledge-data.js'
for dish in data.values():
 for ref in dish['sources']:
  ref['url']=ref['url'].split('?')[0]
data['har-gow']['sources'][0]['note']='从做工与口感看'
data['har-gow']['sources'][1]['note']='一位茶客的口味经历'
target.write_text('/* Curated reading leads; source snippets are not full-text verification. */\nwindow.TEA_DISH_KNOWLEDGE='+json.dumps(data,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
(SRC/'selected-sources.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Built 12 dish-specific reading entries.')
