"""
知乎开放平台数据抓取（v3 世界层用）
用法：ZHIHU_ACCESS_SECRET=<key> python fetch_zhihu_data.py
说明：key 从环境变量读取，不写进脚本、不写进任何交付文档。
输出：data/zhihu_raw/ 下每个关键词一个 JSON 文件。
"""
import os
import json
import time
import urllib.parse
import urllib.request
import pathlib

KEY = os.environ.get("ZHIHU_ACCESS_SECRET", "")
if not KEY:
    raise SystemExit("请设置环境变量 ZHIHU_ACCESS_SECRET")

OUT = pathlib.Path(__file__).parent / "data" / "zhihu_raw"
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = [
    "醒狮", "广东醒狮", "佛山醒狮", "醒狮 传承",
    "舞狮", "舞狮 非遗", "南狮", "采青",
    "狮头扎作", "佛山狮头", "醒狮 传承人", "黄飞鸿 醒狮",
    "雄狮少年", "醒狮 海外", "舞狮 没落", "非遗 传承人 拜师",
    "香云纱", "端砚", "醒狮 女子", "醒狮 武术",
]

API = "https://developer.zhihu.com/api/v1/content/zhihu_search"


def fetch(query, count=10, sortby=None):
    params = {"Query": query, "Count": count}
    if sortby:
        params["SortBy"] = sortby
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + KEY,
        "X-Request-Timestamp": str(int(time.time())),
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


results = {}
for i, q in enumerate(QUERIES):
    try:
        d = fetch(q)
        items = (d.get("Data") or {}).get("Items") or []
        results[q] = d
        slug = q.replace(" ", "_")
        (OUT / (slug + ".json")).write_text(
            json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        titles = " | ".join((it.get("Title") or "")[:22] for it in items[:3])
        print(f"[{i+1:02d}/{len(QUERIES)}] {q}: Code={d.get('Code')} 条数={len(items)} HasMore={(d.get('Data') or {}).get('HasMore')} :: {titles}")
    except Exception as e:
        print(f"[{i+1:02d}/{len(QUERIES)}] {q}: ERROR {type(e).__name__}: {e}")
    time.sleep(0.3)

# 汇总
all_items = []
for d in results.values():
    all_items.extend((d.get("Data") or {}).get("Items") or [])
ids = {}
for it in all_items:
    ids[it.get("ContentID")] = it
print(f"\n合计抓取 {len(all_items)} 条，去重后 {len(ids)} 条")
print("ContentType 分布:", {t: sum(1 for it in ids.values() if it.get("ContentType") == t) for t in set(it.get("ContentType") for it in ids.values())})
lens = sorted(len(it.get("ContentText") or "") for it in ids.values())
if lens:
    print(f"ContentText 长度: 最短{lens[0]} 中位{lens[len(lens)//2]} 最长{lens[-1]}")
