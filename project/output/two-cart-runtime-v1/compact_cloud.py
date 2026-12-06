import bpy
from pathlib import Path
OUT=Path(r"<PROJECT_ROOT>/output/two-cart-runtime-v1");(OUT/"cloud-compact").mkdir(exist_ok=True)
for name in ["cart-steamed","cart-fried","cart-preview-0"]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OUT/(name+".glb")))
 for o in bpy.context.scene.objects:
  if o.type!="MESH":continue
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  target=22000 if name!="cart-preview-0" else 3500
  if len(o.data.polygons)>target:
   mod=o.modifiers.new("Cloud_preview_compact","DECIMATE");mod.ratio=target/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier=mod.name)
  o.select_set(False)
 for im in bpy.data.images:
  if max(im.size)>768:
   factor=768/max(im.size);im.scale(round(im.size[0]*factor),round(im.size[1]*factor));im.pack()
 path=OUT/"cloud-compact"/(name+".glb")
 bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_image_format="JPEG",export_jpeg_quality=80)
 print("COMPACT",name,path.stat().st_size,flush=True)

