# 茶壶模型 v1

2026-12-05，依用户本轮“你现在先建模吧”直接用 Blender 制作，不调用 Hi3D、不提交外部建模任务。

- teapot-ivory-blue-v1.glb：米制、Y向上，可用于PlayCanvas或Houdini。米白瓷身、细青花线；无商家图案及贴图依赖。
- teapot-editable.blend：可编辑模型和预览灯光相机。场景灯光和地面不在GLB中。
- build_teapot.py：完整生成脚本。
- teapot-preview.png / teapot-lid-open.png：合盖、开盖预览。
- model-check.json：网格统计和节点清单。

Teapot_Lid为独立节点，原点在壶口附近，盖上蓝线随盖移动。Teapot_Body、Teapot_Hollow_Spout、Teapot_Handle独立，整体父节点Teapot_Complete。约27厘米总长、18厘米总高，后续可按桌面比例归一。

壶身有内壁、壶嘴有内壁和开口。壶嘴与壶身采用相互嵌入的独立网格，未布尔连通，不用于3D打印或流体仿真。表面为平滑着色的旋转/扫掠网格；不是实际陶瓷扫描件。

本轮提供模型与棚拍预览，尚未替换游戏旧茶壶，亦未声称已完成游戏入口运行验收。
