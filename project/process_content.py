# -*- coding: utf-8 -*-
"""把 raw 知乎数据加工成游戏可读的结构化数据。
- 输入: data/zhihu_raw/*.json
- 输出: data/game_content.json
文案来自真实摘要的摘取/压缩，不虚构事实；每条保留原文与链接供溯源。
"""
import json, re, pathlib, hashlib

RAW = pathlib.Path("data/zhihu_raw")
OUT = pathlib.Path("data/game_content.json")


def load_all():
    items = {}
    for f in RAW.glob("*.json"):
        if f.name.startswith("_"):
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for it in (d.get("Data") or {}).get("Items") or []:
            items[it.get("ContentID")] = it
    return items


def clean(t):
    t = re.sub(r"<[^>]+>", "", t or "")            # 去 <em> 等高亮标签
    t = t.replace("\n", " ").replace("\r", " ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def excerpt(t, n=60):
    """从摘要里截一句完整的话当游戏文案。"""
    t = clean(t)
    if len(t) <= n:
        return t
    cut = t[:n]
    # 尽量断在句号/问号/叹号
    for p in "。？！；":
        i = cut.rfind(p)
        if i >= n * 0.5:
            return cut[: i + 1]
    return cut.rstrip("，、 ") + "…"


LION = re.compile(r"醒狮|舞狮|南狮|采青|狮头|黄飞鸿|瑞狮|扎狮|狮鼓|狮舞")
TRAD = re.compile(r"消亡|必然|最后一代|失传|后继无人|消失的行业|商业化|产业化|没落|流失|为爱发电|紧箍咒|传承困境|后继乏人")

# 游戏内世界层：分三片，每片给"微光类型"和场景槽位
# slot: sign(招牌/高赞) | gossip(闲谈/听说有个人) | graffiti(墙上快糊的字)
SEED = [
    # ---- 佛山 · 名字与手艺在变 ----
    dict(region="佛山", slot="sign", form="招牌", topic="名字在变",
         ids=[-2159811960439385568]),  # 占位，下面按关键词匹配重取
]
# 直接用关键词+标题匹配取材，比硬编码 ID 稳
PICKS = [
    # region, slot, form, topic, 匹配标题片段, 作者/关键词, 手工文案(可选)
    ("佛山", "sign", "招牌", "名字在变", "那位老师傅跟我讲一下,传统南狮", "笑颜晴天",
     "广东人一般不叫南狮，称醒狮"),
    ("佛山", "sign", "招牌", "名字在变", "广东醒狮,好嘢", None,
     "古时佛山出了头怪兽，乡民用竹篾扎架，彩绘成假狮，锣鼓齐鸣把它吓跑"),
    ("佛山", "graffiti", "涂鸦", "手艺在变", "三宫格|如切如磋", None,
     "天没亮，他先劈开一根青竹。一盏灯，一圈竹篾扎到夜尽。清晨，他把狮头挂上门楣"),
    ("佛山", "graffiti", "涂鸦", "手艺在变", "佛山醒狮的狮头在制作上有哪些技艺", None,
     "黎家狮已传承百年，黎伟、黎婉珍兄妹是佛山少数能掌握整套扎作技艺的传人"),
    ("佛山", "gossip", "闲谈", "人在变", "湛江学子三下乡", None,
     "听说鹤山有位冯胜强师傅，扎了一辈子狮头"),
    ("佛山", "gossip", "闲谈", "人在变", "非遗传承人| 子承父业", None,
     "51 载传承人黄桂平：醒狮很需要基本功，弓步要这样扎"),
    ("佛山", "sign", "招牌", "手艺在变", "被时代淡忘的岭南醒狮", None,
     "两人一个奋力跃起，狮子就跃上了桩"),
    # ---- 广州 · 动作与人在变 ----
    ("广州", "sign", "招牌", "动作在变", "舞狮,是广东人民的极限运动", None,
     "曾经，这一天是最让人热血沸腾的节日，因为它的灵魂节目，其实是舞狮"),
    ("广州", "gossip", "闲谈", "人在变", "会飞的醒狮少女", None,
     "两名女生踩着鼓点，在 2.5 米高的梅花桩上腾挪，仿佛轻盈一跃就飞过四根桩"),
    ("广州", "sign", "招牌", "观点在变", "广州 00 后女子醒狮队走红获奖", "梵香寂",
     "我个人认为女孩子也可以舞狮"),
    ("广州", "graffiti", "涂鸦", "动作在变", "黄飞鸿狮武馆", None,
     "采青，就是把挂在门上的青菜一口吃掉，再咬碎吐出，以示生财祥瑞"),
    ("广州", "sign", "招牌", "知识在变", "中国民间舞狮中,南北狮有什么异同", "暖阳",
     "北狮服务达官显贵，追求高难度；南狮服务平民百姓，就在庙会"),
    # ---- 海外 · 传播在变 ----
    ("海外", "sign", "招牌", "传播在变", "中国舞狮在国外受到了怎样的反响", None,
     "纽芬兰与拉布拉多省，一个不到 2000 人的华人社区，舞狮在这里极为重要"),
    ("海外", "gossip", "闲谈", "传播在变", "岭南非遗如何更好走进东南亚", None,
     "新加坡、马来西亚、泰国，都有潮剧与醒狮的传承平台"),
    ("海外", "sign", "招牌", "观点在变", "连老外都争相围观", None,
     "舞狮已被大家视为一个代表中国的意象"),
    ("海外", "graffiti", "涂鸦", "传播在变", "广东的舞狮文化是否已经式微", None,
     "当年英国女王访港，成龙亲自舞狮，舞的却是北狮"),
    # ---- 入口：瑞狮 → 醒狮，一个字被改，意思全变 ----
    ("入口", "sign", "入口碑", "名字在变", "舞狮为什么很少看到了", "项木咄",
     "醒狮原名瑞狮，粤语里「瑞」谐音「睡」，佛山人把它改成「醒狮」——醒狮醒国魂"),
    # 下面几条原属入口题，现归入片区，不浪费
    ("佛山", "gossip", "闲谈", "人在变", "舞狮为什么很少看到了", "大猛",
     "我女儿的舞狮节目拿了三等奖，家长们是由衷的赞叹"),
    ("佛山", "sign", "招牌", "知识在变", "舞狮为什么很少看到了", "温酒",
     "醒狮非遗传承人赵伟斌，几次采访都提到《狮王争霸》"),
    ("佛山", "sign", "招牌", "知识在变", "舞狮为什么很少看到了", "一梦卿",
     "最初北狮表演给皇帝看，被贬的艺人仿独角兽造出狮形，好躲过官府"),
]

# 结尾第二层：传统文化观点，用于对照式升华
CLOSING_PICKS = [
    ("你看完佛山的狮头与桩", "也有人说，非遗保护更像一个商业故事", "舞狮为什么很少看到了", "春梅狐狸"),
    ("你找到『瑞狮被改叫醒狮』", "名字被改过，意思就变了", "非物质文化遗产的消亡是否是社会发展的必然结果", None),
    ("你记下『老师傅真心想学一定教』", "可最后一代从业者还在吗", "你的城市历史上是否存在", None),
    ("你看到『女孩子也可以舞狮』", "不通俗，就退出流行文化的市场", "对于现在中国传统文化的流失,你怎么想", None),
    ("你听见『传承人要吃饭』", "不产业化，就靠单打独斗", "令你印象最深刻的非遗是什么?如何通过商业化", None),
    ("你走过『不到 2000 人的社区也有狮』", "值得传承的，沉寂后也会被人找出来", "年轻人开始", None),
]


def find_item(all_items, title_frag, author=None):
    cands = []
    for it in all_items.values():
        title = clean(it.get("Title") or "")
        if title_frag in title:
            if author is None or author in clean(it.get("AuthorName") or ""):
                cands.append(it)
    if not cands:
        return None
    return sorted(cands, key=lambda x: x.get("VoteUpCount", 0), reverse=True)[0]


def pack(it, game_text, region, slot, form, topic):
    return {
        "id": str(it.get("ContentID")),
        "region": region,
        "slot": slot,
        "form": form,
        "topic": topic,
        "gameText": game_text,
        "rawText": clean(it.get("ContentText") or "")[:400],
        "title": clean(it.get("Title") or ""),
        "author": clean(it.get("AuthorName") or ""),
        "vote": it.get("VoteUpCount", 0),
        "contentType": it.get("ContentType", ""),
        "url": it.get("Url", ""),
        "source": "知乎",
    }


def main():
    all_items = load_all()
    content = []
    for region, slot, form, topic, frag, author, manual in PICKS:
        it = find_item(all_items, frag, author)
        if not it:
            print("!! 未匹配:", frag, author)
            continue
        gt = manual or excerpt(it.get("ContentText") or "")
        content.append(pack(it, gt, region, slot, form, topic))

    closing = []
    for found, counter, frag, author in CLOSING_PICKS:
        it = find_item(all_items, frag, author)
        if not it:
            print("!! 结尾未匹配:", frag)
            continue
        closing.append({
            "found": found,
            "counter": counter,
            "gameText": counter,
            "rawText": clean(it.get("ContentText") or "")[:400],
            "title": clean(it.get("Title") or ""),
            "author": clean(it.get("AuthorName") or ""),
            "vote": it.get("VoteUpCount", 0),
            "url": it.get("Url", ""),
            "source": "知乎",
        })

    result = {
        "meta": {
            "project": "醒狮 · 它一直在变",
            "sourcePlatform": "知乎（数据开放平台 search 接口摘要）",
            "note": "gameText 为基于真实摘要的摘取/压缩，rawText 为接口原文，url 可溯源。",
            "rawPoolSize": len(all_items),
        },
        "content": content,
        "closing": closing,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"加工完成: {len(content)} 条世界层 + {len(closing)} 条结尾对照 -> {OUT}")


if __name__ == "__main__":
    main()
