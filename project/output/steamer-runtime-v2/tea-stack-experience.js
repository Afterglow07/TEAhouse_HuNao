var TeaStackExperience=pc.createScript('teaStackExperience');
TeaStackExperience.prototype.initialize=function(){
var app=this.app;app.root.children.slice().forEach(function(e){if(e!==this.entity)e.enabled=false;},this);
window.TEA_EXISTING_APP=app;window.TEA_ASSET_IDS={"../output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.glb": 318751919, "../output/steamer-runtime-v2/har-gow.glb": 318752491, "../output/steamer-runtime-v2/siu-mai.glb": 318752504, "../output/steamer-runtime-v2/char-siu-bao.glb": 318752536, "../output/steamer-runtime-v2/cheung-fun.glb": 318752546, "../output/steamer-runtime-v2/turnip-cake.glb": 318752593, "../output/steamer-runtime-v2/egg-tart.glb": 318752929, "assets/dim-sum-atlas.png": 318752957};window.TEA_ASSET_URLS={};
Object.keys(window.TEA_ASSET_IDS).forEach(function(key){var asset=app.assets.get(window.TEA_ASSET_IDS[key]);if(!asset)throw new Error('Missing teahouse asset: '+key);window.TEA_ASSET_URLS[key]=asset.getFileUrl();});
window.TEA_MATERIAL_BINDINGS={"scene": {"architecture_back_plaster": [318751889], "architecture_back_tile": [318751891], "architecture_ceiling": [318751886], "architecture_floor": [318751885], "architecture_front_extension": [318751889], "architecture_front_extension_tile": [318751891], "architecture_right_plaster": [318751889], "architecture_right_tile": [318751891], "art_horizontal_frame": [318751886], "art_horizontal_frame.001": [318751886], "art_horizontal_frame.002": [318751886], "art_horizontal_frame.003": [318751886], "art_vertical_frame": [318751886], "art_vertical_frame.001": [318751886], "art_vertical_frame.002": [318751886], "art_vertical_frame.003": [318751886], "back_baseboard": [318751886], "back_chair_rail": [318751886], "back_wall_column": [318751886], "back_wall_column.001": [318751886], "back_wall_column.002": [318751886], "back_wall_column.003": [318751886], "cabinet_brass_handle": [318751920], "cabinet_brass_handle.001": [318751920], "cabinet_door_panel": [318751886], "cabinet_door_panel.001": [318751886], "cart_brass_post": [318751920], "cart_brass_post.001": [318751920], "cart_brass_post.002": [318751920], "cart_brass_post.003": [318751920], "cart_brass_rail": [318751920], "cart_brass_rail.001": [318751920], "cart_linen": [318751908], "cart_steamer_0_0": [318751912], "cart_steamer_0_1": [318751912], "cart_steamer_1_0": [318751912], "cart_steamer_1_1": [318751912], "cart_steamer_1_2": [318751912], "cart_steamer_lid_0": [318751912], "cart_steamer_lid_1": [318751912], "cart_steamer_rim": [318751912], "cart_steamer_rim.001": [318751912], "cart_steamer_rim.002": [318751912], "cart_steamer_rim.003": [318751912], "cart_steamer_rim.004": [318751912], "cart_wheel": [318751887], "cart_wheel.001": [318751887], "cart_wheel.002": [318751887], "cart_wheel.003": [318751887], "cart_wheel_hub": [318751920], "cart_wheel_hub.001": [318751920], "cart_wheel_hub.002": [318751920], "cart_wheel_hub.003": [318751920], "cart_wood_shelf": [318751886], "cart_wood_shelf.001": [318751886], "ceiling_cross_beam": [318751886], "ceiling_cross_beam.001": [318751886], "ceiling_cross_beam.002": [318751886], "ceiling_cross_beam.003": [318751886], "ceiling_cross_beam.004": [318751886], "ceiling_long_beam": [318751886], "ceiling_long_beam.001": [318751886], "ceiling_long_beam.002": [318751886], "chair.001_set_1": [318751899], "chair.001_set_2": [318751899], "chair.001_set_3": [318751899], "chair.001_set_4": [318751899], "chair.001_set_5": [318751899], "chair.001_set_6": [318751899], "chair.002_set_1": [318751899], "chair.002_set_2": [318751899], "chair.002_set_3": [318751899], "chair.002_set_4": [318751899], "chair.002_set_5": [318751899], "chair.002_set_6": [318751899], "chair.003_set_1": [318751899], "chair.003_set_2": [318751899], "chair.003_set_3": [318751899], "chair.003_set_4": [318751899], "chair.003_set_5": [318751899], "chair.003_set_6": [318751899], "chair_set_1": [318751899], "chair_set_2": [318751899], "chair_set_3": [318751899], "chair_set_4": [318751899], "chair_set_5": [318751899], "chair_set_6": [318751899], "fan_blade_0_0": [318751886], "fan_blade_0_1": [318751886], "fan_blade_0_2": [318751886], "fan_blade_0_3": [318751886], "fan_blade_1_0": [318751886], "fan_blade_1_1": [318751886], "fan_blade_1_2": [318751886], "fan_blade_1_3": [318751886], "fan_hub_0": [318751920], "fan_hub_1": [318751920], "fan_stem_0": [318751920], "fan_stem_1": [318751920], "heritage_front_entry": [318751900], "heritage_left_window_A": [318751900], "heritage_left_window_B": [318751900], "menu_interactive_set_1": [318751888], "menu_set_2": [318751888], "menu_set_3": [318751888], "menu_set_4": [318751888], "menu_set_5": [318751888], "menu_set_6": [318751888], "pendant_cord_0": [318751920], "pendant_cord_1": [318751920], "pendant_cord_2": [318751920], "pendant_diffuser_0": [318751893], "pendant_diffuser_1": [318751893], "pendant_diffuser_2": [318751893], "pendant_rim_0": [318751920], "pendant_rim_1": [318751920], "pendant_rim_2": [318751920], "pendant_shade_0": [318751890], "pendant_shade_1": [318751890], "pendant_shade_2": [318751890], "plant_back_left_leaf": [318751915], "plant_back_left_leaf.001": [318751892], "plant_back_left_leaf.002": [318751892], "plant_back_left_leaf.003": [318751892], "plant_back_left_leaf.004": [318751915], "plant_back_left_leaf.005": [318751892], "plant_back_left_leaf.006": [318751892], "plant_back_left_leaf.007": [318751892], "plant_back_left_leaf.008": [318751915], "plant_back_left_leaf.009": [318751892], "plant_back_left_leaf.010": [318751892], "plant_back_left_leaf.011": [318751892], "plant_back_left_leaf.012": [318751915], "plant_back_left_leaf.013": [318751892], "plant_back_left_leaf.014": [318751892], "plant_back_left_leaf.015": [318751892], "plant_back_left_leaf.016": [318751915], "plant_back_left_leaf.017": [318751892], "plant_back_left_leaf.018": [318751892], "plant_back_left_leaf.019": [318751892], "plant_back_left_leaf.020": [318751915], "plant_back_left_leaf.021": [318751892], "plant_back_left_leaf.022": [318751892], "plant_back_left_leaf.023": [318751892], "plant_back_left_leaf.024": [318751915], "plant_back_left_leaf.025": [318751892], "plant_back_left_leaf.026": [318751892], "plant_back_left_leaf.027": [318751892], "plant_back_left_pot": [318751890], "plant_back_left_soil": [318751895], "plant_back_left_stem": [318751892], "plant_back_left_stem.001": [318751892], "plant_back_left_stem.002": [318751892], "plant_back_left_stem.003": [318751892], "plant_back_left_stem.004": [318751892], "plant_back_left_stem.005": [318751892], "plant_back_left_stem.006": [318751892], "plant_back_left_stem.007": [318751892], "plant_back_left_stem.008": [318751892], "plant_back_left_stem.009": [318751892], "plant_back_left_stem.010": [318751892], "plant_back_left_stem.011": [318751892], "plant_back_left_stem.012": [318751892], "plant_back_left_stem.013": [318751892], "plant_back_left_stem.014": [318751892], "plant_back_left_stem.015": [318751892], "plant_back_left_stem.016": [318751892], "plant_back_left_stem.017": [318751892], "plant_back_left_stem.018": [318751892], "plant_back_left_stem.019": [318751892], "plant_back_left_stem.020": [318751892], "plant_back_left_stem.021": [318751892], "plant_back_left_stem.022": [318751892], "plant_back_left_stem.023": [318751892], "plant_back_left_stem.024": [318751892], "plant_back_left_stem.025": [318751892], "plant_back_left_stem.026": [318751892], "plant_back_left_stem.027": [318751892], "plant_back_right_leaf": [318751915], "plant_back_right_leaf.001": [318751892], "plant_back_right_leaf.002": [318751892], "plant_back_right_leaf.003": [318751892], "plant_back_right_leaf.004": [318751915], "plant_back_right_leaf.005": [318751892], "plant_back_right_leaf.006": [318751892], "plant_back_right_leaf.007": [318751892], "plant_back_right_leaf.008": [318751915], "plant_back_right_leaf.009": [318751892], "plant_back_right_leaf.010": [318751892], "plant_back_right_leaf.011": [318751892], "plant_back_right_leaf.012": [318751915], "plant_back_right_leaf.013": [318751892], "plant_back_right_leaf.014": [318751892], "plant_back_right_leaf.015": [318751892], "plant_back_right_leaf.016": [318751915], "plant_back_right_leaf.017": [318751892], "plant_back_right_leaf.018": [318751892], "plant_back_right_leaf.019": [318751892], "plant_back_right_leaf.020": [318751915], "plant_back_right_leaf.021": [318751892], "plant_back_right_leaf.022": [318751892], "plant_back_right_leaf.023": [318751892], "plant_back_right_leaf.024": [318751915], "plant_back_right_leaf.025": [318751892], "plant_back_right_leaf.026": [318751892], "plant_back_right_leaf.027": [318751892], "plant_back_right_pot": [318751890], "plant_back_right_soil": [318751895], "plant_back_right_stem": [318751892], "plant_back_right_stem.001": [318751892], "plant_back_right_stem.002": [318751892], "plant_back_right_stem.003": [318751892], "plant_back_right_stem.004": [318751892], "plant_back_right_stem.005": [318751892], "plant_back_right_stem.006": [318751892], "plant_back_right_stem.007": [318751892], "plant_back_right_stem.008": [318751892], "plant_back_right_stem.009": [318751892], "plant_back_right_stem.010": [318751892], "plant_back_right_stem.011": [318751892], "plant_back_right_stem.012": [318751892], "plant_back_right_stem.013": [318751892], "plant_back_right_stem.014": [318751892], "plant_back_right_stem.015": [318751892], "plant_back_right_stem.016": [318751892], "plant_back_right_stem.017": [318751892], "plant_back_right_stem.018": [318751892], "plant_back_right_stem.019": [318751892], "plant_back_right_stem.020": [318751892], "plant_back_right_stem.021": [318751892], "plant_back_right_stem.022": [318751892], "plant_back_right_stem.023": [318751892], "plant_back_right_stem.024": [318751892], "plant_back_right_stem.025": [318751892], "plant_back_right_stem.026": [318751892], "plant_back_right_stem.027": [318751892], "plant_front_right_leaf": [318751915], "plant_front_right_leaf.001": [318751892], "plant_front_right_leaf.002": [318751892], "plant_front_right_leaf.003": [318751892], "plant_front_right_leaf.004": [318751915], "plant_front_right_leaf.005": [318751892], "plant_front_right_leaf.006": [318751892], "plant_front_right_leaf.007": [318751892], "plant_front_right_leaf.008": [318751915], "plant_front_right_leaf.009": [318751892], "plant_front_right_leaf.010": [318751892], "plant_front_right_leaf.011": [318751892], "plant_front_right_leaf.012": [318751915], "plant_front_right_leaf.013": [318751892], "plant_front_right_leaf.014": [318751892], "plant_front_right_leaf.015": [318751892], "plant_front_right_leaf.016": [318751915], "plant_front_right_leaf.017": [318751892], "plant_front_right_leaf.018": [318751892], "plant_front_right_leaf.019": [318751892], "plant_front_right_leaf.020": [318751915], "plant_front_right_leaf.021": [318751892], "plant_front_right_leaf.022": [318751892], "plant_front_right_leaf.023": [318751892], "plant_front_right_leaf.024": [318751915], "plant_front_right_leaf.025": [318751892], "plant_front_right_leaf.026": [318751892], "plant_front_right_leaf.027": [318751892], "plant_front_right_pot": [318751890], "plant_front_right_soil": [318751895], "plant_front_right_stem": [318751892], "plant_front_right_stem.001": [318751892], "plant_front_right_stem.002": [318751892], "plant_front_right_stem.003": [318751892], "plant_front_right_stem.004": [318751892], "plant_front_right_stem.005": [318751892], "plant_front_right_stem.006": [318751892], "plant_front_right_stem.007": [318751892], "plant_front_right_stem.008": [318751892], "plant_front_right_stem.009": [318751892], "plant_front_right_stem.010": [318751892], "plant_front_right_stem.011": [318751892], "plant_front_right_stem.012": [318751892], "plant_front_right_stem.013": [318751892], "plant_front_right_stem.014": [318751892], "plant_front_right_stem.015": [318751892], "plant_front_right_stem.016": [318751892], "plant_front_right_stem.017": [318751892], "plant_front_right_stem.018": [318751892], "plant_front_right_stem.019": [318751892], "plant_front_right_stem.020": [318751892], "plant_front_right_stem.021": [318751892], "plant_front_right_stem.022": [318751892], "plant_front_right_stem.023": [318751892], "plant_front_right_stem.024": [318751892], "plant_front_right_stem.025": [318751892], "plant_front_right_stem.026": [318751892], "plant_front_right_stem.027": [318751892], "right_baseboard": [318751886], "right_chair_rail": [318751886], "right_wall_art_1": [318751894], "right_wall_art_2": [318751894], "right_wall_column": [318751886], "right_wall_column.001": [318751886], "right_wall_column.002": [318751886], "right_wall_column.003": [318751886], "right_wall_column.004": [318751886], "shop_sign_board": [318751886], "shop_sign_lettering": [318751920], "table_set_1": [318751897], "table_set_2": [318751897], "table_set_3": [318751897], "table_set_4": [318751897], "table_set_5": [318751897], "table_set_6": [318751897], "tea_cabinet_back": [318751886], "tea_cabinet_base": [318751886], "tea_cabinet_counter": [318751886], "tea_cabinet_shelf": [318751886], "tea_cabinet_shelf.001": [318751886], "tea_cabinet_shelf.002": [318751886], "tea_cabinet_shelf.003": [318751886], "tea_cabinet_shelf.004": [318751886], "tea_cabinet_side": [318751886], "tea_cabinet_side.001": [318751886], "tea_canister_0_0": [318751920], "tea_canister_0_1": [318751890], "tea_canister_0_2": [318751890], "tea_canister_0_3": [318751920], "tea_canister_0_4": [318751890], "tea_canister_0_5": [318751890], "tea_canister_0_6": [318751920], "tea_canister_0_7": [318751890], "tea_canister_1_0": [318751890], "tea_canister_1_1": [318751890], "tea_canister_1_2": [318751920], "tea_canister_1_3": [318751890], "tea_canister_1_4": [318751890], "tea_canister_1_5": [318751920], "tea_canister_1_6": [318751890], "tea_canister_1_7": [318751890], "tea_canister_2_0": [318751890], "tea_canister_2_1": [318751920], "tea_canister_2_2": [318751890], "tea_canister_2_3": [318751890], "tea_canister_2_4": [318751920], "tea_canister_2_5": [318751890], "tea_canister_2_6": [318751890], "tea_canister_2_7": [318751920], "tea_canister_3_0": [318751920], "tea_canister_3_1": [318751890], "tea_canister_3_2": [318751890], "tea_canister_3_3": [318751920], "tea_canister_3_4": [318751890], "tea_canister_3_5": [318751890], "tea_canister_3_6": [318751920], "tea_canister_3_7": [318751890], "tea_canister_lid_0_0": [318751886], "tea_canister_lid_0_1": [318751886], "tea_canister_lid_0_2": [318751886], "tea_canister_lid_0_3": [318751886], "tea_canister_lid_0_4": [318751886], "tea_canister_lid_0_5": [318751886], "tea_canister_lid_0_6": [318751886], "tea_canister_lid_0_7": [318751886], "tea_canister_lid_1_0": [318751886], "tea_canister_lid_1_1": [318751886], "tea_canister_lid_1_2": [318751886], "tea_canister_lid_1_3": [318751886], "tea_canister_lid_1_4": [318751886], "tea_canister_lid_1_5": [318751886], "tea_canister_lid_1_6": [318751886], "tea_canister_lid_1_7": [318751886], "tea_canister_lid_2_0": [318751886], "tea_canister_lid_2_1": [318751886], "tea_canister_lid_2_2": [318751886], "tea_canister_lid_2_3": [318751886], "tea_canister_lid_2_4": [318751886], "tea_canister_lid_2_5": [318751886], "tea_canister_lid_2_6": [318751886], "tea_canister_lid_2_7": [318751886], "tea_canister_lid_3_0": [318751886], "tea_canister_lid_3_1": [318751886], "tea_canister_lid_3_2": [318751886], "tea_canister_lid_3_3": [318751886], "tea_canister_lid_3_4": [318751886], "tea_canister_lid_3_5": [318751886], "tea_canister_lid_3_6": [318751886], "tea_canister_lid_3_7": [318751886], "tea_cup_1_0": [318751890], "tea_cup_1_1": [318751890], "tea_cup_2_0": [318751890], "tea_cup_2_1": [318751890], "tea_cup_3_0": [318751890], "tea_cup_3_1": [318751890], "tea_cup_4_0": [318751890], "tea_cup_4_1": [318751890], "tea_cup_5_0": [318751890], "tea_cup_5_1": [318751890], "tea_cup_6_0": [318751890], "tea_cup_6_1": [318751890], "tea_liquor_1_0": [318751896], "tea_liquor_1_1": [318751896], "tea_liquor_2_0": [318751896], "tea_liquor_2_1": [318751896], "tea_liquor_3_0": [318751896], "tea_liquor_3_1": [318751896], "tea_liquor_4_0": [318751896], "tea_liquor_4_1": [318751896], "tea_liquor_5_0": [318751896], "tea_liquor_5_1": [318751896], "tea_liquor_6_0": [318751896], "tea_liquor_6_1": [318751896], "tea_tray_1": [318751886], "tea_tray_2": [318751886], "tea_tray_3": [318751886], "tea_tray_4": [318751886], "tea_tray_5": [318751886], "tea_tray_6": [318751886], "teapot_body_1": [318751890], "teapot_body_2": [318751890], "teapot_body_3": [318751890], "teapot_body_4": [318751890], "teapot_body_5": [318751890], "teapot_body_6": [318751890], "teapot_handle_1": [318751890], "teapot_handle_2": [318751890], "teapot_handle_3": [318751890], "teapot_handle_4": [318751890], "teapot_handle_5": [318751890], "teapot_handle_6": [318751890], "teapot_knob_1": [318751920], "teapot_knob_2": [318751920], "teapot_knob_3": [318751920], "teapot_knob_4": [318751920], "teapot_knob_5": [318751920], "teapot_knob_6": [318751920], "teapot_lid_1": [318751890], "teapot_lid_2": [318751890], "teapot_lid_3": [318751890], "teapot_lid_4": [318751890], "teapot_lid_5": [318751890], "teapot_lid_6": [318751890], "teapot_spout_1": [318751890], "teapot_spout_2": [318751890], "teapot_spout_3": [318751890], "teapot_spout_4": [318751890], "teapot_spout_5": [318751890], "teapot_spout_6": [318751890]}, "foods": [[318752492], [318752502], [318752533], [318752543], [318752591], [318752926]]};
var canvas=app.graphicsDevice.canvas;canvas.id='app-canvas';var mount=document.createElement('div');mount.id='teahouse-interface';mount.innerHTML="\n\n\n<div id=\"hud\">\n  <h1>胡闹茶楼</h1>\n  <p>翻开菜单，选一份想吃的点心。点什么，就上什么。</p>\n  <span id=\"status\">正在载入茶楼…</span>\n  <span id=\"stats\"></span>\n  <div class=\"btns\">\n    <button id=\"menu-approach\" disabled>切到菜单桌边</button>\n    <button id=\"cart-call\" disabled>看看点心车</button>\n    <button id=\"reset\">回到入口</button>\n    <button id=\"shadow-toggle\">关闭光影</button>\n    <button id=\"export\">下载美术版模型</button>\n  </div>\n  <p id=\"menu-guide\" role=\"status\" aria-live=\"polite\">场景加载后，可直接切到桌边；E 键用于拿起菜单。</p>\n</div>\n\n<div id=\"hint\">WASD / 方向键行走 · 拖动环顾 · 找不到菜单？点“切到菜单桌边” · E 拿起菜单</div>\n<button id=\"hotspot\">翻开桌上菜单 · 点击 / E</button>\n\n<div id=\"menu-panel\" role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"game-book-status\" aria-hidden=\"true\">\n  <p id=\"game-book-hint\"></p>\n  <div id=\"game-book-toolbar\">\n    <span id=\"game-book-status\" role=\"status\">胡闹茶楼 · 实体菜单</span>\n    <button id=\"book-previous\">往前翻</button><button id=\"book-next\">往后翻</button>\n    <button id=\"book-catalog\" hidden>回到菜单</button><button id=\"book-order\" hidden>记下一份</button>\n    <button id=\"book-trolley\" hidden>到推车边挑点心</button><button id=\"book-evidence\">线索与依据</button>\n    <button id=\"menu-close\">放下菜单 · Esc</button><button id=\"menu-return\" hidden>返回茶楼</button>\n  </div>\n  <section id=\"game-book-source\" hidden>\n    <h2>推车点心，还在今天</h2>\n    <p>香港旅发局介绍：大会堂美心皇宫平日提供单点菜单，周末还有推车点心。两种点法今天仍可并存。</p>\n    <p>本体验据此比较选择方式，没有把它写成所有茶楼共同经历的年代史。菜单与动作是体验重建，点心图片为 AI 示意。</p>\n    <a href=\"https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html\" target=\"_blank\" rel=\"noopener noreferrer\">打开香港旅发局原文 ↗</a>\n    <div class=\"source-actions\"><button id=\"book-source-in-book\">把线索翻进书里</button><button id=\"book-source-close\">继续看菜单</button></div>\n  </section>\n</div>\n\n<aside id=\"order-experience\" hidden aria-label=\"菜单点单结果\">\n  <h2 id=\"order-title\">等点心上桌</h2>\n  <p id=\"order-text\" role=\"status\"></p>\n  <div class=\"trolley-buttons\">\n    <button class=\"book-action\" id=\"order-compare\" hidden>到推车再选一笼</button>\n    <button class=\"book-action secondary\" id=\"order-more\" hidden>继续点餐</button>\n    <button class=\"book-action secondary\" id=\"order-return\">返回茶楼</button>\n  </div>\n</aside>\n\n<aside id=\"trolley-experience\" hidden aria-label=\"推车点心体验\">\n  <h2 id=\"trolley-title\">点心车到桌边了</h2>\n  <p id=\"trolley-text\" role=\"status\">等推车停稳，打开笼盖看看。</p>\n  <div id=\"trolley-choices\" hidden aria-label=\"推车里的点心\"></div>\n  <div class=\"trolley-buttons\">\n    <button class=\"book-action\" id=\"trolley-take\" disabled>打开笼盖</button>\n    <button class=\"book-action secondary\" id=\"trolley-another\" hidden>继续取一笼</button>\n    <button class=\"book-action secondary\" id=\"trolley-evidence\" hidden>回看两种点法的依据</button>\n    <button class=\"book-action secondary\" id=\"trolley-return\">回到茶楼</button>\n  </div>\n</aside>\n\n";document.body.appendChild(mount);
var style=document.createElement('style');style.textContent="\n  :root { --ink:#26362d; --paper:#f3ead5; --green:#2b503b; --line:#c9c1a6; }\n  * { box-sizing:border-box; }\n  html,body { margin:0; height:100%; overflow:hidden; background:#dfe3df; font-family:\"Microsoft YaHei\",sans-serif; color:var(--ink); }\n  #app-canvas { display:block; width:100vw; height:100vh; touch-action:none; }\n  #hud { position:fixed; top:18px; left:20px; z-index:10; background:rgba(248,249,246,.9); border:1px solid rgba(43,80,59,.18);\n         border-radius:8px; padding:14px 16px; box-shadow:0 8px 30px rgba(20,35,25,.12); max-width:360px; }\n  #hud h1 { margin:0 0 4px; font:22px/1.2 SimSun,serif; letter-spacing:.08em; }\n  #hud p { margin:0 0 8px; font-size:12px; color:#5a685d; }\n  #status { display:inline-block; font-size:11px; padding:2px 8px; border-radius:10px; background:#e7ece7; color:#4a5a4f; }\n  #status.ok { background:#dcebdc; color:#2d5a36; }\n  #stats { display:block; font-size:11px; margin-top:6px; color:#6c776e; }\n  .btns { display:flex; flex-wrap:wrap; gap:8px; margin-top:10px; }\n  button { font:inherit; cursor:pointer; }\n  .btns button { border:1px solid var(--green); background:#fff; color:var(--green); border-radius:5px; padding:6px 11px; font-size:12px; }\n  .btns button:hover { background:var(--green); color:#fff; }\n  .btns button:disabled { opacity:.55; cursor:wait; }\n  #menu-approach { background:var(--green); color:#fff; }\n  #menu-guide { margin:10px 0 0 !important; line-height:1.6; }\n  button:focus-visible, input:focus-visible { outline:3px solid #9a5c22; outline-offset:3px; }\n  #hint { position:fixed; bottom:18px; left:50%; transform:translateX(-50%); z-index:10; background:rgba(31,45,36,.88); color:#f5efdd;\n          padding:8px 16px; border-radius:5px; font-size:12px; white-space:nowrap; letter-spacing:.02em; }\n  #hotspot { position:fixed; left:50%; bottom:74px; transform:translateX(-50%); z-index:12; display:none;\n             border:1px solid var(--green); background:var(--paper); color:var(--green); border-radius:5px; padding:8px 14px; font-size:13px;\n             box-shadow:0 4px 18px rgba(0,0,0,.18); }\n  #menu-panel { position:fixed; inset:0; z-index:20; display:none; align-items:center; justify-content:center;\n                background:rgba(20,34,25,.55); padding:18px; }\n  #menu-panel.show { display:flex; }\n  @media (max-width:600px) {\n    #hud { top:10px; left:10px; right:10px; max-width:none; padding:10px 12px; }\n    #stats { display:none; }\n    #hint { width:calc(100% - 20px); white-space:normal; text-align:center; line-height:1.5; bottom:10px; }\n    #hotspot { bottom:82px; width:max-content; max-width:94vw; }\n  }\n\n/* A bound restaurant menu held in front of the tea-house, with turning paper leaves. */\n#menu-panel { --book-ink:#263d30; --book-paper:#f2e9d3; --book-red:#8f3f2d; padding:44px 26px 28px; background:rgba(19,25,17,.39); perspective:1800px; }\n#menu-panel.show { display:grid; place-items:center; }\nbody.menu-held #hud, body.menu-held #hint, body.menu-held #hotspot { visibility:hidden; }\n.book-shell { position:relative; width:min(1000px,94vw); color:var(--book-ink); }\n.book-toolbar { display:flex; justify-content:space-between; align-items:center; gap:12px; color:#fff6df; margin-bottom:16px; font-size:13px; }\n.book-toolbar button { border:1px solid #cfc6ac; background:#263d30; color:#fff5db; padding:9px 16px; border-radius:3px; }\n.book-toolbar #menu-close { position:static; font-size:13px; }\n.menu-book { position:relative; width:100%; height:min(65vh,610px); min-height:420px; transform:translateX(-23%) translateY(35px) rotateX(9deg) scale(.78); transform-style:preserve-3d; transition:transform 1.05s cubic-bezier(.16,1,.3,1); filter:drop-shadow(0 24px 28px #0e160c88); }\n.menu-book.is-open { transform:translateX(0) translateY(0) rotateX(3deg) scale(1); }\n.book-leather { position:absolute; inset:-7px -10px -10px; background:#24432f; border-radius:8px; box-shadow:inset 0 0 0 2px #8f7947,0 3px #182b20; }\n.book-spread { position:absolute; inset:0; display:grid; grid-template-columns:1fr 1fr; opacity:0; transition:opacity .35s .15s; }\n.is-open .book-spread { opacity:1; }\n.book-page { position:relative; min-width:0; overflow-x:hidden; overflow-y:auto; scrollbar-width:thin; scrollbar-color:#a5aa8a transparent; padding:28px 32px 34px; background:var(--book-paper); display:flex; flex-direction:column; }\n.book-page.left { border-radius:4px 0 0 4px; background:linear-gradient(90deg,#f2e9d3 88%,#e4dac1 97%,#b9ac8e); }\n.book-page.right { border-radius:0 4px 4px 0; background:linear-gradient(90deg,#c8bca2,#e8dec6 4%,#f5edd9 12%); }\n.book-page::after { content:attr(data-page); position:absolute; bottom:12px; left:0; right:0; text-align:center; font:12px SimSun,serif; color:#6a6c51; }\n.book-page h2 { font:32px/1.25 SimSun,'Songti SC',serif; letter-spacing:.04em; margin:0 0 6px; }\n.book-page h3 { font:23px/1.35 SimSun,'Songti SC',serif; margin:0 0 9px; }\n.book-caption { font:12px/1.6 'Microsoft YaHei',sans-serif; color:#596447; margin:0 0 12px; }\n.book-cover { position:absolute; top:-5px; bottom:-8px; right:-7px; width:calc(50% + 7px); z-index:6; background:#254632; border:1px solid #a08a50; border-radius:2px 7px 7px 2px; transform-origin:left center; transform:rotateY(0); backface-visibility:hidden; transition:transform 1.05s cubic-bezier(.24,.67,.23,1); display:flex; flex-direction:column; align-items:center; justify-content:center; color:#ead7a3; box-shadow:inset 0 0 0 14px #254632,inset 0 0 0 15px #ad9557; pointer-events:none; }\n.book-cover strong { writing-mode:vertical-rl; font:48px/1.5 SimSun,serif; letter-spacing:.22em; }\n.book-cover span { margin-top:24px; font:18px SimSun,serif; letter-spacing:.4em; }\n.is-open .book-cover { transform:rotateY(-179deg); }\n.food-photo { display:block; width:100%; aspect-ratio:1; background-image:url('assets/dim-sum-atlas.png'); background-size:300% 200%; background-repeat:no-repeat; background-position:var(--food-x,0%) var(--food-y,0%); }\n.food-choice { border:0; background:none; padding:0; text-align:left; color:var(--book-ink); width:100%; }\n.food-choice:hover .food-photo { filter:brightness(1.035); }\n.food-choice .food-name { display:flex; align-items:baseline; justify-content:space-between; gap:8px; font:21px/1.5 SimSun,serif; margin-top:8px; }\n.food-choice .food-name small { font:12px 'Microsoft YaHei',sans-serif; color:#657052; }\n.hero-food { margin:auto 0; }\n.hero-food .food-photo { max-height:360px; aspect-ratio:1.05; background-size:300% 200%; }\n.paired-food { display:grid; grid-template-columns:1fr 1fr; gap:20px; margin:auto 0; align-items:start; }\n.paired-food .food-name { display:block; font-size:20px; }\n.paired-food .food-name small { display:block; margin-top:5px; }\n.menu-book button:focus-visible, .book-toolbar button:focus-visible, #trolley-experience button:focus-visible { outline:3px solid #9b5a26; outline-offset:4px; }\n.book-action { border:0; padding:11px 17px; background:#2c5038; color:#fff6df; border-radius:3px; font:14px/1.5 'Microsoft YaHei',sans-serif; }\n.book-action.secondary { background:none; border:1px solid #8a9375; color:#314632; }\n.book-actions { display:flex; flex-wrap:wrap; gap:10px; margin-top:auto; padding-top:20px; }\n.book-body { font:14px/1.8 'Microsoft YaHei',sans-serif; margin:10px 0; }\n.book-number { font:24px SimSun,serif; margin:5px 0; }\n.book-order { margin:24px 0; padding:16px 0; border-top:1px solid #b4b69b; border-bottom:1px solid #b4b69b; }\n.book-order strong { font:26px/1.4 SimSun,serif; display:block; }\n.book-order .ink-mark { display:inline-block; color:var(--book-red); font:25px SimSun,serif; transform:rotate(-8deg); border:2px solid currentColor; padding:3px 9px; margin:12px 0 0; animation:ink-arrives .32s ease-out; }\n.book-bottom { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-top:20px; color:#fff5dc; font-size:12px; }\n.book-bottom button { padding:7px 12px; color:#fff5dc; background:none; border:1px solid #c6bca0; border-radius:2px; }\n.book-bottom button:disabled { opacity:.35; cursor:default; }\n.book-footnote { font-size:11px; color:#e5dcc7; margin:12px 0 0; text-align:center; }\n.book-source { color:#36593e; text-underline-offset:3px; font-size:13px; }\n.book-evidence { font:13px/1.75 'Microsoft YaHei',sans-serif; margin-top:18px; }\n.book-evidence summary { cursor:pointer; text-decoration:underline; text-underline-offset:3px; }\n.book-page-turn { position:absolute; inset:0 0 0 50%; transform-origin:left center; background:#eee4cc; pointer-events:none; z-index:4; opacity:0; }\n.menu-book.turning .book-page-turn { animation:leaf-turn .55s ease-in-out; }\n@keyframes leaf-turn { 0% {opacity:1;transform:rotateY(0)} 50% {opacity:1} 100% {opacity:0;transform:rotateY(-178deg)} }\n@keyframes ink-arrives { from {transform:rotate(-15deg) scale(1.3);opacity:0} to {transform:rotate(-8deg) scale(1);opacity:1} }\n#trolley-experience { position:fixed; bottom:26px; left:50%; transform:translateX(-50%); z-index:16; width:min(640px,calc(100vw - 32px)); background:#f2e9d3; color:#2b3e2e; box-shadow:0 12px 32px #0c160f55; padding:18px 22px; border-radius:4px; }\n#trolley-experience[hidden] { display:none; }\n#trolley-experience h2 { margin:0 0 6px; font:24px SimSun,serif; }\n#trolley-experience p { font-size:13px; line-height:1.7; margin:4px 0 12px; }\n#trolley-experience .trolley-receipt { display:flex; gap:18px; align-items:center; }\n#trolley-experience .trolley-receipt .food-photo { width:100px; flex:0 0 100px; }\n#trolley-experience .trolley-buttons { display:flex; flex-wrap:wrap; gap:9px; }\n#trolley-experience button:disabled { opacity:.6; cursor:wait; }\nbody.trolley-active #hud, body.trolley-active #hint, body.trolley-active #hotspot { visibility:hidden; }\n@media(max-width:700px) {\n  #menu-panel { padding:18px 12px; }\n  .book-shell { width:96vw; }\n  .book-toolbar { margin-bottom:12px; }\n  .menu-book { height:min(69vh,660px); min-height:440px; }\n  .book-page { padding:18px 16px 28px; }\n  .book-page h2 { font-size:25px; }\n  .book-page h3 { font-size:21px; }\n  .paired-food { grid-template-columns:1fr; gap:16px; margin:8px 0 auto; }\n  .paired-food .food-choice { display:grid; grid-template-columns:82px 1fr; gap:10px; align-items:center; }\n  .paired-food .food-name { font-size:19px; }\n  .book-body { font-size:13px; line-height:1.75; }\n  .book-caption { font-size:11px; }\n  .book-action { padding:10px 11px; font-size:13px; }\n  .book-bottom { margin-top:16px; }\n  .book-cover strong { font-size:36px; }\n  .book-order { margin:14px 0; padding:10px 0; }\n  .book-order strong { font-size:21px; }\n  .book-footnote { font-size:10px; }\n}\n@media(max-width:460px) {\n  .book-page { padding:16px 12px 28px; }\n  .book-page h2 { font-size:23px; }\n  .book-page h3 { font-size:20px; }\n  .book-caption { margin-bottom:6px; }\n  .paired-food .food-choice { display:block; }\n  .paired-food { grid-template-columns:1fr; gap:12px; }\n  .paired-food .food-photo { width:96px; margin:auto; }\n  .paired-food .food-name { font-size:18px; margin-top:2px; text-align:center; }\n  .paired-food .food-name small { display:none; }\n  .book-actions { padding-top:10px; gap:7px; }\n  .book-body { font-size:12px; margin:8px 0; }\n  .book-evidence { font-size:12px; }\n  .book-order .ink-mark { font-size:20px; margin-top:8px; }\n}\n@media(max-height:650px) and (min-width:701px) {\n  #menu-panel { padding:12px 24px; }\n  .book-shell { width:min(840px,88vw); }\n  .menu-book { height:72vh; min-height:340px; }\n  .book-page { padding:15px 25px 28px; }\n  .hero-food .food-photo { max-height:240px; }\n  .book-toolbar,.book-bottom { margin-top:6px; margin-bottom:6px; }\n  .book-page h2 { font-size:26px; }\n  .book-order { margin:10px 0; padding:10px 0; }\n}\n@media(prefers-reduced-motion:reduce) { .menu-book,.book-cover,.book-spread { transition:none; } .menu-book.turning .book-page-turn,.ink-mark { animation:none; } }\n\n#menu-panel { background:none; padding:0; pointer-events:none; perspective:none; }\n#menu-panel.show { display:block; }\n#game-book-toolbar { position:absolute; left:50%; bottom:20px; transform:translateX(-50%); width:max-content; max-width:calc(100vw - 32px); display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:8px; padding:10px 12px; background:#203528eb; color:#f4e7c7; border-radius:4px; pointer-events:auto; }\n#game-book-toolbar button { background:#efe2c4; border:0; color:#263d30; padding:9px 12px; border-radius:2px; font-size:13px; }\n#game-book-toolbar button:disabled { opacity:.4; cursor:default; }\n#game-book-toolbar button[hidden] { display:none; }\n#book-order { background:#f6dc9b !important; font-weight:600; box-shadow:0 0 0 1px #e4be67; }\n#order-experience { position:fixed; bottom:26px; left:50%; transform:translateX(-50%); z-index:16; width:min(640px,calc(100vw - 32px)); background:#f2e9d3; color:#2b3e2e; box-shadow:0 12px 32px #0c160f55; padding:18px 22px; border-radius:4px; }\n#order-experience[hidden] { display:none; }\n#order-experience h2 { margin:0 0 6px; font:24px/1.4 SimSun,serif; }\n#order-experience p { font-size:13px; line-height:1.7; margin:4px 0 12px; }\n#order-experience .trolley-buttons { display:flex; flex-wrap:wrap; gap:9px; }\n#order-experience .trolley-buttons button[hidden] { display:none; }\n#trolley-choices { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; margin:12px 0 16px; }\n#trolley-choices[hidden] { display:none; }\n#trolley-choices button { min-width:0; background:transparent; color:#263d30; border:1px solid #b1aa8f; border-radius:3px; padding:7px; font-size:13px; }\n#trolley-choices button[aria-pressed=\"true\"] { background:#d7dec6; border-color:#315c3b; box-shadow:inset 0 0 0 1px #315c3b; }\n#trolley-choices button small { display:block; margin-top:5px; opacity:.7; }\n#trolley-choices button:disabled { opacity:.4; cursor:default; }\n#trolley-experience .trolley-buttons button[hidden] { display:none; }\n#trolley-choices .food-photo { width:100%; max-width:100px; margin:0 auto 5px; }\n#trolley-experience.picking { left:auto; right:18px; bottom:18px; transform:none; width:350px; max-height:90vh; overflow:auto; padding:16px; }\n@media(max-width:700px) { #trolley-experience.picking { left:12px; right:12px; width:auto; max-height:43vh; bottom:12px; } #trolley-choices .food-photo { max-width:72px; } }\n#game-book-status { width:100%; text-align:center; font:15px SimSun,serif; }\n#game-book-hint { position:absolute; top:20px; left:50%; transform:translateX(-50%); margin:0; padding:8px 14px; width:max-content; max-width:calc(100vw - 32px); background:#203528df; color:#f4e7c7; font-size:12px; text-align:center; line-height:1.6; }\n#game-book-source { position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); width:min(440px,90vw); max-height:80vh; overflow:auto; background:#f0e5ca; color:#263d30; padding:24px; box-shadow:0 14px 34px #14241866; pointer-events:auto; border-radius:3px; }\n#game-book-source[hidden] { display:none; }\n#game-book-source h2 { font:25px/1.4 SimSun,serif; margin:0 0 16px; }\n#game-book-source p { font-size:14px; line-height:1.8; }\n#game-book-source a { color:#31583a; text-underline-offset:3px; }\n#game-book-source .source-actions { display:flex; flex-wrap:wrap; gap:10px; margin-top:20px; }\n#game-book-source button { background:#2c5038; color:#fff2d6; border:0; padding:10px 12px; border-radius:2px; }\n@media(max-width:600px) { #game-book-toolbar { bottom:12px; gap:7px; } #game-book-hint { top:12px; } #game-book-toolbar button { padding:10px; } }\n";style.textContent=style.textContent.replaceAll('assets/dim-sum-atlas.png',window.TEA_ASSET_URLS['assets/dim-sum-atlas.png']);document.head.appendChild(style);

window.TEAHOUSE_LAYOUT = {
  "bounds": {
    "minX": -0.92,
    "maxX": 4.64,
    "minZ": -5.78,
    "maxZ": 1.88
  },
  "spawn": [
    -0.82,
    1.62,
    1.83
  ],
  "yaw": -20,
  "pitch": -4,
  "menuPos": [
    0.35999999195337296,
    0.8372973847389221,
    0.6500000208616257
  ],
  "colliders": [
    {
      "name": "table_set_1",
      "minX": -0.2672731280326843,
      "maxX": 0.7472311854362488,
      "minZ": -0.05725380778312683,
      "maxZ": 0.9572616815567017,
      "shape": "circle",
      "centerX": 0.23997902870178223,
      "centerZ": 0.4500039368867874,
      "radius": 0.5072577446699142
    },
    {
      "name": "table_set_2",
      "minX": 2.8927268981933594,
      "maxX": 3.907231330871582,
      "minZ": -0.05725380778312683,
      "maxZ": 0.9572616815567017,
      "shape": "circle",
      "centerX": 3.3999791145324707,
      "centerZ": 0.4500039368867874,
      "radius": 0.5072577446699142
    },
    {
      "name": "table_set_3",
      "minX": -0.2672731280326843,
      "maxX": 0.7472311854362488,
      "minZ": -2.757253885269165,
      "maxZ": -1.7427383661270142,
      "shape": "circle",
      "centerX": 0.23997902870178223,
      "centerZ": -2.2499961256980896,
      "radius": 0.5072577595710754
    },
    {
      "name": "table_set_4",
      "minX": 2.8927268981933594,
      "maxX": 3.907231330871582,
      "minZ": -2.757253885269165,
      "maxZ": -1.7427383661270142,
      "shape": "circle",
      "centerX": 3.3999791145324707,
      "centerZ": -2.2499961256980896,
      "radius": 0.5072577595710754
    },
    {
      "name": "table_set_5",
      "minX": -0.2672731280326843,
      "maxX": 0.7472311854362488,
      "minZ": -5.507253646850586,
      "maxZ": -4.492738246917725,
      "shape": "circle",
      "centerX": 0.23997902870178223,
      "centerZ": -4.999995946884155,
      "radius": 0.5072576999664307
    },
    {
      "name": "table_set_6",
      "minX": 2.8927268981933594,
      "maxX": 3.907231330871582,
      "minZ": -5.507253646850586,
      "maxZ": -4.492738246917725,
      "shape": "circle",
      "centerX": 3.3999791145324707,
      "centerZ": -4.999995946884155,
      "radius": 0.5072576999664307
    },
    {
      "name": "chair_set_1",
      "minX": -0.013753307983279228,
      "maxX": 0.49330005049705505,
      "minZ": 0.8493142127990723,
      "maxZ": 1.491618275642395
    },
    {
      "name": "chair.001_set_1",
      "minX": -0.01330004632472992,
      "maxX": 0.49375325441360474,
      "minZ": -0.5916181802749634,
      "maxZ": 0.050685882568359375
    },
    {
      "name": "chair.002_set_1",
      "minX": -0.8016183376312256,
      "maxX": -0.1593140959739685,
      "minZ": 0.1962466686964035,
      "maxZ": 0.7033001184463501
    },
    {
      "name": "chair.003_set_1",
      "minX": 0.6393140554428101,
      "maxX": 1.2816182374954224,
      "minZ": 0.19669990241527557,
      "maxZ": 0.7037533521652222
    },
    {
      "name": "chair_set_2",
      "minX": 3.146246910095215,
      "maxX": 3.6533000469207764,
      "minZ": 0.8493142127990723,
      "maxZ": 1.491618275642395
    },
    {
      "name": "chair.001_set_2",
      "minX": 3.146700143814087,
      "maxX": 3.6537532806396484,
      "minZ": -0.5916181802749634,
      "maxZ": 0.050685882568359375
    },
    {
      "name": "chair.002_set_2",
      "minX": 2.358381748199463,
      "maxX": 3.000685930252075,
      "minZ": 0.1962466686964035,
      "maxZ": 0.7033001184463501
    },
    {
      "name": "chair.003_set_2",
      "minX": 3.799314022064209,
      "maxX": 4.441617965698242,
      "minZ": 0.19669990241527557,
      "maxZ": 0.7037533521652222
    },
    {
      "name": "chair_set_3",
      "minX": -0.013753307983279228,
      "maxX": 0.49330005049705505,
      "minZ": -1.8506858348846436,
      "maxZ": -1.2083817720413208
    },
    {
      "name": "chair.001_set_3",
      "minX": -0.01330004632472992,
      "maxX": 0.49375325441360474,
      "minZ": -3.2916183471679688,
      "maxZ": -2.6493141651153564
    },
    {
      "name": "chair.002_set_3",
      "minX": -0.8016183376312256,
      "maxX": -0.1593140959739685,
      "minZ": -2.503753423690796,
      "maxZ": -1.9966999292373657
    },
    {
      "name": "chair.003_set_3",
      "minX": 0.6393140554428101,
      "maxX": 1.2816182374954224,
      "minZ": -2.503300189971924,
      "maxZ": -1.9962466955184937
    },
    {
      "name": "chair_set_4",
      "minX": 3.146246910095215,
      "maxX": 3.6533000469207764,
      "minZ": -1.8506858348846436,
      "maxZ": -1.2083817720413208
    },
    {
      "name": "chair.001_set_4",
      "minX": 3.146700143814087,
      "maxX": 3.6537532806396484,
      "minZ": -3.2916183471679688,
      "maxZ": -2.6493141651153564
    },
    {
      "name": "chair.002_set_4",
      "minX": 2.358381748199463,
      "maxX": 3.000685930252075,
      "minZ": -2.503753423690796,
      "maxZ": -1.9966999292373657
    },
    {
      "name": "chair.003_set_4",
      "minX": 3.799314022064209,
      "maxX": 4.441617965698242,
      "minZ": -2.503300189971924,
      "maxZ": -1.9962466955184937
    },
    {
      "name": "chair_set_5",
      "minX": -0.013753307983279228,
      "maxX": 0.49330005049705505,
      "minZ": -4.600686073303223,
      "maxZ": -3.9583818912506104
    },
    {
      "name": "chair.001_set_5",
      "minX": -0.01330004632472992,
      "maxX": 0.49375325441360474,
      "minZ": -6.0416178703308105,
      "maxZ": -5.399313926696777
    },
    {
      "name": "chair.002_set_5",
      "minX": -0.8016183376312256,
      "maxX": -0.1593140959739685,
      "minZ": -5.253753185272217,
      "maxZ": -4.746699810028076
    },
    {
      "name": "chair.003_set_5",
      "minX": 0.6393140554428101,
      "maxX": 1.2816182374954224,
      "minZ": -5.253300189971924,
      "maxZ": -4.746246814727783
    },
    {
      "name": "chair_set_6",
      "minX": 3.146246910095215,
      "maxX": 3.6533000469207764,
      "minZ": -4.600686073303223,
      "maxZ": -3.9583818912506104
    },
    {
      "name": "chair.001_set_6",
      "minX": 3.146700143814087,
      "maxX": 3.6537532806396484,
      "minZ": -6.0416178703308105,
      "maxZ": -5.399313926696777
    },
    {
      "name": "chair.002_set_6",
      "minX": 2.358381748199463,
      "maxX": 3.000685930252075,
      "minZ": -5.253753185272217,
      "maxZ": -4.746699810028076
    },
    {
      "name": "chair.003_set_6",
      "minX": 3.799314022064209,
      "maxX": 4.441617965698242,
      "minZ": -5.253300189971924,
      "maxZ": -4.746246814727783
    },
    {
      "name": "dim_sum_cart",
      "minX": 0.8400000000000001,
      "maxX": 1.76,
      "minZ": -1.35,
      "maxZ": -0.65
    },
    {
      "name": "tea_cabinet",
      "minX": 0.12,
      "maxX": 2.88,
      "minZ": -6.55,
      "maxZ": -5.86
    },
    {
      "name": "plant_front",
      "minX": 4.15,
      "maxX": 4.9,
      "minZ": 1.1,
      "maxZ": 1.9
    }
  ],
  "lamps": [
    [
      1.3,
      2.39,
      0.4
    ],
    [
      1.3,
      2.39,
      -2.4
    ],
    [
      1.3,
      2.39,
      -5.2
    ]
  ],
  "tableTopY": 0.7739970684051514,
  "interactiveTable": {
    "x": 0.23999999463558197,
    "z": 0.45000001788139343
  },
  "asset": "../output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.glb",
  "playerRadius": 0.18
};


// Shared identities for printed menu, trolley contents and delivered dishes.
window.TEA_FOODS = [
  {id:'har-gow', name:'水晶虾饺', short:'虾饺', unit:'笼', container:'steamer'},
  {id:'siu-mai', name:'干蒸烧卖', short:'烧卖', unit:'笼', container:'steamer'},
  {id:'char-siu-bao', name:'蜜汁叉烧包', short:'叉烧包', unit:'笼', container:'steamer'},
  {id:'cheung-fun', name:'鲜虾肠粉', short:'肠粉', unit:'笼', container:'steamer'},
  {id:'turnip-cake', name:'香煎萝卜糕', short:'萝卜糕', unit:'笼', container:'steamer'},
  {id:'egg-tart', name:'酥皮蛋挞', short:'蛋挞', unit:'笼', container:'steamer'}
];


window.TEA_FOOD_MODEL_DATA=[
  {
    "id": "har-gow",
    "name": "虾饺",
    "source": "Hi3D虾饺.glb",
    "file": "har-gow.glb",
    "sourceTriangles": 1979679,
    "runtimeTriangles": 48000,
    "width": 0.265,
    "height": 0.11473229561644854,
    "bytes": 6057136,
    "stackTriangles": 3000,
    "axisCorrection": [
      0.09953803569078445,
      -0.1713983714580536,
      0.9801605939865112
    ],
    "url": "../output/steamer-runtime-v2/har-gow.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  },
  {
    "id": "siu-mai",
    "name": "烧卖",
    "source": "Hi3D烧卖.glb",
    "file": "siu-mai.glb",
    "sourceTriangles": 1973756,
    "runtimeTriangles": 47999,
    "width": 0.265,
    "height": 0.09786536061616292,
    "bytes": 6020680,
    "stackTriangles": 3000,
    "axisCorrection": [
      0.022103503346443176,
      -0.379740446805954,
      0.9248289465904236
    ],
    "url": "../output/steamer-runtime-v2/siu-mai.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  },
  {
    "id": "char-siu-bao",
    "name": "叉烧包",
    "source": "Hi3D叉烧包.glb",
    "file": "char-siu-bao.glb",
    "sourceTriangles": 1972670,
    "runtimeTriangles": 48000,
    "width": 0.265,
    "height": 0.13255802152877488,
    "bytes": 5987140,
    "stackTriangles": 3000,
    "axisCorrection": [
      0.007662252523005009,
      -0.09831288456916809,
      0.9951260685920715
    ],
    "url": "../output/steamer-runtime-v2/char-siu-bao.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  },
  {
    "id": "cheung-fun",
    "name": "肠粉",
    "source": "Hi3D肠粉.glb",
    "file": "cheung-fun.glb",
    "sourceTriangles": 1970114,
    "runtimeTriangles": 48000,
    "width": 0.265,
    "height": 0.09982042980348309,
    "bytes": 5997276,
    "stackTriangles": 3000,
    "axisCorrection": [
      0.05880703404545784,
      -0.04836020991206169,
      0.9970973134040833
    ],
    "url": "../output/steamer-runtime-v2/cheung-fun.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  },
  {
    "id": "turnip-cake",
    "name": "萝卜糕",
    "source": "Hi3D萝卜糕.glb",
    "file": "turnip-cake.glb",
    "sourceTriangles": 1975330,
    "runtimeTriangles": 48000,
    "width": 0.265,
    "height": 0.09926272205578877,
    "bytes": 6114992,
    "stackTriangles": 3000,
    "axisCorrection": [
      0.009650534018874168,
      -0.3505335748195648,
      0.9365004301071167
    ],
    "url": "../output/steamer-runtime-v2/turnip-cake.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  },
  {
    "id": "egg-tart",
    "name": "蛋挞",
    "source": "Hi3D蛋挞.glb",
    "file": "egg-tart.glb",
    "sourceTriangles": 1976024,
    "runtimeTriangles": 48000,
    "width": 0.265,
    "height": 0.09678131282588659,
    "bytes": 6012544,
    "stackTriangles": 3000,
    "axisCorrection": [
      -0.001411472330801189,
      0.46304845809936523,
      0.8863318562507629
    ],
    "url": "../output/steamer-runtime-v2/egg-tart.glb",
    "assembledBodyHeight": 0.085,
    "assembledBasketHeight": 0.095,
    "assembledDiameter": 0.236,
    "assembledStackStep": 0.094
  }
];


// Full steamer-and-food GLBs made by the user; source files remain untouched.
window.loadFoodPropFactory=async function(app,sceneRoot,onProgress){
  var pc=window.pc,foods=window.TEA_FOODS,data=window.TEA_FOOD_MODEL_DATA,loaded=0;
  var resources=await Promise.all(data.map(function(meta){return new Promise(function(resolve,reject){
    var known=app.assets.get((window.TEA_ASSET_IDS||{})[meta.url]);
    if(known&&known.resource){loaded++;if(onProgress)onProgress(loaded,data.length);resolve(known.resource);return;}
    var url=(window.TEA_ASSET_URLS||{})[meta.url]||encodeURI(meta.url);
    app.assets.loadFromUrl(url,'container',function(err,asset){
      if(err){reject(new Error(foods[data.indexOf(meta)].name+'模型加载失败：'+err));return;}
      loaded++;if(onProgress)onProgress(loaded,data.length);resolve(asset.resource);
    });
  });}));
  var lidSource=sceneRoot.findByName('cart_steamer_lid_0'),serial=0;
  var diameter=.215,bodyHeight=.085,height=.095;
  var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(.56,.36,.17);bamboo.emissive.set(.035,.022,.008);bamboo.shininess=25;bamboo.cull=pc.CULLFACE_NONE;bamboo.update();
  function ringMesh(profile){
    var positions=[],normals=[],indices=[],segments=64,length=profile.length;
    for(var i=0;i<=segments;i++)for(var j=0;j<length;j++){
      var angle=i*Math.PI*2/segments,a=profile[(j+length-1)%length],b=profile[(j+1)%length],dr=b[0]-a[0],dy=b[1]-a[1],n=Math.hypot(dr,dy)||1;
      positions.push(Math.cos(angle)*profile[j][0],profile[j][1],Math.sin(angle)*profile[j][0]);normals.push(Math.cos(angle)*dy/n,-dr/n,Math.sin(angle)*dy/n);
      if(i<segments){var next=(j+1)%length,k=i*length+j,m=i*length+next;indices.push(k,m,k+length,m,m+length,k+length);}
    }
    var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(positions);mesh.setNormals(normals);mesh.setIndices(indices);mesh.update(pc.PRIMITIVE_TRIANGLES);return mesh;
  }
  var rimMesh=ringMesh([[.105,.083],[.113,.083],[.118,.086],[.118,.092],[.114,.095],[.105,.095],[.102,.091],[.102,.086]]);
  var footMesh=ringMesh([[.100,0],[.104,0],[.107,.003],[.107,.013],[.103,.016],[.100,.013]]);
  function addBand(root,name,mesh){var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(mesh,bamboo)],castShadows:false});root.addChild(e);}
  function create(index,withLid){
    var root=new pc.Entity('Food_'+foods[index].id+'_'+(++serial));root.foodIndex=index;root.height=height;root.diameter=.236;
    var model=resources[index].instantiateRenderEntity();root.addChild(model);model.name='User_steamer_model';
    model.setLocalScale(diameter/data[index].width,bodyHeight/data[index].height,diameter/data[index].width);model.setLocalPosition(0,.008,0);
    addBand(root,'Overhanging_steamer_rim',rimMesh);addBand(root,'Inset_nesting_base',footMesh);
    function quality(high){(function visit(e){
      if(e.name.indexOf('Full_detail')===0)e.enabled=high;
      if(e.name.indexOf('Stack_detail')===0)e.enabled=!high;
      if(e.render){e.render.castShadows=false;e.render.receiveShadows=true;if(window.TEA_MATERIAL_BINDINGS)e.render.meshInstances.forEach(function(mi,i){var asset=app.assets.get(window.TEA_MATERIAL_BINDINGS.foods[index][i]);if(asset&&asset.resource)mi.material=asset.resource;});}
      e.children.forEach(visit);
    })(model);root.detail=high?'high':'stack';}
    root.setHighDetail=function(value){quality(value);};quality(true);
    var lid=null;
    function ensureLid(){if(lid||!lidSource)return;
      lid=lidSource.clone();lid.name='Movable_bamboo_lid';lid.enabled=true;root.addChild(lid);
      lid.setLocalScale(diameter/.26,1,diameter/.26);lid.setLocalPosition(0,height+.008,0);
      if(lid.render)lid.render.castShadows=false;
    }
    root.ensureLid=ensureLid;if(withLid)ensureLid();
    root.setLidOpen=function(progress){if(lid&&lid.parent===root){
      var y=height+.008,z=0,side=index>=3?1:-1,lower=.338-root.getPosition().y;
      if(progress<.2)y+=.09*progress/.2;
      else if(progress<.45){y+=.09;z=side*.35*(progress-.2)/.25;}
      else if(progress<.8){y=(y+.09)+(lower-y-.09)*(progress-.45)/.35;z=side*.35;}
      else{y=lower;z=side*.35*(1-(progress-.8)/.2);}
      lid.enabled=true;lid.setLocalPosition(0,y,z);lid.setLocalEulerAngles(0,0,0);
    }};
    root.parkLid=function(parent){
      if(!lid||lid.parent!==root)return null;
      var p=lid.getPosition().clone(),q=lid.getRotation().clone(),s=lid.getLocalScale().clone();parent.addChild(lid);lid.setPosition(p);lid.setRotation(q);lid.setLocalScale(s);var parked=lid;lid=null;return parked;
    };
    root.meshes=function(){var result=[];(function visit(e){if(!e.enabled)return;if(e.render)result.push.apply(result,e.render.meshInstances);e.children.forEach(visit);})(model);return result;};
    root.hasPhysicalFood=true;return root;
  }
  return{create:create,diameter:.236,height:height,resources:resources};
};

window.createSteamerStacks=function(app,factory,count){
  var stacks=[],step=factory.height-.001;
  window.TEA_FOODS.forEach(function(food,index){
    var root=new pc.Entity('Trolley_stack_'+food.id);app.root.addChild(root);
    root.setPosition(1.30+(index%3-1)*.24,.802,-1+(Math.floor(index/3)-.5)*.244);
    var stack={root:root,index:index,items:[],parkedLids:[]};
    for(var level=0;level<count;level++){
      var item=factory.create(index,level===count-1);root.addChild(item);item.setLocalPosition(0,level*step,0);item.setHighDetail(true);stack.items.push(item);
    }stacks.push(stack);
  });
  function top(index){var items=stacks[index].items;return items[items.length-1]||null;}
  return{
    stacks:stacks,top:top,counts:function(){return stacks.map(function(s){return s.items.length;});},
    open:function(progress){stacks.forEach(function(s){var item=top(s.index);if(item)item.setLidOpen(progress);});},
    take:function(index){
      var s=stacks[index],item=top(index);if(!item)return null;
      var lid=item.parkLid(app.root);if(lid)s.parkedLids.push(lid);
      var position=item.getPosition().clone(),rotation=item.getRotation().clone();
      s.items.pop();app.root.addChild(item);item.setPosition(position);item.setRotation(rotation);item.setHighDetail(true);
      if(top(index))top(index).setHighDetail(true);return item;
    },
    returnItem:function(index,item){
      var s=stacks[index],previous=top(index);if(previous)previous.setHighDetail(true);
      s.root.addChild(item);item.setLocalPosition(0,s.items.length*step,0);item.setLocalEulerAngles(0,0,0);item.setHighDetail(true);s.items.push(item);
    },
    close:function(){stacks.forEach(function(s){s.parkedLids.forEach(function(lid){lid.destroy();});s.parkedLids=[];var item=top(s.index);if(item){item.ensureLid();item.setLidOpen(0);}});},
    diagnostics:function(){return stacks.map(function(s){var item=top(s.index);return{index:s.index,count:s.items.length,topId:item&&item.getGuid(),topPosition:item&&[item.getPosition().x,item.getPosition().y,item.getPosition().z],physical:!!item&&item.hasPhysicalFood};});}
  };
};


/* A camera-held physical book: meshes, hinged hard cover, curved turning leaves and ray-picked pages. */
window.createTeaMenu3D = function (app, camera, menuPosition) {
  'use strict';
  var pc = window.pc, panel = document.getElementById('menu-panel');
  // First-person props have their own depth pass. World furniture can never cut through a held book.
  var bookLayer=new pc.Layer({name:'Held book foreground'});app.scene.layers.push(bookLayer);
  var bookCamera=new pc.Entity('Held_book_camera');camera.addChild(bookCamera);
  bookCamera.addComponent('camera',{priority:10,layers:[bookLayer.id],clearColorBuffer:false,clearDepthBuffer:true,
    nearClip:.03,farClip:5,fov:camera.camera.fov,toneMapping:pc.TONEMAP_ACES,gammaCorrection:pc.GAMMA_SRGB});bookCamera.enabled=false;
  var keyLight=new pc.Entity('Book_reading_light');bookCamera.addChild(keyLight);
  keyLight.addComponent('light',{type:'directional',intensity:.65,color:new pc.Color(1,.94,.82),castShadows:false,layers:[bookLayer.id]});keyLight.setLocalEulerAngles(25,-25,0);
  var root = new pc.Entity('Held_menu_3D'), spreadRoot = new pc.Entity('Opened_paper_block');
  camera.addChild(root); root.addChild(spreadRoot); root.enabled = false;
  var w=.59,h=.82, selected=-1, evidenceIndex=0, spread=0, mode='catalog', ordered=false, active=false, clock=0;
  var flipTime=-1, flipDirection=1, pending=null, tiltX=-9, tiltY=-6, photoImage=null, loaded=false, requestedEvidence=false, closing=false, zoom=1;
  var pickupStart=new pc.Vec3(0,-.4,-1.4);
  var ray=new pc.Ray(), inv=new pc.Mat4(), localHit=new pc.Vec3(), worldHit=new pc.Vec3();
  var zoneSets=[[],[]], pageMaterials=[], pageTextures=[], pageCanvases=[];
  var temporaryTextures=[];
  var foods=window.TEA_FOODS;
  var f=foods.map(function(food){return[food.name,food.short];});
  var toolbar=document.getElementById('game-book-toolbar'), hint=document.getElementById('game-book-hint');
  var sourcePanel=document.getElementById('game-book-source');
  var pageButton=document.getElementById('book-next'), prevButton=document.getElementById('book-previous');
  var orderButton=document.getElementById('book-order'), catalogButton=document.getElementById('book-catalog');
  var trolleyButton=document.getElementById('book-trolley');
  var gold=new pc.StandardMaterial(); gold.diffuse.set(.57,.39,.13); gold.metalness=.65;gold.useMetalness=true;gold.shininess=60;gold.update();
  var green=new pc.StandardMaterial();green.diffuse.set(.065,.14,.09);green.shininess=35;green.update();
  var paper=new pc.StandardMaterial();paper.diffuse.set(.73,.67,.51);paper.shininess=4;paper.update();

  function box(name,parent,x,y,z,sx,sy,sz,material) {
    var e=new pc.Entity(name);e.addComponent('render',{type:'box',material:material,layers:[bookLayer.id],castShadows:false,receiveShadows:false});
    e.setLocalPosition(x,y,z);e.setLocalScale(sx,sy,sz);parent.addChild(e);return e;
  }
  function canvasTexture(canvas) {
    var t=new pc.Texture(app.graphicsDevice,{width:canvas.width,height:canvas.height,mipmaps:true,minFilter:pc.FILTER_LINEAR_MIPMAP_LINEAR,magFilter:pc.FILTER_LINEAR,flipY:false});
    t.anisotropy=4;t.setSource(canvas);return t;
  }
  function printMaterial(texture) {
    var m=new pc.StandardMaterial();m.diffuseMap=texture;m.emissiveMap=texture;m.emissive.set(.42,.42,.42);m.shininess=5;m.cull=pc.CULLFACE_NONE;m.update();return m;
  }
  function leafMesh(width,height) {
    var p=[],n=[],uv=[],idx=[],cols=32,rows=8;
    for(var iy=0;iy<=rows;iy++)for(var ix=0;ix<=cols;ix++){
      var s=ix/cols,t=iy/rows;p.push(s*width,(t-.5)*height,.006*Math.sin(s*Math.PI));n.push(0,0,1);uv.push(s,1-t);
    }
    for(var y=0;y<rows;y++)for(var x=0;x<cols;x++){var a=y*(cols+1)+x;idx.push(a,a+1,a+cols+1,a+1,a+cols+2,a+cols+1);}
    var m=new pc.Mesh(app.graphicsDevice);m.setPositions(p);m.setNormals(n);m.setUvs(0,uv);m.setIndices(idx);m.update(pc.PRIMITIVE_TRIANGLES);return m;
  }
  function surface(name,parent,x,z,material) {
    var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(leafMesh(w,h),material)],layers:[bookLayer.id],castShadows:false,receiveShadows:false});e.setLocalPosition(x,0,z);parent.addChild(e);return e;
  }
  var leftGroup=new pc.Entity('Left_cover_and_pages');spreadRoot.addChild(leftGroup);
  box('Left_hard_cover',leftGroup,-w/2,0,-.020,w+.025,h+.035,.019,green);
  box('Left_paper_edges',leftGroup,-w/2,0,-.005,w-.005,h-.008,.020,paper);
  box('Right_hard_cover',root,w/2,0,-.020,w+.025,h+.035,.019,green);
  box('Right_paper_edges',root,w/2,0,-.005,w-.005,h-.008,.020,paper);
  box('Rounded_spine',root,0,0,-.025,.045,h+.035,.045,green);
  for(var sign of [-1,1])for(var sy of [-1,1])box('Brass_cover_corner',spreadRoot,sign*(w-.014),sy*(h/2-.012),-.014,.025,.04,.012,gold);
  for(var side=0;side<2;side++){
    var c=document.createElement('canvas');c.width=1024;c.height=1440;pageCanvases.push(c);
    var tex=canvasTexture(c);pageTextures.push(tex);var mat=printMaterial(tex);pageMaterials.push(mat);
    surface(side?'Right_printed_page':'Left_printed_page',side?root:leftGroup,side?0:-w,.014,mat);
    // The stacked paper edges remain real geometry when the book is tilted.
    for(var j=0;j<4;j++)box('Layered_paper_edge',side?root:leftGroup,(side?1:-1)*w/2,0,-.013+j*.004,w-.006,h-.004,.001,paper);
  }
  var coverHinge=new pc.Entity('Front_cover_hinge');coverHinge.setLocalPosition(0,0,.020);root.addChild(coverHinge);
  box('Leather_front_cover',coverHinge,w/2,0,0,w+.018,h+.03,.022,green);
  var coverCanvas=document.createElement('canvas');coverCanvas.width=768;coverCanvas.height=1024;
  var cx=coverCanvas.getContext('2d');cx.fillStyle='#1b3928';cx.fillRect(0,0,768,1024);
  for(var k=0;k<2600;k++){cx.fillStyle=k%2?'#254530':'#173323';cx.fillRect((k*193)%768,(k*397)%1024,2,2);}
  cx.strokeStyle='#b19859';cx.lineWidth=3;cx.strokeRect(35,35,698,954);cx.lineWidth=1;cx.strokeRect(48,48,672,928);
  cx.fillStyle='#d7bf81';cx.textAlign='center';cx.font='72px SimSun';['胡','闹','茶','楼'].forEach(function(t,i){cx.fillText(t,384,280+i*118);});
  cx.font='28px SimSun';cx.fillText('一 盅 两 件',384,860);cx.font='18px SimSun';cx.fillText('点 心 雅 集',384,916);
  var coverTexture=canvasTexture(coverCanvas),coverMaterial=printMaterial(coverTexture);coverMaterial.emissive.set(.12,.12,.12);coverMaterial.shininess=25;coverMaterial.update();
  surface('Gold_lettered_cover',coverHinge,0,.013,coverMaterial);
  var turningHinge=new pc.Entity('Turning_leaf_hinge');turningHinge.setLocalPosition(0,0,.025);root.addChild(turningHinge);
  var turningMaterial=printMaterial(pageTextures[1]);
  turningMaterial.cull=pc.CULLFACE_BACK;turningMaterial.update();
  var turningLeaf=surface('Flexible_turning_leaf',turningHinge,0,0,turningMaterial);turningHinge.enabled=false;
  var backMaterial=printMaterial(pageTextures[0]);backMaterial.cull=pc.CULLFACE_FRONT;backMaterial.twoSidedLighting=false;backMaterial.update();
  var turningBack=surface('Turning_leaf_printed_back',turningHinge,0,-.0006,backMaterial),backUV=[];
  for(var by=0;by<=8;by++)for(var bx=0;bx<=32;bx++)backUV.push(1-bx/32,1-by/8);
  turningBack.render.meshInstances[0].mesh.setUvs(0,backUV);turningBack.render.meshInstances[0].mesh.update(pc.PRIMITIVE_TRIANGLES);

  function atlas(ctx,index,x,y,size) {
    if(!photoImage)return;
    var cell=photoImage.width/3,cellH=photoImage.height/2;
    ctx.save();ctx.beginPath();ctx.ellipse(x+size/2,y+size/2,size*.49,size*.49,0,0,Math.PI*2);ctx.clip();
    ctx.drawImage(photoImage,(index%3)*cell,Math.floor(index/3)*cellH,cell,cellH,x,y,size,size);ctx.restore();
  }
  function pageBase(ctx,side) {
    ctx.fillStyle='#eee1c4';ctx.fillRect(0,0,1024,1440);
    var g=ctx.createLinearGradient(side?0:1024,0,side?155:869,0);g.addColorStop(0,'#ad9b76');g.addColorStop(1,'#eee1c4');ctx.fillStyle=g;ctx.fillRect(side?0:869,0,155,1440);
    ctx.strokeStyle='#9d7d42';ctx.lineWidth=2;ctx.strokeRect(47,45,930,1345);ctx.lineWidth=1;ctx.strokeRect(56,54,912,1327);
    ctx.textAlign='center';ctx.fillStyle='#5b3a21';ctx.font='28px SimSun';ctx.fillText('胡 闹 茶 楼',512,116);
    ctx.font='22px SimSun';ctx.fillText('—  '+(spread*2+side+1)+'  —',512,1350);
    zoneSets[side]=[];
  }
  function text(ctx,value,x,y,width,lineHeight) {
    var line='';for(var letter of value){if(ctx.measureText(line+letter).width>width){ctx.fillText(line,x,y);line=letter;y+=lineHeight;}else line+=letter;}if(line)ctx.fillText(line,x,y);return y+lineHeight;
  }
  function picture(ctx,side,index,x,y,size,titleY) {
    atlas(ctx,index,x,y,size);ctx.fillStyle='#4d321f';ctx.textAlign='center';ctx.font='47px SimSun';ctx.fillText(f[index][0],x+size/2,titleY);
    ctx.font='25px SimSun';ctx.fillStyle='#716044';ctx.fillText(index<3?'蒸笼点心 · 一份':'茶楼小点 · 一份',x+size/2,titleY+45);
    if(index===selected){ctx.strokeStyle='#98452b';ctx.lineWidth=8;ctx.strokeRect(x+size-70,y+18,48,48);ctx.beginPath();ctx.moveTo(x+size-62,y+41);ctx.lineTo(x+size-49,y+55);ctx.lineTo(x+size-29,y+29);ctx.stroke();}
    zoneSets[side].push({x:x,y:y,w:size,h:titleY+60-y,index:index});
  }
  function render() {
    for(var side=0;side<2;side++){
      var c=pageCanvases[side],ctx=c.getContext('2d');pageBase(ctx,side);
      if(mode==='catalog') {
        if(!side){ctx.font='65px SimSun';ctx.fillStyle='#4d321f';ctx.fillText(spread?'煎点与甜点':'茗香茶点',512,233);picture(ctx,side,spread*3,104,340,816,1235);}
        else{picture(ctx,side,spread*3+1,240,188,548,754);picture(ctx,side,spread*3+2,240,820,430,1270);}
      } else if(mode==='dish') {
        if(!side){ctx.font='62px SimSun';ctx.fillText(f[selected][0],512,230);picture(ctx,side,selected,104,340,816,1235);}
        else {
          ctx.font='64px SimSun';ctx.fillText('请添一味',512,240);ctx.font='29px SimSun';ctx.fillText('第 八 桌',512,322);
          ctx.textAlign='left';ctx.font='50px SimSun';ctx.fillText(f[selected][1],130,520);ctx.textAlign='right';ctx.fillText('壹 份',890,520);
          ctx.strokeStyle='#9e8c65';ctx.beginPath();ctx.moveTo(130,565);ctx.lineTo(890,565);ctx.stroke();
          ctx.save();ctx.translate(735,716);ctx.rotate(-.11);ctx.strokeStyle=ordered?'#a64d33':'#8a7955';ctx.lineWidth=4;ctx.strokeRect(-120,-75,240,150);ctx.font='53px SimSun';ctx.textAlign='center';ctx.fillStyle=ordered?'#a64d33':'#8a7955';ctx.fillText(ordered?'已记单':'未记单',0,18);ctx.restore();
          ctx.fillStyle='#655235';ctx.textAlign='center';ctx.font='30px SimSun';ctx.fillText(ordered?'再到推车边，试一次选点心。':'轻点这页，记下一份。',512,1040);
          zoneSets[1].push({x:80,y:350,w:860,h:850,action:'order'});
        }
      } else {
        if(!side){ctx.font='62px SimSun';ctx.fillText('另一种点法',512,230);picture(ctx,side,evidenceIndex,104,340,816,1235);}
        else {ctx.font='60px SimSun';ctx.fillText('推车还在今天',512,240);ctx.textAlign='left';ctx.font='35px SimSun';ctx.fillStyle='#4d3c25';text(ctx,'香港旅发局介绍：大会堂美心皇宫平日提供单点菜单，周末还有推车点心。',130,410,760,62);text(ctx,'两种选择方式，今天仍可并存。',130,795,760,62);ctx.font='27px SimSun';text(ctx,'这条资料没有证明所有茶楼都按统一顺序演变。',130,1060,760,47);}
      }
      pageTextures[side].setSource(c);
    }
    orderButton.hidden=mode!=='catalog'||selected<0;trolleyButton.hidden=true;catalogButton.hidden=mode==='catalog';
    orderButton.textContent=selected>=0?'确认点单：'+foods[selected].short+'一'+foods[selected].unit:'确认点单';
    document.getElementById('book-evidence').hidden=mode!=='evidence';
    pageButton.disabled=mode!=='catalog'||spread===1;prevButton.disabled=mode==='catalog'&&spread===0;
    hint.textContent=mode==='catalog'?(selected>=0?'已选'+foods[selected].short+'一'+foods[selected].unit+'。确认点单后，看它上桌。':'挑一份想吃的点心：直接点图片。还可以翻页看更多。'):'你已经试过两种点法。现在可以回看线索和原文。';
    document.getElementById('game-book-status').textContent=mode==='catalog'?(selected>=0?'已选：'+foods[selected].name:'第 1 步 · 选你喜欢的点心'):'体验完成 · 回看两种点法';
  }
  function setPrint(material,texture){material.diffuseMap=texture;material.emissiveMap=texture;material.update();}
  function restorePrintedPages(){
    setPrint(pageMaterials[0],pageTextures[0]);setPrint(pageMaterials[1],pageTextures[1]);
    turningHinge.enabled=false;setPrint(turningMaterial,pageTextures[1]);setPrint(backMaterial,pageTextures[0]);
    temporaryTextures.forEach(function(t){t.destroy();});temporaryTextures=[];
  }
  function snapshot(index){var c=document.createElement('canvas');c.width=1024;c.height=1440;c.getContext('2d').drawImage(pageCanvases[index],0,0);return canvasTexture(c);}
  function flip(action,direction) {
    if(flipTime>=0)return;
    if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){action();render();return;}
    var oldLeft=snapshot(0),oldRight=snapshot(1);temporaryTextures=[oldLeft,oldRight];
    action();render();flipDirection=direction||1;flipTime=0;turningHinge.enabled=true;
    if(flipDirection>0){setPrint(pageMaterials[0],oldLeft);setPrint(pageMaterials[1],pageTextures[1]);setPrint(turningMaterial,oldRight);setPrint(backMaterial,pageTextures[0]);}
    else{setPrint(pageMaterials[0],pageTextures[0]);setPrint(pageMaterials[1],oldRight);setPrint(turningMaterial,pageTextures[1]);setPrint(backMaterial,oldLeft);}
    turningHinge.setLocalEulerAngles(0,flipDirection>0?0:-180,0);
    orderButton.disabled=true;prevButton.disabled=true;pageButton.disabled=true;
    hint.textContent='正在翻页，落页后再选点心。';
  }
  function next(delta) {
    if(mode!=='catalog'){flip(function(){mode='catalog';},delta);return;}
    if(spread+delta<0||spread+delta>1)return;flip(function(){spread+=delta;},delta);
  }
  prevButton.onclick=function(){next(-1);};pageButton.onclick=function(){next(1);};
  catalogButton.onclick=function(){flip(function(){mode='catalog';});};
  orderButton.onclick=function(){
    if(selected<0)return;
    ordered=true;document.dispatchEvent(new CustomEvent('teahouse:menu-order',{detail:{index:selected}}));
  };
  trolleyButton.onclick=function(){document.dispatchEvent(new CustomEvent('teahouse:trolley'));};
  document.getElementById('book-evidence').onclick=function(){sourcePanel.hidden=!sourcePanel.hidden;};
  document.getElementById('book-source-close').onclick=function(){sourcePanel.hidden=true;};
  document.getElementById('book-source-in-book').onclick=function(){sourcePanel.hidden=true;flip(function(){mode='evidence';});};
  var atlasImage=new Image();atlasImage.onload=function(){photoImage=atlasImage;loaded=true;render();};atlasImage.src=(window.TEA_ASSET_URLS||{})['assets/dim-sum-atlas.png']||'assets/dim-sum-atlas.png';

  var pointDown=null;
  function pageHit(clientX,clientY) {
    var rect=app.graphicsDevice.canvas.getBoundingClientRect(),origin=camera.getPosition(),far=camera.camera.screenToWorld(clientX-rect.left,clientY-rect.top,2);
    ray.origin.copy(origin);ray.direction.copy(far.sub(origin).normalize());
    inv.copy(root.getWorldTransform()).invert();var a=inv.transformPoint(ray.origin),b=inv.transformVector(ray.direction);
    if(Math.abs(b.z)<.00001)return null;var dist=(.017-a.z)/b.z;if(dist<0)return null;
    localHit.copy(b).mulScalar(dist).add(a);
    var side=localHit.x>=0?1:0,px=(side?localHit.x:localHit.x+w)/w*1024,py=(.5-localHit.y/h)*1440;
    if(px<0||px>1024||py<0||py>1440)return null;
    return {side:side,x:px,y:py};
  }
  app.graphicsDevice.canvas.addEventListener('pointerdown',function(e){if(active){pointDown={x:e.clientX,y:e.clientY,moved:false};}});
  app.graphicsDevice.canvas.addEventListener('wheel',function(e){if(active&&!closing){e.preventDefault();zoom=Math.max(.85,Math.min(1.45,zoom-e.deltaY*.0007));}},{passive:false});
  app.graphicsDevice.canvas.addEventListener('pointermove',function(e){
    if(!active||closing||!pointDown)return;
    var dx=e.clientX-pointDown.x,dy=e.clientY-pointDown.y;
    if(Math.abs(dx)+Math.abs(dy)>4)pointDown.moved=true;
    if(pointDown.moved){tiltY=Math.max(-30,Math.min(30,tiltY+dx*.12));tiltX=Math.max(-32,Math.min(12,tiltX+dy*.12));pointDown.x=e.clientX;pointDown.y=e.clientY;}
  });
  app.graphicsDevice.canvas.addEventListener('pointerup',function(e){
    if(!active||closing||!pointDown)return;var moved=pointDown.moved;pointDown=null;if(moved||flipTime>=0)return;
    var hit=pageHit(e.clientX,e.clientY);if(!hit)return;
    if(hit.y>1260){next(hit.side?1:-1);return;}
    var zone=zoneSets[hit.side].find(function(z){return hit.x>=z.x&&hit.x<=z.x+z.w&&hit.y>=z.y&&hit.y<=z.y+z.h;});
    if(zone&&zone.index!==undefined){selected=zone.index;ordered=false;render();}
    else if(zone&&zone.action==='order'){ordered=true;render();}
  });
  document.addEventListener('keydown',function(e){if(!active)return;if(e.code==='ArrowLeft'){next(-1);e.preventDefault();}if(e.code==='ArrowRight'){next(1);e.preventDefault();}});
  app.on('update',function(dt){
    if(!active)return;
    if(closing){clock=Math.max(0,clock-Math.min(dt,.1)*2.3);if(clock===0){active=false;root.enabled=false;bookCamera.enabled=false;return;}}
    else clock=Math.min(1.4,clock+Math.min(dt,.1));
    var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var t=reduced?1:Math.min(1,clock/1.25),ease=1-Math.pow(1-t,3);
    var aspect=app.graphicsDevice.width/app.graphicsDevice.height;
    var scale=Math.min(1,(aspect*2*Math.tan(camera.camera.fov*Math.PI/360)*1.0*.92)/(w*2));
    root.setLocalScale(scale,scale,scale);
    root.setLocalPosition(pickupStart.x*(1-ease),pickupStart.y*(1-ease)-.025*ease,pickupStart.z*(1-ease)-(1.0/zoom)*ease);
    root.setLocalEulerAngles(-55*(1-ease)+tiltX*ease,tiltY*ease,-6*(1-ease));
    var cover=reduced?1:Math.max(0,Math.min(1,(clock-.35)/.95));coverHinge.setLocalEulerAngles(0,-178*(1-Math.pow(1-cover,3)),0);coverHinge.setLocalPosition(0,0,.02-.06*cover);
    spreadRoot.enabled=cover>.10;
    if(flipTime>=0){
      flipTime+=Math.min(dt,.1);var u=Math.min(1,flipTime/.9),easeFlip=u*u*(3-2*u);
      var phase=flipDirection>0?easeFlip:1-easeFlip,theta=phase*Math.PI;
      // Curl toward the spine rather than swinging a rigid sheet into the visitor's face.
      turningHinge.setLocalEulerAngles(0,0,0);turningHinge.setLocalPosition(0,0,.014+.0006*phase+.002*(1-u));
      var mesh=turningLeaf.render.meshInstances[0].mesh,positions=[],normals=[];
      for(var iy=0;iy<=8;iy++)for(var ix=0;ix<=32;ix++){
        var s=ix/32,curve=.006*Math.sin(s*Math.PI)+Math.sin(theta)*.14*(.8*Math.sin(s*Math.PI)+.2*s);
        positions.push(s*w*Math.cos(theta),(iy/8-.5)*h,curve);
        var dx=w*Math.cos(theta),dz=.006*Math.PI*Math.cos(s*Math.PI)+Math.sin(theta)*.14*(.8*Math.PI*Math.cos(s*Math.PI)+.2),length=Math.hypot(dx,dz)||1;
        normals.push(-dz/length,0,dx/length);
      }
      mesh.setPositions(positions);mesh.setNormals(normals);mesh.update(pc.PRIMITIVE_TRIANGLES);
      var backMesh=turningBack.render.meshInstances[0].mesh;backMesh.setPositions(positions);backMesh.setNormals(normals.map(function(value){return -value;}));backMesh.update(pc.PRIMITIVE_TRIANGLES);
      if(u>=1){flipTime=-1;restorePrintedPages();orderButton.disabled=false;render();}
    }
  });
  render();
  return {
    open:function(){restorePrintedPages();active=true;closing=false;clock=0;zoom=1;root.enabled=true;bookCamera.enabled=true;mode=requestedEvidence?'evidence':'catalog';requestedEvidence=false;selected=-1;spread=0;ordered=false;tiltX=-9;tiltY=-6;sourcePanel.hidden=true;inv.copy(camera.getWorldTransform()).invert();inv.transformPoint(menuPosition,pickupStart);orderButton.disabled=false;render();},
    close:function(){closing=true;restorePrintedPages();flipTime=-1;pointDown=null;sourcePanel.hidden=true;},
    showEvidence:function(index){evidenceIndex=foods[index]?index:0;requestedEvidence=true;},
    photo:function(index){return '<span class="food-photo" style="--food-x:'+((index%3)*50)+'%;--food-y:'+(index<3?0:100)+'%"></span>';},
    get selection(){var i=Math.max(0,selected);return Object.assign({index:i},foods[i]);},
    get root(){return root;},
    get loaded(){return loaded;},
    get diagnostics(){return{layerId:bookLayer.id,overlayCamera:bookCamera.camera,overlayActive:bookCamera.enabled,flipping:flipTime>=0,progress:flipTime<0?null:flipTime/.9,spread:spread,selected:selected};}
  };
};


/* Hi3D fine-asset walk-in teahouse viewer with the menu sample hotspot. */
(function () {
  'use strict';

  var canvas = document.getElementById('app-canvas');
  var status = document.getElementById('status');
  var stats = document.getElementById('stats');
  var hotspot = document.getElementById('hotspot');
  var panel = document.getElementById('menu-panel');
  var approach = document.getElementById('menu-approach');
  var guide = document.getElementById('menu-guide');
  var returnFocus = null;
  var trolleyActive = false, trolleyTime = 0, trolleyTaken = false, trolleyOpened = false, servingTime = 0;
  var orderActive=false, orderTime=0, orderArrived=false, orderDone=false, orderParts=[], orderLook=null;
  var trolleyCompleteShown=false, trolleyLook=null;
  var orderPanel=document.getElementById('order-experience');
  var servingParts = [], foodFactory = null, foods=window.TEA_FOODS;
  var stackController=null, servedTrolleyBasket=null, tableDishes=[];
  var trolleyFoods=[], selectedTrolleyIndex=-1, lastOrderIndex=0, lidProgress=0;
  var cartParts = [], menuMeshes = [], savedView = null;
  var tableMenuEntity = null, restoreMenuTimer = null;
  var trolleyPanel = document.getElementById('trolley-experience');
  var trolleyTake = document.getElementById('trolley-take');

  var app = window.TEA_EXISTING_APP || new pc.Application(canvas, {
    mouse: new pc.Mouse(canvas),
    touch: new pc.TouchDevice(canvas),
    graphicsDeviceOptions: { antialias: true, alpha: false, preserveDrawingBuffer: false, powerPreference:'high-performance' }
  });
  app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
  app.setCanvasResolution(pc.RESOLUTION_AUTO);
  app.graphicsDevice.maxPixelRatio = Math.min(window.devicePixelRatio || 1, 1.25);
  window.addEventListener('resize', function () { app.resizeCanvas(window.innerWidth, window.innerHeight); });
  app.scene.ambientLight = new pc.Color(0.30, 0.285, 0.25);
  app.scene.gammaCorrection = pc.GAMMA_SRGB;
  app.scene.toneMapping = pc.TONEMAP_ACES;
  app.scene.exposure = 1.08;

  var sun = new pc.Entity('窗边晨光');
  sun.addComponent('light', {
    type: 'spot',
    color: new pc.Color(1, 0.86, 0.64),
    intensity: 2.15,
    castShadows: true,
    shadowType: pc.SHADOW_PCF3,
    shadowResolution: 2048,
    shadowDistance: 20,
    shadowBias: 0.035,
    normalOffsetBias: 0.025,
    range:30, innerConeAngle:45, outerConeAngle:65, falloffMode:pc.LIGHTFALLOFF_LINEAR,
    shadowUpdateMode:pc.SHADOWUPDATE_THISFRAME
  });
  sun.setPosition(-7, 10, 3); sun.lookAt(1.3, 0, -2.0);
  app.root.addChild(sun);

  var fill = new pc.Entity('室内柔和补光');
  fill.addComponent('light', { type: 'omni', color: new pc.Color(0.72, 0.80, 1.0), intensity: 0.22, range: 13, castShadows: false });
  fill.setPosition(2.4, 2.35, -1.8);
  app.root.addChild(fill);

  var camera = new pc.Entity('茶客视角');
  camera.addComponent('camera', {
    clearColor: new pc.Color(0.18, 0.17, 0.14),
    fov: 68,
    nearClip: 0.03,
    farClip: 100,
    toneMapping: pc.TONEMAP_ACES,
    gammaCorrection: pc.GAMMA_SRGB
  });
  app.root.addChild(camera);

  var layout = window.TEAHOUSE_LAYOUT;
  if (!layout) throw new Error('Missing scene-layout.js');
  var spawn = new pc.Vec3(layout.spawn[0], layout.spawn[1], layout.spawn[2]);
  var yaw = layout.yaw, pitch = layout.pitch, keys = {}, drag = null, open = false, ready = false;
  function applyLook() { camera.setPosition(spawn); camera.setEulerAngles(pitch, yaw, 0); }
  applyLook();

  function reset() {
    spawn.set(layout.spawn[0], layout.spawn[1], layout.spawn[2]);
    yaw = layout.yaw; pitch = layout.pitch; keys = {}; drag = null;
    applyLook();
    guide.textContent = '入口左前方的桌上有菜单。可自行走近，或点“切到菜单桌边”。';
  }

  // Blender exports this layout so interaction coordinates stay aligned with the art scene.
  var menuPos = new pc.Vec3(layout.menuPos[0], layout.menuPos[1], layout.menuPos[2]);
  window.TeaMenuBook = window.createTeaMenu3D(app, camera, menuPos);
  var colliders = layout.colliders;
  var lamps = layout.lamps;
  var bounds = layout.bounds;

  var root = null;
  function trolleyFocus(){var narrow=innerWidth/innerHeight<.85;return {position:spawn.clone(),targetPosition:narrow?new pc.Vec3(3.05,2.05,1.25):new pc.Vec3(1.52,1.92,1.88),yaw:yaw,pitch:pitch,targetPitch:narrow?-31:-45,deltaYaw:(((narrow?90:0)-yaw+540)%360)-180};}
  function canStand(x, z) {
    if (x < bounds.minX || x > bounds.maxX || z < bounds.minZ || z > bounds.maxZ) return false;
    var r = layout.playerRadius || .18;
    for (var i = 0; i < colliders.length; i++) {
      var c = colliders[i];
      if (c.shape === 'circle') {
        if ((x-c.centerX)*(x-c.centerX)+(z-c.centerZ)*(z-c.centerZ) < (r+c.radius)*(r+c.radius)) return false;
        continue;
      }
      var nearestX = Math.max(c.minX, Math.min(c.maxX, x));
      var nearestZ = Math.max(c.minZ, Math.min(c.maxZ, z));
      if ((x-nearestX)*(x-nearestX) + (z-nearestZ)*(z-nearestZ) < r*r) return false;
    }
    return true;
  }

  function menuReach() {
    var p = camera.getPosition(), dx = menuPos.x - p.x, dz = menuPos.z - p.z;
    var a = yaw * Math.PI / 180;
    return { distance: Math.hypot(dx, dz), facing: -Math.sin(a) * dx - Math.cos(a) * dz > 0.1 };
  }

  approach.addEventListener('click', function () {
    if (!ready || open || trolleyActive || orderActive) return;
    // Find an unoccupied viewing position; never place the visitor inside a chair.
    var origin = camera.getPosition(), best = null;
    for (var radius = 1.05; radius <= 1.3; radius += 0.05) {
      for (var i = 0; i < 72; i++) {
        var angle = i * Math.PI / 36;
        var x = menuPos.x + Math.cos(angle) * radius, z = menuPos.z + Math.sin(angle) * radius;
        if (!canStand(x, z)) continue;
        var distance = Math.hypot(origin.x - x, origin.z - z);
        if (!best || distance < best.distance) best = { x: x, z: z, distance: distance };
      }
    }
    if (!best) {
      guide.textContent = '桌边暂时没有可站立的位置，请沿过道走近菜单。';
      return;
    }
    spawn.set(best.x, 1.62, best.z);
    var dx = menuPos.x - best.x, dz = menuPos.z - best.z;
    yaw = Math.atan2(-dx, -dz) * 180 / Math.PI;
    pitch = Math.atan2(menuPos.y - 1.62, Math.hypot(dx, dz)) * 180 / Math.PI;
    keys = {}; drag = null; applyLook();
    guide.textContent = '已到菜单桌边。点击下方“翻开桌上菜单”，或按 E。';
    hotspot.style.display = 'block';
    hotspot.focus();
  });

  app.on('update', function (dt) {
    dt = Math.min(dt, 0.1);
    if (!ready) return;
    if (!open && !trolleyActive && !orderActive) {
      var f = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0);
      var s = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
      if (f || s) {
        var n = Math.hypot(f, s), a = yaw * Math.PI / 180, v = 1.55 * dt / n;
        var fx = -Math.sin(a), fz = -Math.cos(a);
        var rx = Math.cos(a), rz = -Math.sin(a);
        var dx = (fx * f + rx * s) * v, dz = (fz * f + rz * s) * v;
        var p = camera.getPosition();
        var steps = Math.max(1, Math.ceil(Math.hypot(dx,dz)/.025));
        for (var step=0; step<steps; step++) {
          if (canStand(p.x + dx/steps, p.z)) p.x += dx/steps;
          if (canStand(p.x, p.z + dz/steps)) p.z += dz/steps;
        }
        spawn.set(p.x, 1.62, p.z);
        applyLook();
      }
    }
    var reach = menuReach();
    hotspot.style.display = (!open && !trolleyActive && !orderActive && reach.distance < 1.35 && reach.facing) ? 'block' : 'none';
    if(orderActive&&!orderArrived){
      orderTime=Math.min(1,orderTime+dt/1.4);var progress=1-Math.pow(1-orderTime,3);
      orderParts.forEach(function(part){part.node.setPosition(part.start.x+part.delta.x*progress,part.start.y+part.delta.y*progress+Math.sin(progress*Math.PI)*.12,part.start.z+part.delta.z*progress);});
      yaw=orderLook.yaw+orderLook.deltaYaw*progress;pitch=orderLook.pitch+(orderLook.targetPitch-orderLook.pitch)*progress;applyLook();
      sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
      if(orderTime>=1){orderArrived=true;orderDone=true;recordTableDish(orderParts[0].node,'menu');document.getElementById('order-title').textContent=foods[lastOrderIndex].name+'已经上桌';
        document.getElementById('order-text').textContent='你点的'+foods[lastOrderIndex].short+'已送到桌上，现在共 '+tableDishes.length+' 笼。可以继续点餐，也可以到推车再选一笼。';
        document.getElementById('order-more').hidden=false;document.getElementById('order-compare').hidden=false;document.getElementById('order-compare').focus();}
    }
    if (trolleyActive) {
      if (trolleyTime < 1 || (trolleyTaken && servingTime < 1)) sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
      trolleyTime = Math.min(1, trolleyTime + dt / 1.8);
      var t = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 1 - Math.pow(1 - trolleyTime, 3);
      if(!trolleyTaken&&trolleyLook){spawn.lerp(trolleyLook.position,trolleyLook.targetPosition,t);yaw=trolleyLook.yaw+trolleyLook.deltaYaw*t;pitch=trolleyLook.pitch+(trolleyLook.targetPitch-trolleyLook.pitch)*t;applyLook();}
      cartParts.forEach(function (part) { part.node.setPosition(part.position.x + .22 * t, part.position.y, part.position.z + 2.25 * t); });
      if (trolleyOpened&&lidProgress<1){lidProgress=Math.min(1,lidProgress+dt/1.25);stackController.open(lidProgress);sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;}
      if (t >= 1 && trolleyTake.disabled&&!trolleyOpened) { trolleyTake.disabled = false; document.getElementById('trolley-title').textContent='打开盖子，看看今天的点心';document.getElementById('trolley-text').textContent = '六款点心叠成六摞。打开笼盖，挑一笼喜欢的。'; }
      if (trolleyTaken && servingParts.length) {
        servingTime = Math.min(1, servingTime + dt / 1.15);
        var u = 1 - Math.pow(1 - servingTime, 3);
        servingParts.forEach(function (part) {
          part.node.setPosition(part.start.x + part.delta.x * u, part.start.y + part.delta.y * u + Math.sin(u * Math.PI) * .22, part.start.z + part.delta.z * u);
          if(part.scaleStart!==undefined)part.node.setLocalScale(part.scaleStart+(1-part.scaleStart)*u,part.scaleStart+(1-part.scaleStart)*u,part.scaleStart+(1-part.scaleStart)*u);
        });
        var follow = servingParts[0].node.getPosition(), eye = camera.getPosition();
        yaw = Math.atan2(eye.x - follow.x, eye.z - follow.z) * 180 / Math.PI;
        pitch = Math.atan2(follow.y - eye.y, Math.hypot(follow.x - eye.x, follow.z - eye.z)) * 180 / Math.PI;
        applyLook();
        if(servingTime>=1&&!trolleyCompleteShown){trolleyCompleteShown=true;servedTrolleyBasket=servingParts[0].node;recordTableDish(servedTrolleyBasket,'trolley');
          document.getElementById('trolley-title').textContent=foods[selectedTrolleyIndex].name+'已经上桌';
          document.getElementById('trolley-text').textContent='桌上现在共 '+tableDishes.length+' 笼，之前的点心都保留。车上这一摞还剩 '+stackController.counts()[selectedTrolleyIndex]+' 笼。';
          document.getElementById('trolley-evidence').hidden=false;document.getElementById('trolley-another').hidden=false;document.getElementById('trolley-evidence').focus();}
      }
    }
  });

  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  canvas.addEventListener('pointerdown', function (e) {
    if (e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, travel:0 };
  });
  canvas.addEventListener('pointermove', function (e) {
    if (!drag || drag.id !== e.pointerId || open || trolleyActive || orderActive) return;
    drag.travel += Math.hypot(e.clientX - drag.x, e.clientY - drag.y);
    yaw -= (e.clientX - drag.x) * 0.18;
    pitch = pc.math.clamp(pitch - (e.clientY - drag.y) * 0.16, -68, 62);
    drag.x = e.clientX; drag.y = e.clientY;
    applyLook();
  });
  function endDrag(e) {
    if (!drag || drag.id !== e.pointerId) return;
    var clicked = drag.travel < 8 && e.type === 'pointerup';
    drag = null;
    if(!clicked||!ready||open||orderActive)return;
    if(trolleyActive){
      if(trolleyOpened&&!trolleyTaken){
        var box=canvas.getBoundingClientRect(),origin=camera.getPosition().clone();
        var end=camera.camera.screenToWorld(e.clientX-box.left,e.clientY-box.top,100);
        var ray=new pc.Ray(origin,end.sub(origin).normalize()),hit=new pc.Vec3(),best=null;
        trolleyFoods.forEach(function(prop){prop.meshes().forEach(function(mesh){if(mesh.aabb.intersectsRay(ray,hit)){var distance=origin.distance(hit);if(!best||distance<best.distance)best={index:prop.foodIndex,distance:distance};}});});
        if(best)chooseTrolleyFood(best.index);
      }return;
    }
    if(!menuMeshes.length)return;
    var rect = canvas.getBoundingClientRect(), origin = camera.getPosition().clone();
    var far = camera.camera.screenToWorld(e.clientX - rect.left, e.clientY - rect.top, 100);
    var ray = new pc.Ray(origin, far.sub(origin).normalize());
    if (menuMeshes.some(function (mesh) { return mesh.aabb.intersectsRay(ray); })) {
      var reach = menuReach();
      if (reach.distance < 1.35) setOpen(true);
      else guide.textContent = '看见菜单了。再走近一点，或点“切到菜单桌边”。';
    }
  }
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  function setOpen(v) {
    clearTimeout(restoreMenuTimer);
    if (tableMenuEntity) {
      if (v) tableMenuEntity.enabled=false;
      else restoreMenuTimer=setTimeout(function(){tableMenuEntity.enabled=true;sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;},650);
    }
    if (v) returnFocus = document.activeElement;
    open = v; keys = {}; drag = null;
    panel.classList.toggle('show', v);
    panel.setAttribute('aria-hidden', String(!v));
    document.getElementById('hud').inert = v;
    document.body.classList.toggle('menu-held', v);
    if (v) { window.TeaMenuBook.open(); document.getElementById('menu-close').focus(); }
    else {
      window.TeaMenuBook.close();
      var reach = menuReach();
      hotspot.style.display = ready && reach.distance < 1.35 && reach.facing ? 'block' : 'none';
      var target = returnFocus && returnFocus !== document.body && returnFocus.getClientRects().length
        ? returnFocus : (hotspot.style.display === 'block' ? hotspot : approach);
      target.focus();
    }
  }
  document.addEventListener('keydown', function (e) {
    var key = e.code || e.key;
    if (key === 'Escape' && open) { setOpen(false); return; }
    if(orderActive){if(key==='Escape')finishMenuOrder();return;}
    if (trolleyActive) { if (key === 'Escape') finishTrolley(); return; }
    if (open) {
      if (key === 'Tab') {
        var stops = Array.from(panel.querySelectorAll('button:not(:disabled), input, a[href], summary')).filter(function (el) { return el.getClientRects().length; });
        var first = stops[0], last = stops[stops.length - 1];
        if (!panel.contains(document.activeElement)) { first.focus(); e.preventDefault(); }
        else if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
        else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
      }
      return;
    }
    if (key === 'KeyE') {
      e.preventDefault();
      if (!ready) { guide.textContent = '场景还在加载，请稍等。'; return; }
      var reach = menuReach();
      if (reach.distance < 1.35 && reach.facing) setOpen(true);
      else guide.textContent = reach.distance >= 1.35
        ? '还没到菜单桌边。点“切到菜单桌边”，再按 E 翻开菜单。'
        : '菜单在你身后。拖动画面转向桌子，或点“切到菜单桌边”。';
      return;
    }
    if (['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].indexOf(key) >= 0) {
      keys[key] = true; e.preventDefault();
    }
  });
  document.addEventListener('keyup', function (e) { keys[e.code || e.key] = false; });
  window.addEventListener('blur', function () { keys = {}; drag = null; });
  hotspot.addEventListener('click', function () { setOpen(true); });
  document.getElementById('menu-close').addEventListener('click', function () { setOpen(false); });
  document.getElementById('menu-return').addEventListener('click', function () { setOpen(false); });
  document.getElementById('reset').addEventListener('click', reset);
  var shadowBtn = document.getElementById('shadow-toggle');
  shadowBtn.addEventListener('click', function () {
    sun.light.castShadows = !sun.light.castShadows;
    sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
    shadowBtn.textContent = sun.light.castShadows ? '关闭光影' : '开启光影';
  });
  document.getElementById('export').addEventListener('click', function () {
    var a = document.createElement('a');
    a.href = window.hi3dUrl;
    a.download = '茶楼-空桌与窗边修正版-v3.glb';
    document.body.appendChild(a); a.click(); a.remove();
  });

  function tableServingPosition(){
    // Three free places between the menu, tea tray and table edge; then build upwards.
    var offsets=[[-.18,.16],[.26,-.17],[.38,.04]],n=tableDishes.length,slot=offsets[n%3];
    return new pc.Vec3(layout.interactiveTable.x+slot[0],layout.tableTopY+.003+Math.floor(n/3)*.094,layout.interactiveTable.z+slot[1]);
  }
  function recordTableDish(node,source){
    if(tableDishes.some(function(dish){return dish.node===node;}))return;
    var n=tableDishes.length;tableDishes.push({node:node,source:source,slot:n%3,level:Math.floor(n/3)});
  }
  function finishMenuOrder(){
    // Only an unfinished delivery is cancelled; completed dishes belong to the table.
    if(!orderArrived)orderParts.forEach(function(part){part.node.destroy();});
    orderParts=[];orderActive=false;orderPanel.hidden=true;document.body.classList.remove('trolley-active');document.getElementById('hud').inert=false;
    keys={};drag=null;sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
    guide.textContent='桌上已有 '+tableDishes.length+' 笼点心。可以继续翻菜单或到推车挑选。';approach.focus();
  }
  document.addEventListener('teahouse:menu-order',function(event){
    if(orderActive||trolleyActive)return;
    if(!foodFactory){document.getElementById('game-book-hint').textContent='点心还在准备，请稍后再确认。';return;}
    var index=event.detail&&event.detail.index;if(!Number.isInteger(index)||!foods[index])return;
    lastOrderIndex=index;orderParts=[];var node=foodFactory.create(index,false);app.root.addChild(node);
    var target=tableServingPosition(),start=target.clone().add(new pc.Vec3(1.1,.23,.15));node.setPosition(start);
    orderParts=[{node:node,start:start,delta:target.clone().sub(start)}];
    orderLook={yaw:yaw,pitch:pitch};var eye=camera.getPosition(),targetYaw=Math.atan2(eye.x-target.x,eye.z-target.z)*180/Math.PI;
    orderLook.deltaYaw=((targetYaw-yaw+540)%360)-180;orderLook.targetPitch=Math.atan2(target.y-eye.y,Math.hypot(target.x-eye.x,target.z-eye.z))*180/Math.PI;
    setOpen(false);orderActive=true;orderTime=0;orderArrived=false;keys={};drag=null;
    orderPanel.hidden=false;document.body.classList.add('trolley-active');document.getElementById('hud').inert=true;
    document.getElementById('order-title').textContent='点单已确认，等'+foods[index].short+'上桌';
    document.getElementById('order-text').textContent='你点了一'+foods[index].unit+foods[index].short+'，正在送来。';
    document.getElementById('order-compare').hidden=true;document.getElementById('order-more').hidden=true;document.getElementById('order-return').focus();
  });
  document.getElementById('order-return').addEventListener('click',function(){finishMenuOrder();});
  document.getElementById('order-more').addEventListener('click',function(){finishMenuOrder();setOpen(true);});
  document.getElementById('order-compare').addEventListener('click',function(){finishMenuOrder();document.dispatchEvent(new CustomEvent('teahouse:trolley'));});

  var trolleyChoices=document.getElementById('trolley-choices');
  function syncTrolleyTops(){trolleyFoods=stackController.stacks.map(function(s){return stackController.top(s.index);}).filter(Boolean);}
  function renderTrolleyChoices(){
    var counts=stackController.counts();
    trolleyChoices.innerHTML=foods.map(function(food,index){return '<button type="button" data-food="'+index+'" aria-pressed="false" '+(!counts[index]?'disabled':'')+'><span>'+food.name+'</span><small>余 '+counts[index]+' 笼</small></button>';}).join('');
    trolleyChoices.querySelectorAll('button').forEach(function(button){button.onclick=function(){chooseTrolleyFood(Number(button.dataset.food));};});
  }
  function chooseTrolleyFood(index){
    if(!trolleyOpened||trolleyTaken||!foods[index]||!stackController.top(index))return;
    selectedTrolleyIndex=index;
    trolleyChoices.querySelectorAll('button').forEach(function(button){button.setAttribute('aria-pressed',String(Number(button.dataset.food)===index));});
    trolleyTake.hidden=false;trolleyTake.disabled=false;trolleyTake.textContent='取最上面一笼'+foods[index].short;
    document.getElementById('trolley-title').textContent='已选'+foods[index].name;
    document.getElementById('trolley-text').textContent='取走上面这一笼，下面的蒸笼保留。也可以改选其他款。';
  }
  function finishTrolley(){
    if(trolleyTaken&&servingTime<1&&servingParts.length)stackController.returnItem(selectedTrolleyIndex,servingParts[0].node);
    trolleyActive=false;trolleyOpened=false;servingParts=[];stackController.close();syncTrolleyTops();
    cartParts.forEach(function(part){part.node.setPosition(part.position);});
    sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
    trolleyPanel.hidden=true;trolleyPanel.classList.remove('picking');trolleyChoices.hidden=true;
    document.body.classList.remove('trolley-active');document.getElementById('hud').inert=false;
    if(savedView){spawn.copy(savedView.position);yaw=savedView.yaw;pitch=savedView.pitch;applyLook();}
    guide.textContent=trolleyTaken&&servingTime>=1?'桌上已有 '+tableDishes.length+' 笼点心，点心车下层也保留。':'回到茶楼。还可以翻开菜单或看看点心车。';approach.focus();
  }
  document.addEventListener('teahouse:trolley',function(){
    if(!foodFactory||!stackController){guide.textContent='点心模型尚在加载，请稍后再试。';return;}
    if(trolleyActive||orderActive)return;
    savedView={position:camera.getPosition().clone(),yaw:yaw,pitch:pitch};
    setOpen(false);trolleyActive=true;trolleyTime=0;trolleyTaken=false;trolleyOpened=false;lidProgress=0;selectedTrolleyIndex=-1;
    servingParts=[];servingTime=0;trolleyCompleteShown=false;keys={};drag=null;syncTrolleyTops();
    document.body.classList.add('trolley-active');document.getElementById('hud').inert=true;
    trolleyLook=trolleyFocus();
    trolleyPanel.hidden=false;trolleyPanel.classList.remove('picking');trolleyChoices.hidden=true;
    trolleyTake.hidden=false;trolleyTake.disabled=true;trolleyTake.textContent='打开笼盖';
    document.getElementById('trolley-title').textContent='点心车正在靠近';
    document.getElementById('trolley-text').textContent='六摞蒸笼，六款点心。等车停稳，打开笼盖看看。';
    document.getElementById('trolley-evidence').hidden=true;document.getElementById('trolley-another').hidden=true;document.getElementById('trolley-return').focus();
  });
  trolleyTake.addEventListener('click',function(){
    if(!trolleyOpened){
      trolleyOpened=true;trolleyTake.hidden=true;trolleyPanel.classList.add('picking');trolleyChoices.hidden=false;
      document.getElementById('trolley-title').textContent='开盖看看，挑一笼喜欢的';
      document.getElementById('trolley-text').textContent='点车上最上层的蒸笼，或点下方菜名，再确认取走。';renderTrolleyChoices();
    }else{
      if(selectedTrolleyIndex<0||!stackController.top(selectedTrolleyIndex))return;
      trolleyTaken=true;trolleyTake.hidden=true;trolleyChoices.hidden=true;trolleyPanel.classList.remove('picking');
      var prop=stackController.take(selectedTrolleyIndex);syncTrolleyTops();var start=prop.getPosition().clone(),target=tableServingPosition();
      servingParts=[{node:prop,start:start,delta:target.sub(start)}];servingTime=0;
      document.getElementById('trolley-title').textContent='正在把'+foods[selectedTrolleyIndex].short+'端到桌上';
      document.getElementById('trolley-text').textContent='上面这一笼移到桌上，下面仍有下一笼。';document.getElementById('trolley-evidence').hidden=true;
    }
  });
  document.getElementById('trolley-another').addEventListener('click',function(){
    servingParts=[];servingTime=0;trolleyTaken=false;trolleyCompleteShown=false;selectedTrolleyIndex=-1;
    trolleyLook=trolleyFocus();
    trolleyPanel.classList.add('picking');trolleyChoices.hidden=false;trolleyTake.hidden=true;renderTrolleyChoices();
    document.getElementById('trolley-another').hidden=true;document.getElementById('trolley-evidence').hidden=true;
    document.getElementById('trolley-title').textContent='再挑一笼';document.getElementById('trolley-text').textContent='桌上已有 '+tableDishes.length+' 笼点心。继续选，新的会加到桌上，放满后往上叠。';
  });
  document.getElementById('trolley-return').addEventListener('click',finishTrolley);
  document.getElementById('trolley-evidence').addEventListener('click',function(){var index=selectedTrolleyIndex;finishTrolley();window.TeaMenuBook.showEvidence(index);setOpen(true);});
  document.getElementById('cart-call').addEventListener('click',function(){document.dispatchEvent(new CustomEvent('teahouse:trolley'));});

  async function makeFoodProps(){
    try{
      foodFactory=await window.loadFoodPropFactory(app,root,function(done,total){stats.textContent='正在载入整笼点心 '+done+' / '+total;});
      stackController=window.createSteamerStacks(app,foodFactory,6);syncTrolleyTops();
      stackController.stacks.forEach(function(stack){cartParts.push({node:stack.root,position:stack.root.getPosition().clone()});});
      var cartFill=new pc.Entity('Trolley_detail_fill');cartFill.addComponent('light',{type:'omni',color:new pc.Color(1,.90,.72),intensity:.75,range:3,castShadows:false});cartFill.setPosition(1.52,2.1,2);app.root.addChild(cartFill);
      document.getElementById('cart-call').disabled=false;stats.textContent='六款立体点心 · 每摞六笼';sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;if(new URLSearchParams(location.search).has('cart'))document.dispatchEvent(new CustomEvent('teahouse:trolley'));
    }catch(error){console.error(error);guide.textContent='点心模型加载失败，请刷新后重试。';}
  }

  // Load the Blender art-directed scene; the original Hi3D asset remains untouched.
  var glbUrl = (window.TEA_ASSET_URLS||{})[layout.asset] || encodeURI(layout.asset);
  window.hi3dUrl = glbUrl;
  var existingScene=(window.TEA_ASSET_IDS||{})[layout.asset];
  var asset = existingScene?app.assets.get(existingScene):new pc.Asset('胡闹茶楼美术修复版', 'container', { url: glbUrl });
  asset.on('error', function (err) {
    status.textContent = '美术版场景加载失败';
    status.className = '';
    console.error('Art-directed GLB load error', err);
  });
  if(!existingScene)app.assets.add(asset);
  if(!asset.resource)app.assets.load(asset);
  asset.ready(function () {
    root = asset.resource.instantiateRenderEntity();
    root.name = '胡闹茶楼_美术修复版_v1';
    if(window.TEA_MATERIAL_BINDINGS)(function bind(e){var ids=window.TEA_MATERIAL_BINDINGS.scene[e.name];if(ids&&e.render)e.render.meshInstances.forEach(function(mi,i){var asset=app.assets.get(ids[i]);if(asset&&asset.resource)mi.material=asset.resource;});e.children.forEach(bind);})(root);
    app.root.addChild(root);
    (function interactionParts(e) {
      if (/^cart_(steamer|food)/.test(e.name)) e.enabled=false;
      else if (/^cart_/.test(e.name)) {
        var part = { node:e, position:e.getPosition().clone() };
        cartParts.push(part);

      }
      if (/menu_interactive/.test(e.name) && e.render) { tableMenuEntity=e; menuMeshes.push.apply(menuMeshes, e.render.meshInstances); }
      e.children.forEach(interactionParts);
    })(root);
    makeFoodProps();
    (function shadowFlags(e) {
      if (e.render) {
        e.render.receiveShadows = true;
        var n = (e.name || '').toLowerCase();
        e.render.castShadows = !/floor|ground|architecture_ceiling|heritage_left|地面/.test(n);
      }
      e.children.forEach(shadowFlags);
    })(root);
    var staticGroup = app.batcher.addGroup('Fixed tea-house architecture', false, 7);
    (function batchStatic(e) {
      if (e.enabled && e.render && !/^cart_|^menu_interactive/.test(e.name)) e.render.batchGroupId = staticGroup.id;
      e.children.forEach(batchStatic);
    })(root);
    app.batcher.generate([staticGroup.id]);
    sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
    [[-0.92, 1.92, 0.15], [-0.92, 1.92, -4.15]].forEach(function (p, i) {
      var l = new pc.Entity('窗光补偿_' + i);
      l.addComponent('light', { type: 'omni', color: new pc.Color(1, 0.84, 0.58), intensity: 0.52, range: 5.2, castShadows: false });
      l.setPosition(p[0], p[1], p[2]);
      app.root.addChild(l);
    });
    lamps.forEach(function (p, i) {
      var l = new pc.Entity('吊灯暖光_' + i);
      l.addComponent('light', { type: 'omni', color: new pc.Color(1, 0.76, 0.46), intensity: 0.58, range: 4.8, castShadows: false });
      l.setPosition(p[0], p[1], p[2]);
      app.root.addChild(l);
    });
    var meshes = 0;
    (function count(e) {
      if (e.render && e.render.meshInstances) meshes += e.render.meshInstances.length;
      e.children.forEach(count);
    })(root);
    stats.textContent = '轻量修正版 · 视高 1.62 m · 椅子与通道已校正';
    status.textContent = '大空间茶楼已加载';
    status.className = 'ok';
    ready = true;
    approach.disabled = false;
    guide.textContent = '入口左前方的桌上有菜单。可自行走近，或点“切到菜单桌边”。';
    window.teahouse = {
      app: app, root: root, camera: camera, reset: reset,
      get foodState(){return {ready:!!stackController,tableCount:tableDishes.length,tableDishes:tableDishes.map(function(d){var p=d.node.getPosition();return{index:d.node.foodIndex,id:d.node.getGuid(),source:d.source,slot:d.slot,level:d.level,position:[p.x,p.y,p.z]};}),stacks:stackController?stackController.diagnostics():[],counts:stackController?stackController.counts():[],trolleyActive:trolleyActive,servingTime:servingTime,servedTrolley:servedTrolleyBasket?{index:servedTrolleyBasket.foodIndex,id:servedTrolleyBasket.getGuid()}:null,lastOrderIndex:lastOrderIndex,trolleySelection:selectedTrolleyIndex,trolleyOpened:trolleyOpened,orderArrived:orderArrived,trolleyFoods:trolleyFoods.map(function(p){return p.foodIndex;}),served:tableDishes.map(function(d){return d.node.foodIndex;})};},
      teleport: function (x, z, y, p) {
        spawn.set(x, 1.62, z); yaw = y === undefined ? yaw : y; pitch = p === undefined ? pitch : p;
        applyLook();
      }
    };
  });

  if(!window.TEA_EXISTING_APP)app.start();
})();


};
