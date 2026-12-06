/* PlayCanvas model: two-wall shell + walk-in teahouse scene. */
(function (global) {
  'use strict';

  var T = global.ShellTextures, G = global.ShellGeometry;

  function makeMaterials(device) {
    return {
      floor: G.material(device, T.terrazzo(1024), { tileU: 3, tileV: 2, shininess: 22 }),
      plaster: G.material(device, T.plaster(512), { tileU: 4, tileV: 2, shininess: 8 }),
      wood: G.material(device, T.wood(512, '#5a3a22'), { tileU: 2, tileV: 2, shininess: 24 }),
      woodLight: G.material(device, T.wood(512, '#7a5230'), { tileU: 2, tileV: 1, shininess: 26 }),
      woodDark: G.material(device, T.wood(512, '#402a19'), { tileU: 2, tileV: 1, shininess: 30 }),
      tileRear: G.material(device, T.floralTile(512), { tileU: 6, tileV: 1, shininess: 30 }),
      tileBand: G.material(device, T.floralTile(512), { tileU: 4, tileV: 0.25, shininess: 30 }),
      glass0: G.material(device, T.glassPanel(384, 1024, 0), { emissive: [0.30, 0.22, 0.10], shininess: 55 }),
      glass1: G.material(device, T.glassPanel(384, 1024, 1), { emissive: [0.30, 0.22, 0.10], shininess: 55 }),
      glass2: G.material(device, T.glassPanel(384, 1024, 2), { emissive: [0.30, 0.22, 0.10], shininess: 55 }),
      transom0: G.material(device, T.transomGlass(384, 160, 0), { emissive: [0.28, 0.20, 0.08], shininess: 55 }),
      transom1: G.material(device, T.transomGlass(384, 160, 1), { emissive: [0.28, 0.20, 0.08], shininess: 55 }),
      rattan: G.material(device, T.rattan(512), { tileU: 1, tileV: 1, shininess: 12 }),
      porcelainFloral: G.material(device, T.porcelainFloral(512), { tileU: 1, tileV: 1, shininess: 75 }),
      menu: G.material(device, T.menuPaper(512, 768), { tileU: 1, tileV: 1, shininess: 8 }),
      greenLine: G.plainMaterial([0.19, 0.36, 0.28], { shininess: 20 }),
      darkLine: G.plainMaterial([0.12, 0.23, 0.17], { shininess: 20 }),
      cream: G.plainMaterial([0.88, 0.76, 0.54], { shininess: 10 }),
      amber: G.plainMaterial([0.72, 0.48, 0.18], { shininess: 14 }),
      porcelain: G.plainMaterial([0.93, 0.91, 0.84], { shininess: 70 }),
      brass: G.plainMaterial([0.68, 0.52, 0.30], { shininess: 60 }),
      leaf: G.plainMaterial([0.25, 0.45, 0.26], { shininess: 12 }),
      bamboo: G.plainMaterial([0.78, 0.61, 0.34], { shininess: 18 }),
      tea: G.plainMaterial([0.48, 0.28, 0.10], { shininess: 50 }),
      glow: G.plainMaterial([1, 0.88, 0.62], { emissive: [0.9, 0.65, 0.35] }),
      tin: G.plainMaterial([0.45, 0.43, 0.36], { shininess: 40 })
    };
  }

  function group(parent, name, pos, rot) {
    var e = new pc.Entity(name);
    if (pos) e.setLocalPosition(pos[0], pos[1], pos[2]);
    if (rot) e.setLocalEulerAngles(rot[0], rot[1], rot[2]);
    parent.addChild(e);
    return e;
  }

  function column(parent, M, name, x, z) {
    var g = group(parent, name, [x, 0, z]);
    G.box(g, '石柱身', [0, 1.42, 0], [0.2, 2.84, 0.2], M.plaster);
    G.box(g, '柱础', [0, 0.06, 0], [0.29, 0.12, 0.29], M.woodLight);
    G.box(g, '柱头线脚', [0, 2.78, 0], [0.28, 0.09, 0.28], M.woodLight);
    G.box(g, '柱顶帽', [0, 2.86, 0], [0.32, 0.08, 0.32], M.plaster);
    [2.06, 2.4].forEach(function (y, i) {
      G.box(g, '花砖嵌板_' + i, [0.108, y, 0], [0.012, 0.26, 0.15], M.tileBand);
    });
    return g;
  }

  function bracket(device, parent, M, name, x, flip, z) {
    var g = group(parent, name);
    var s = flip ? -1 : 1;
    function curve(pts, radius, label) {
      var p = pts.map(function (v) { return new pc.Vec3(x + s * v[0], v[1], z); });
      G.tube(device, g, label, G.bezier(p[0], p[1], p[2], p[3], 16), radius, M.woodDark, 7);
    }
    curve([[0, 2.82, 0], [0.42, 2.80, 0], [0.06, 2.44, 0], [0.52, 2.40, 0]], 0.025, '卷草主枝');
    curve([[0.05, 2.48, 0], [0.28, 2.34, 0], [0.24, 2.62, 0], [0.44, 2.54, 0]], 0.018, '卷草内卷');
    curve([[0.18, 2.72, 0], [0.32, 2.66, 0], [0.30, 2.80, 0], [0.40, 2.72, 0]], 0.014, '卷草小卷');
    G.box(g, '角托立板', [x + s * 0.035, 2.68, z - 0.012], [0.07, 0.3, 0.05], M.woodDark);
    return g;
  }

  function floor(shell, M) {
    var g = group(shell, '地面_连续水磨石');
    G.box(g, '地台', [0, -0.075, 0], [6, 0.15, 4], M.floor);
    [[0.16, M.greenLine, 0.06], [0.26, M.darkLine, 0.02]].forEach(function (b, i) {
      var inset = b[0], mat = b[1], w = b[2], y = 0.004 + i * 0.001;
      G.box(g, '边线_横前_' + i, [0, y, 2 - inset], [6 - inset * 2, 0.006, w], mat);
      G.box(g, '边线_横后_' + i, [0, y, -2 + inset], [6 - inset * 2, 0.006, w], mat);
      G.box(g, '边线_纵左_' + i, [-3 + inset, y, 0], [w, 0.006, 4 - inset * 2], mat);
      G.box(g, '边线_纵右_' + i, [3 - inset, y, 0], [w, 0.006, 4 - inset * 2], mat);
    });
    return g;
  }

  function leftWall(shell, M) {
    var g = group(shell, '左侧满洲窗墙');
    var x = -2.925;
    G.box(g, '墙身', [x, 1.425, 0], [0.15, 2.85, 4], M.plaster);
    G.box(g, '下部木护墙', [-2.83, 0.36, 0], [0.045, 0.72, 4], M.wood);
    G.box(g, '护墙上花砖带', [-2.825, 0.81, 0], [0.04, 0.18, 4], M.tileBand);
    G.box(g, '窗台压边', [-2.80, 0.915, 0], [0.075, 0.055, 4], M.woodLight);
    for (var z = -1.9; z <= 1.9; z += 0.38) {
      G.box(g, '护墙分格_' + z.toFixed(2), [-2.803, 0.36, z], [0.012, 0.7, 0.028], M.woodDark);
    }
    [1.24, 0, -1.24].forEach(function (zc, bi) {
      var bay = group(g, '满洲窗_' + (bi + 1));
      [-0.53, 0.53].forEach(function (dz, k) {
        G.box(bay, '窗边立框_' + k, [-2.795, 1.79, zc + dz], [0.075, 1.76, 0.075], M.wood);
      });
      [0.94, 2.16, 2.65].forEach(function (y, k) {
        G.box(bay, '窗横框_' + k, [-2.795, y, zc], [0.075, k === 1 ? 0.075 : 0.06, 1.06], M.wood);
      });
      G.box(bay, '窗中立梃', [-2.79, 1.55, zc], [0.055, 1.22, 0.055], M.wood);
      G.box(bay, '气窗中立梃', [-2.79, 2.405, zc], [0.055, 0.43, 0.055], M.wood);
      [-0.265, 0.265].forEach(function (dz, pi) {
        G.box(bay, '彩玻大扇_' + pi, [-2.78, 1.55, zc + dz], [0.016, 1.16, 0.47],
          [M.glass0, M.glass1, M.glass2][(bi + pi) % 3]);
        G.box(bay, '彩玻气窗_' + pi, [-2.78, 2.405, zc + dz], [0.016, 0.42, 0.47],
          pi % 2 ? M.transom1 : M.transom0);
      });
    });
    for (var i = 0; i < 14; i++) {
      G.box(g, '檐下小花格_' + i, [-2.79, 2.77, -1.82 + i * 0.28], [0.035, 0.11, 0.19], i % 3 === 0 ? M.amber : M.cream);
    }
    G.box(g, '墙顶木梁', [x, 2.95, 0], [0.22, 0.2, 4], M.woodDark);
    G.box(g, '梁下压线', [-2.80, 2.86, 0], [0.07, 0.035, 4], M.woodLight);
    return g;
  }

  function rearWall(device, shell, M) {
    var g = group(shell, '后墙_灰泥与青釉墙裙');
    G.box(g, '墙身', [0, 1.425, -1.925], [6, 2.85, 0.15], M.plaster);
    G.box(g, '青釉花砖墙裙', [0, 0.5, -1.828], [6, 1.0, 0.035], M.tileRear);
    G.box(g, '墙裙压顶', [0, 1.015, -1.805], [6, 0.06, 0.08], M.woodLight);
    G.box(g, '墙脚线', [0, 0.035, -1.80], [6, 0.07, 0.06], M.woodDark);
    G.box(g, '墙顶木梁', [0, 2.95, -1.925], [6, 0.2, 0.22], M.woodDark);
    G.box(g, '梁下压线', [0, 2.85, -1.80], [6, 0.045, 0.08], M.woodLight);
    bracket(device, g, M, '左雕花角托', -2.72, false, -1.78);
    bracket(device, g, M, '右雕花角托', 2.72, true, -1.78);
    // Framed print and clock on the rear wall.
    G.box(g, '挂画木框', [-1.55, 2.05, -1.78], [0.62, 0.82, 0.05], M.woodDark);
    G.box(g, '挂画纸', [-1.55, 2.05, -1.745], [0.52, 0.72, 0.01], M.cream);
    G.box(g, '挂画红梅', [-1.55, 2.1, -1.737], [0.06, 0.5, 0.006], M.amber, [0, 0, 18]);
    G.cylinder(g, '挂钟表盘', [1.85, 2.32, -1.75], [0.42, 0.05, 0.42], M.cream, [90, 0, 0]);
    G.box(g, '挂钟时针', [1.85, 2.39, -1.718], [0.025, 0.16, 0.012], M.woodDark);
    G.box(g, '挂钟分针', [1.92, 2.35, -1.716], [0.14, 0.022, 0.012], M.woodDark);
    // Lattice screen breaks up the blank plaster, as in the reference shop.
    var lattice = group(g, '后墙木格栅', [0.15, 1.95, -1.755]);
    G.box(lattice, '格栅外框', [0, 0, 0], [0.92, 1.18, 0.05], M.woodDark);
    G.box(lattice, '格栅芯', [0, 0, 0.03], [0.82, 1.08, 0.012], M.woodLight);
    for (var v = -3; v <= 3; v++) G.box(lattice, '格栅竖条_' + v, [v * 0.115, 0, 0.042], [0.018, 1.05, 0.014], M.woodDark);
    for (var h = -4; h <= 4; h++) G.box(lattice, '格栅横条_' + h, [0, h * 0.12, 0.044], [0.79, 0.014, 0.014], M.woodDark);
    return g;
  }

  function roundTable(scene, M, colliders, name, x, z) {
    var g = group(scene, name, [x, 0, z]);
    G.cylinder(g, '桌面', [0, 0.755, 0], [1.24, 0.075, 1.24], M.wood);
    G.cylinder(g, '桌面亮边', [0, 0.797, 0], [1.17, 0.014, 1.17], M.woodLight);
    G.cylinder(g, '桌边压线', [0, 0.73, 0], [1.28, 0.025, 1.28], M.woodDark);
    G.cylinder(g, '中央桌柱', [0, 0.39, 0], [0.16, 0.68, 0.16], M.wood);
    G.cylinder(g, '桌脚底盘', [0, 0.06, 0], [0.56, 0.07, 0.56], M.woodDark);
    for (var i = 0; i < 4; i++) {
      var a = i * Math.PI / 2;
      G.box(g, '桌脚_' + i, [Math.sin(a) * 0.22, 0.07, Math.cos(a) * 0.22], [0.1, 0.06, 0.42], M.woodDark, [0, a * 180 / Math.PI, 0]);
    }
    colliders.push({ name: name, minX: x - 0.62, maxX: x + 0.62, minZ: z - 0.62, maxZ: z + 0.62 });
    return g;
  }

  function rattanChair(scene, M, colliders, name, x, z, angle) {
    var g = group(scene, name, [x, 0, z], [0, angle, 0]);
    G.cylinder(g, '藤座底', [0, 0.45, 0], [0.44, 0.035, 0.44], M.woodDark);
    G.cylinder(g, '藤座边', [0, 0.475, 0], [0.49, 0.028, 0.49], M.wood);
    for (var s = -3; s <= 3; s++) {
      G.box(g, '座面藤条_' + s, [0, 0.494, s * 0.06], [0.42, 0.012, 0.026], M.rattan);
    }
    [-0.16, 0.16].forEach(function (px, i) {
      [-0.16, 0.16].forEach(function (pz, j) {
        G.box(g, '椅脚_' + i + '_' + j, [px * 1.06, 0.23, pz * 1.06], [0.032, 0.46, 0.032], M.wood);
      });
    });
    [-0.19, 0.19].forEach(function (px, i) {
      G.box(g, '靠背柱_' + i, [px, 0.75, 0.17], [0.032, 0.56, 0.032], M.wood, [-7, 0, 0]);
      G.box(g, '扶手_' + i, [px, 0.65, 0.01], [0.04, 0.032, 0.40], M.wood);
      G.box(g, '扶手前柱_' + i, [px, 0.54, -0.17], [0.028, 0.2, 0.028], M.wood);
    });
    // Woven cane back: real strips with gaps, not a flat printed panel.
    for (var v = -4; v <= 4; v++) {
      var vx = v * 0.041;
      G.box(g, '靠背竖藤_' + v, [vx, 0.82, 0.195 + Math.cos(vx * 6) * 0.018], [0.011, 0.30, 0.011], M.rattan, [-7, 0, 0]);
    }
    for (var h = 0; h < 7; h++) {
      var hy = 0.69 + h * 0.043;
      G.box(g, '靠背横藤_' + h, [0, hy, 0.198], [0.34, 0.011, 0.011], M.rattan, [-7, 0, 0]);
    }
    G.box(g, '靠背上框', [0, 0.99, 0.215], [0.42, 0.04, 0.04], M.wood);
    G.box(g, '靠背下框', [0, 0.66, 0.19], [0.38, 0.032, 0.035], M.wood);
    colliders.push({ name: name, minX: x - 0.28, maxX: x + 0.28, minZ: z - 0.28, maxZ: z + 0.28 });
    return g;
  }

  function teaSet(scene, M, name, x, z) {
    var g = group(scene, name, [x, 0, z]);
    G.box(g, '茶盘', [0, 0.812, 0], [0.46, 0.02, 0.36], M.woodDark);
    G.box(g, '茶盘沿左', [-0.225, 0.825, 0], [0.02, 0.014, 0.36], M.woodLight);
    G.box(g, '茶盘沿右', [0.225, 0.825, 0], [0.02, 0.014, 0.36], M.woodLight);
    // Teapot: round body, lid, curved spout and a ring handle.
    G.sphere(g, '茶壶身', [-0.07, 0.905, 0], [0.19, 0.15, 0.17], M.porcelainFloral);
    G.cylinder(g, '壶盖', [-0.07, 0.982, 0], [0.125, 0.016, 0.125], M.porcelainFloral);
    G.sphere(g, '壶钮', [-0.07, 1.0, 0], [0.036, 0.026, 0.036], M.porcelainFloral);
    G.cylinder(g, '壶嘴根', [0.055, 0.925, 0], [0.055, 0.10, 0.055], M.porcelainFloral, [0, 0, -50]);
    G.cylinder(g, '壶嘴尖', [0.11, 0.965, 0], [0.035, 0.09, 0.035], M.porcelainFloral, [0, 0, -62]);
    for (var i = 0; i < 10; i++) {
      var a = i * Math.PI * 2 / 10;
      G.cylinder(g, '壶把_' + i, [-0.19 - Math.cos(a) * 0.052, 0.91 + Math.sin(a) * 0.05, 0],
        [0.016, 0.02, 0.016], M.porcelainFloral, [0, 0, a * 180 / Math.PI]);
    }
    [[0.14, 0.12], [-0.13, 0.14]].forEach(function (p, i) {
      G.cylinder(g, '茶碟_' + i, [p[0], 0.834, p[1]], [0.115, 0.012, 0.115], M.porcelainFloral);
      G.cylinder(g, '茶杯_' + i, [p[0], 0.862, p[1]], [0.068, 0.052, 0.068], M.porcelainFloral);
      G.cylinder(g, '杯口_' + i, [p[0], 0.889, p[1]], [0.076, 0.008, 0.076], M.porcelainFloral);
      G.cylinder(g, '茶汤_' + i, [p[0], 0.894, p[1]], [0.056, 0.004, 0.056], M.tea);
    });
    // Bamboo steamer with slatted wall and pleated dumplings.
    var sx = 0.19, sz = -0.10;
    G.cylinder(g, '蒸笼底', [sx, 0.845, sz], [0.23, 0.025, 0.23], M.bamboo);
    for (var k = 0; k < 14; k++) {
      var ang = k * Math.PI * 2 / 14;
      G.box(g, '蒸笼片_' + k, [sx + Math.cos(ang) * 0.115, 0.90, sz + Math.sin(ang) * 0.115],
        [0.012, 0.1, 0.05], M.bamboo, [0, -ang * 180 / Math.PI, 0]);
    }
    G.cylinder(g, '蒸笼盖', [sx, 0.965, sz], [0.245, 0.02, 0.245], M.bamboo);
    [[-0.045, 0.02], [0.04, 0.02], [0, -0.05]].forEach(function (o, i) {
      G.sphere(g, '虾饺_' + i, [sx + o[0], 0.95, sz + o[1]], [0.065, 0.045, 0.06], M.cream);
      for (var p = 0; p < 5; p++) {
        var pa = p * Math.PI * 2 / 5;
        G.cylinder(g, '饺褶_' + i + '_' + p,
          [sx + o[0] + Math.cos(pa) * 0.03, 0.975, sz + o[1] + Math.sin(pa) * 0.028],
          [0.012, 0.018, 0.012], M.cream);
      }
    });
    return g;
  }

  function cabinet(scene, M, colliders) {
    var g = group(scene, '右侧茶柜与储物');
    [-1.25, -0.15, 0.95].forEach(function (z, i) {
      G.box(g, '柜体_' + i, [2.56, 0.55, z], [0.78, 1.1, 1.02], M.woodDark);
      G.box(g, '柜台面_' + i, [2.56, 1.13, z], [0.86, 0.06, 1.08], M.woodLight);
      G.box(g, '柜背_' + i, [2.92, 1.85, z], [0.05, 1.3, 1.0], M.wood);
      [-0.45, 0.45].forEach(function (dz, k) {
        G.box(g, '柜侧板_' + i + '_' + k, [2.56, 1.85, z + dz], [0.7, 1.3, 0.05], M.wood);
      });
      [1.35, 1.75, 2.15].forEach(function (y, s) {
        G.box(g, '隔板_' + i + '_' + s, [2.56, y, z], [0.7, 0.045, 0.96], M.woodLight);
        for (var j = 0; j < 5; j++) {
          G.cylinder(g, '茶叶罐_' + i + '_' + s + '_' + j, [2.56, y + 0.12, z - 0.38 + j * 0.19],
            [0.13, 0.22, 0.13], j % 2 ? M.tin : M.porcelain);
        }
      });
      G.box(g, '柜门框_' + i, [2.18, 0.55, z], [0.04, 0.94, 0.9], M.woodLight);
      G.box(g, '柜门芯_' + i, [2.155, 0.55, z], [0.012, 0.8, 0.76], M.wood);
      G.cylinder(g, '柜门铜钮_' + i, [2.14, 0.58, z + 0.3], [0.045, 0.045, 0.045], M.brass, [0, 0, 90]);
    });
    colliders.push({ name: '右侧茶柜', minX: 2.1, maxX: 3.0, minZ: -1.85, maxZ: 1.5 });
    return g;
  }

  function trolley(scene, M, colliders, x, z) {
    var g = group(scene, '点心车', [x, 0, z]);
    G.box(g, '车身', [0, 0.62, 0], [1.0, 0.1, 0.62], M.woodDark);
    G.box(g, '车身下框', [0, 0.3, 0], [0.9, 0.06, 0.55], M.wood);
    [-0.42, 0.42].forEach(function (px, i) {
      [-0.24, 0.24].forEach(function (pz, j) {
        G.cylinder(g, '车轮_' + i + '_' + j, [px, 0.14, pz], [0.22, 0.06, 0.22], M.woodDark, [0, 0, 90]);
      });
    });
    [0.72, 0.92].forEach(function (y, i) {
      G.box(g, '托盘_' + i, [0, y, 0], [0.92, 0.04, 0.58], M.woodLight);
      for (var k = 0; k < 3; k++) {
        G.cylinder(g, '蒸笼_' + i + '_' + k, [-0.28 + k * 0.28, y + 0.1, 0], [0.24, 0.14, 0.24], M.bamboo);
        G.cylinder(g, '蒸笼盖_' + i + '_' + k, [-0.28 + k * 0.28, y + 0.18, 0], [0.25, 0.02, 0.25], M.bamboo);
      }
    });
    colliders.push({ name: '点心车', minX: x - 0.55, maxX: x + 0.55, minZ: z - 0.38, maxZ: z + 0.38 });
    return g;
  }

  function ceiling(scene, M, lamps) {
    var g = group(scene, '天花与梁架');
    G.box(g, '天花', [0, 3.08, 0], [6, 0.08, 4], M.woodDark);
    [-1.5, -0.5, 0.5, 1.5].forEach(function (z, i) {
      G.box(g, '横梁_' + i, [0, 2.94, z], [6, 0.16, 0.16], M.woodDark);
    });
    [-1.5, 0, 1.5].forEach(function (x, i) {
      G.box(g, '纵梁_' + i, [x, 2.88, 0], [0.14, 0.14, 4], M.wood);
    });
    G.cylinder(g, '吊扇灯盘', [0, 2.99, 0], [0.58, 0.035, 0.58], M.woodLight);
    G.cylinder(g, '吊扇盘饰', [0, 2.965, 0], [0.46, 0.02, 0.46], M.brass);
    G.cylinder(g, '吊扇电机', [0, 2.82, 0], [0.28, 0.14, 0.28], M.brass);
    for (var i = 0; i < 4; i++) {
      G.box(g, '扇叶_' + i, [0, 2.79, 0], [0.95, 0.018, 0.16], M.woodLight, [0, i * 90, 0])
        .setLocalPosition(Math.cos(i * Math.PI / 2) * 0.48, 2.79, Math.sin(i * Math.PI / 2) * 0.48);
    }
    lamps.forEach(function (p, i) {
      var l = group(g, '吊灯_' + i, [p[0], 0, p[1]]);
      G.cylinder(l, '吊杆', [0, 2.98, 0], [0.018, 0.22, 0.018], M.brass);
      G.cone(l, '灯罩', [0, 2.79, 0], [0.46, 0.2, 0.46], M.cream, [180, 0, 0]);
      G.cylinder(l, '灯口', [0, 2.68, 0], [0.4, 0.02, 0.4], M.brass);
      G.cylinder(l, '暖光', [0, 2.66, 0], [0.2, 0.06, 0.2], M.glow);
    });
    return g;
  }

  function plants(scene, M) {
    var g = group(scene, '绿植');
    [[-2.55, 1.55], [-2.55, -1.45]].forEach(function (p, i) {
      var pot = group(g, '花盆_' + i, [p[0], 0, p[1]]);
      G.cylinder(pot, '青花瓷盆', [0, 0.23, 0], [0.34, 0.46, 0.34], M.porcelain);
      G.cylinder(pot, '盆沿', [0, 0.46, 0], [0.38, 0.05, 0.38], M.porcelain);
      for (var k = 0; k < 7; k++) {
        var a = k * Math.PI * 2 / 7;
        G.cylinder(pot, '叶_' + k, [Math.cos(a) * 0.12, 0.72 + (k % 3) * 0.12, Math.sin(a) * 0.12],
          [0.05, 0.5, 0.09], M.leaf, [18, a * 180 / Math.PI, 24]);
      }
    });
    return g;
  }

  function build(app) {
    var device = app.graphicsDevice;
    var root = new pc.Entity('胡闹茶楼_可走入场景');
    var M = makeMaterials(device);
    var colliders = [];

    var shell = group(root, '空店铺壳_两面墙_独立模块');
    floor(shell, M);
    leftWall(shell, M);
    rearWall(device, shell, M);
    var cols = group(shell, '端部石柱');
    column(cols, M, '左前角柱', -2.925, 1.925);
    column(cols, M, '左后角柱', -2.925, -1.925);
    column(cols, M, '右后角柱', 2.925, -1.925);
    colliders.push({ name: '左侧窗墙', minX: -3.0, maxX: -2.78, minZ: -2, maxZ: 2 });
    colliders.push({ name: '后墙', minX: -3, maxX: 3, minZ: -2.0, maxZ: -1.78 });

    var scene = group(root, '沉浸场景补充_天花与家具');
    var lamps = [[-1.4, 1.0], [0.9, -0.35], [-1.3, -1.1]];
    ceiling(scene, M, lamps);

    var tablePos = [[-1.4, 0.95], [0.85, -0.35], [-1.25, -1.1]];
    tablePos.forEach(function (p, i) {
      roundTable(scene, M, colliders, '圆桌_' + (i + 1), p[0], p[1]);
      teaSet(scene, M, '茶具点心_' + (i + 1), p[0] - 0.08, p[1] - 0.06);
      [[0, 0.82], [Math.PI / 2, 0.82], [Math.PI, 0.82]].forEach(function (c, k) {
        var a = c[0] + (i === 0 ? 0 : 0.2);
        rattanChair(scene, M, colliders, '藤椅_' + i + '_' + k,
          p[0] + Math.sin(a) * c[1], p[1] + Math.cos(a) * c[1], a * 180 / Math.PI + 180);
      });
    });

    cabinet(scene, M, colliders);
    trolley(scene, M, colliders, 1.55, -1.25);
    plants(scene, M);

    var menuEntity = group(scene, '纸菜单_可点开', [-1.4, 0.812, 1.28], [0, -18, 0]);
    G.box(menuEntity, '菜单纸', [0, 0, 0], [0.28, 0.006, 0.4], M.menu);
    var menuPos = menuEntity.getPosition().clone();

    root._colliders = colliders;
    root._menuPos = menuPos;
    root._lampPositions = lamps.map(function (p) { return [p[0], 2.66, p[1]]; });
    app.root.addChild(root);
    return root;
  }

  global.ShellModel = { build: build, buildScene: build };
})(window);
