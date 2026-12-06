# 饮茶卡 · 已确认水彩风格 v25

用户于2026-12-06确认生成图风格后授权接入。原始参考保存在 references/approved-tea-card-style.png；水彩主题插画由 imagegen 据此生成，位于 src/assets/tea-card-watercolor.png。保留旧版本与原模型。

入口：`http://127.0.0.1:8126/output/tea-card-watercolor-v25/playcanvas-static/index.html?v=card-25`。

打开「今日饮茶卡」，点击「下载图片 · PNG」。同一PNG Blob用于预览和下载；本轮实际送达的点心、点单方式、真实展开的知识、回顾、继续探索及知乎来源按实时记录排版。固定插画是装饰，已明确标注，不冒充实际点单。未开始记录时不会生成虚构饮茶卡。

插画仅打开卡片时按需读取并缓存，不进入3D渲染循环；PNG只在卡片内容变化时生成，无新增第三方依赖或额外生图API调用。长内容自动加高，画布上限约1200万像素。示例1800×4550，长内容1604×7480；纸纹PNG体积约9.3MB/20.3MB，下载速度受设备影响。真实手机系统保存交互尚未实测。

`python build_native.py` 构建；`python launch_preview.py` 启动8126（端口已占用时拒绝替换）。原SQLite仍为 output/order-stories-v19/data/community.sqlite3。切换前备份 production-before.sqlite3。

QA：verify_design.py 在独立8136测试库完成10项实际浏览器检查，包括真实纸单送达、同图预览、PNG下载、来源/探索、保存发现、390px排版与下载、长内容边界和脚本错误。qa/design-verification.json记录检查，qa/downloaded-tea-card.png是实际下载样本。设计对比见qa/design-qa.md。
