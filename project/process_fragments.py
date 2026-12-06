# -*- coding: utf-8 -*-
"""把 raw 知乎正文切成"闪回碎片"——游戏世界层里铺满街巷的半句。
- 输入: data/zhihu_raw/*.json (228 条去重正文)
- 输出: data/flash_fragments.json
碎片负责"量"和沉浸，不进交付物、不需要"对上"。
每条保留原句与链接供溯源；文案是原文切分/压缩，不虚构。
"""
import json, re, pathlib

RAW = pathlib.Path("data/zhihu_raw")
OUT = pathlib.Path("data/flash_fragments.json")

# 敏感/口水/广告——整条跳过
BLACK = re.compile(r"崖山|文革|轮奸|日本以中华|韩国|鄙夷| Num|关注公众号|微信|\bhttp|扫码|领取|私信|点赞关注|求赞|本人 promises")
JUNK = re.compile(r"^[\s，。！？；、：,.!?;:…—\-]+$|知乎|谢邀|谢邀。|^今天的|^谢")

# 信息密度信号
PERSON = re.compile(r"师傅|师父|传承人|老师傅|徒弟|爷爷|奶奶|父亲|母亲|阿公|阿婆|老艺人|匠人|艺人|黎伟|冯胜强|黄桂平|赵伟斌|别人|有人|他|她")
ACTION = re.compile(r"扎|劈|裱|糊|削|刻|画|写|装|编|绕|缠|缝|剪|舞|跳|采青|上桩|梅花桩|击鼓|打鼓|敲|拜师|学艺|守|传|教")
NUMBER = re.compile(r"\d|零|一|二|三|四|五|六|七|八|九|十|百|千|万|第一|最后|多年|整夜|辈子|载|年")
PLACE = re.compile(r"佛山|南海|广州|祖庙|香港|澳门|东南亚|海外|加拿大|遂溪|鹤山|雷州|湛江|广东|岭南|大湾区|乡|村|镇|街")
MATERIAL = re.compile(r"竹篾|青竹|漆|砂纸|颜料|绸|布|纸|木|藤|铁|羽毛|绒|灯|狮子头|狮头")
THEME = re.compile(r"非遗|传统文化|醒狮|舞狮|南狮|狮|传承|失传|消失|没落|后继|年轻人|手艺|手艺|文化")

# 游戏内必须围绕醒狮/舞狮/狮艺——别的手艺留到结尾升华层
CORE = re.compile(r"醒狮|舞狮|南狮|北狮|狮头|狮舞|采青|瑞狮|扎狮|狮鼓|醒·狮|黄飞鸿|黄桂平|黎伟|欧琦辉|赵伟斌|冯胜强|狮队|醒狮团|龙狮|狮艺|狮子头|狮王|上桩|梅花桩")
# 新闻标题腔 / 词条残留 / 报告口吻——不像街头闪回，整句剔除
NEWSY = re.compile(r"隆重的|仪式在|在.{0,8}举行|转载|百度百科|●|■|记者|据报道|据悉|核心|组建|开展传习|提交传承报告|不履行传承义务|补助标准|补助金额|提高至|评为国家级|入选国家级|获评|代表性传承人名单|中介机构|定制|亿元|万元/年|2万元")

# 槽位关键词：招牌(一眼可见的陈述) / 闲谈(人) / 涂鸦(感慨质疑)
GRAFFITI = re.compile(r"吗|呢|啊|吧|？|唉|可惜|没人|不再|消失|失传|谁还|还有谁|最后|没人学|后继|真的|其实|说白|恐怕|也许|大概")
OPINION = re.compile(r"该不该|是否|必然|质疑|反对|没必要|商业化|变味|靠什么活|值不值|紧箍咒|为爱发电|反思|消亡")


def clean(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    t = t.replace("\n", " ").replace("\r", " ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def split_fragments(text):
    """把长正文切成 8-34 字的候选半句。闪回要短、像一闪而过的字。"""
    text = clean(text)
    # 先按句末标点切
    chunks = re.split(r"[。！？!?；;]", text)
    frags = []
    for ch in chunks:
        ch = ch.strip()
        if not ch:
            continue
        if len(ch) <= 34:
            frags.append(ch)
        else:
            # 太长再按逗号切
            for sub in re.split(r"[，,：:]", ch):
                sub = sub.strip()
                if sub:
                    frags.append(sub)
    return frags


def score_frag(t):
    s = 0
    s += 2 * len(PERSON.findall(t))
    s += 2 * len(ACTION.findall(t))
    s += 1 * len(NUMBER.findall(t))
    s += 1 * len(PLACE.findall(t))
    s += 1 * len(MATERIAL.findall(t))
    s += 1 if THEME.search(t) else 0
    # 口水扣分
    if re.search(r"呵呵|说白了|大家|我们要|我们应该|你们|我就|我觉得个人", t):
        s -= 2
    return s


def slot_of(t):
    if OPINION.search(t) or GRAFFITI.search(t):
        return "涂鸦"
    if PERSON.search(t):
        return "闲谈"
    return "招牌"


def region_of(t):
    if re.search(r"佛山|南海|祖庙|狮头|扎|瑞狮|醒狮改名", t):
        return "佛山"
    if re.search(r"广州|上桩|采青|梅花桩|醒狮", t):
        return "广州"
    if re.search(r"海外|香港|澳门|东南亚|加拿大|国外|华人|出国|国外", t):
        return "海外"
    return "街巷"


def topic_of(t):
    if re.search(r"消亡|消失|失传|没人学|后继|没落|衰|反思|必然|商业化", t):
        return "衰落与争议"
    if re.search(r"名字|改名|瑞狮|谐音|叫醒狮|意思", t):
        return "名字在变"
    if re.search(r"师傅|师父|传承人|徒弟|教|拜师|学", t):
        return "人在变"
    if re.search(r"扎|画|写|装|上桩|采青|鼓|舞|跳|动作", t):
        return "动作在变"
    return "知识在变"


def main():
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

    # 排除与锚点重复度高的来源类型判断：全部收，但去重靠 text
    seen_text = set()
    game_frags, closing_frags = [], []
    for it in items.values():
        body = clean(it.get("ContentText") or "")
        if BLACK.search(body):
            continue
        title = clean(it.get("Title") or "")
        for t in split_fragments(body):
            t = t.strip(" ，。！？；、：,.!?;:")
            if not (8 <= len(t) <= 34):
                continue
            if JUNK.search(t) or BLACK.search(t) or NEWSY.search(t):
                continue
            # 编号/目录残留剔掉：2.1 / 02 / 2、 / 开头的孤立数字
            if re.search(r"(^|[^\d])\d+[.、]\d|^\d{1,2}\s|^\d+[.、]\s|^\d+[.、][^\d]", t):
                continue
            if not THEME.search(t):
                continue
            sc = score_frag(t)
            if sc < 3:  # 信息密度门槛
                continue
            key = t[:18]
            if key in seen_text:
                continue
            seen_text.add(key)
            rec = {
                "text": t,
                "slot": slot_of(t),
                "region": region_of(t),
                "topic": topic_of(t),
                "score": sc,
                "author": it.get("AuthorName") or "",
                "vote": it.get("VoteUpCount") or 0,
                "contentType": it.get("ContentType") or "",
                "title": title,
                "url": it.get("Url") or "",
            }
            # 分两桶：游戏内只留狮艺相关；其余（整个传统文化）进结尾升华层
            if CORE.search(t):
                game_frags.append(rec)
            elif OPINION.search(t) or re.search(r"传统|非遗|手艺|失传|消失|消亡|后继|没人学|传承", t):
                rec["slot"] = "涂鸦"
                closing_frags.append(rec)

    game_frags.sort(key=lambda x: (-x["score"], -x["vote"]))
    closing_frags.sort(key=lambda x: (-x["vote"], -x["score"]))
    game_frags = game_frags[:400]
    closing_frags = closing_frags[:120]
    for i, f in enumerate(game_frags):
        f["id"] = f"F{i+1:03d}"
    for i, f in enumerate(closing_frags):
        f["id"] = f"C{i+1:03d}"

    OUT.write_text(json.dumps({
        "meta": {
            "source": "知乎数据开放平台真实正文切分",
            "total_raw": len(items),
            "game_fragments": len(game_frags),
            "closing_fragments": len(closing_frags),
            "note": "闪回碎片：铺满街巷、不进交付物、无需对上。游戏内仅狮艺；结尾层为整个传统文化观点。原文切分不虚构，全部带链接可溯源。"
        },
        "game": game_frags,
        "closing": closing_frags
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    from collections import Counter
    print(f"去重正文 {len(items)} 条 → 游戏内碎片 {len(game_frags)} 条 / 结尾层碎片 {len(closing_frags)} 条")
    print("游戏内槽位:", dict(Counter(f["slot"] for f in game_frags)))
    print("游戏内片区:", dict(Counter(f["region"] for f in game_frags)))
    print("\n=== 游戏内前 30 条高分碎片 ===")
    for f in game_frags[:30]:
        print(f"[{f['score']:>2}/{f['region']}/{f['slot']}] {f['text']}")
    print("\n=== 结尾层前 12 条 ===")
    for f in closing_frags[:12]:
        print(f"[{f['vote']}赞] {f['text']}")


if __name__ == "__main__":
    main()
