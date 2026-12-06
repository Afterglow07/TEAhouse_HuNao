/* Procedural canvas textures for the two-wall Cantonese teahouse shell. */
(function (global) {
  'use strict';

  function mulberry32(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  function makeCanvas(w, h) {
    var c = document.createElement('canvas');
    c.width = w; c.height = h;
    return c;
  }

  function terrazzo(size) {
    size = size || 1024;
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(20261129);
    x.fillStyle = '#d8cdb3'; x.fillRect(0, 0, size, size);
    for (var i = 0; i < 90; i++) {
      var gx = r() * size, gy = r() * size, rad = 60 + r() * 180;
      var g = x.createRadialGradient(gx, gy, 0, gx, gy, rad);
      g.addColorStop(0, 'rgba(255,246,218,0.16)');
      g.addColorStop(1, 'rgba(255,246,218,0)');
      x.fillStyle = g; x.fillRect(gx - rad, gy - rad, rad * 2, rad * 2);
    }
    var chips = ['#7d8d75', '#a39b84', '#b98e6c', '#627166', '#efe6cf', '#c9bfa6', '#8f9a86'];
    for (var j = 0; j < 16000; j++) {
      var px = r() * size, py = r() * size, pr = 0.6 + r() * 2.4;
      x.globalAlpha = 0.35 + r() * 0.5;
      x.fillStyle = chips[(r() * chips.length) | 0];
      x.beginPath();
      x.moveTo(px, py - pr);
      x.lineTo(px + pr * (0.7 + r() * 0.6), py);
      x.lineTo(px + pr * (r() - 0.4), py + pr);
      x.lineTo(px - pr * (0.6 + r() * 0.5), py + pr * 0.3);
      x.closePath(); x.fill();
    }
    x.globalAlpha = 1;
    return c;
  }

  function plaster(size) {
    size = size || 512;
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(77123);
    x.fillStyle = '#e7cba0'; x.fillRect(0, 0, size, size);
    for (var i = 0; i < 700; i++) {
      var px = r() * size, py = r() * size, rad = 8 + r() * 60;
      var g = x.createRadialGradient(px, py, 0, px, py, rad);
      g.addColorStop(0, r() > 0.5 ? 'rgba(255,240,207,0.13)' : 'rgba(151,111,74,0.09)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      x.fillStyle = g; x.fillRect(px - rad, py - rad, rad * 2, rad * 2);
    }
    return c;
  }

  function wood(size, base) {
    size = size || 512; base = base || '#583820';
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(4412);
    x.fillStyle = base; x.fillRect(0, 0, size, size);
    for (var i = 0; i < 260; i++) {
      var y = r() * size;
      x.strokeStyle = r() > 0.45 ? 'rgba(24,12,5,0.11)' : 'rgba(196,143,86,0.10)';
      x.lineWidth = 0.5 + r() * 2.4;
      x.beginPath(); x.moveTo(0, y);
      for (var px = 0; px <= size; px += 32) x.lineTo(px, y + Math.sin(px * 0.02 + i) * (1 + r() * 2));
      x.stroke();
    }
    x.strokeStyle = 'rgba(18,10,4,0.35)'; x.lineWidth = 3;
    for (var s = 1; s < 4; s++) { x.beginPath(); x.moveTo(0, s * size / 4); x.lineTo(size, s * size / 4); x.stroke(); }
    return c;
  }

  function floralTile(size) {
    size = size || 512;
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(90210);
    var n = 8, cell = size / n;
    x.fillStyle = '#d8cba6'; x.fillRect(0, 0, size, size);
    var greens = ['#2f5b47', '#33634d', '#2a5341', '#386a52'];
    for (var iy = 0; iy < n; iy++) {
      for (var ix = 0; ix < n; ix++) {
        x.fillStyle = greens[(r() * greens.length) | 0];
        x.fillRect(ix * cell + 1.5, iy * cell + 1.5, cell - 3, cell - 3);
      }
    }
    // Four-petal blooms sit on the tile intersections, like the reference dado.
    for (var gy = 1; gy < n; gy++) {
      for (var gx = 1; gx < n; gx++) {
        var cx = gx * cell, cy = gy * cell, pr = cell * 0.24;
        x.fillStyle = '#f2e6c8';
        for (var p = 0; p < 4; p++) {
          var a = p * Math.PI / 2;
          x.beginPath();
          x.ellipse(cx + Math.cos(a) * pr * 0.8, cy + Math.sin(a) * pr * 0.8, pr * 0.62, pr * 0.42, a, 0, Math.PI * 2);
          x.fill();
        }
        x.fillStyle = '#d78f7d'; x.beginPath(); x.arc(cx, cy, pr * 0.34, 0, Math.PI * 2); x.fill();
        x.fillStyle = '#f6d9a8'; x.beginPath(); x.arc(cx, cy, pr * 0.16, 0, Math.PI * 2); x.fill();
      }
    }
    return c;
  }

  function glassPanel(w, h, variant) {
    w = w || 384; h = h || 1024; variant = variant || 0;
    var c = makeCanvas(w, h), x = c.getContext('2d'), r = mulberry32(1300 + variant * 977);
    var g = x.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#fff4cf'); g.addColorStop(0.5, '#f6dda0'); g.addColorStop(1, '#f2e8c8');
    x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (var i = 0; i < 220; i++) {
      x.globalAlpha = 0.05 + r() * 0.08;
      x.fillStyle = r() > 0.5 ? '#ffffff' : '#d9a85c';
      x.beginPath(); x.arc(r() * w, r() * h, 2 + r() * 16, 0, Math.PI * 2); x.fill();
    }
    x.globalAlpha = 1;
    x.strokeStyle = '#264a37'; x.lineCap = 'round'; x.lineJoin = 'round';
    // Leadwork: one centre mullion plus a few cross bars.
    x.lineWidth = Math.max(5, w * 0.022);
    x.beginPath(); x.moveTo(w * 0.5, 0); x.lineTo(w * 0.5, h); x.stroke();
    x.lineWidth = Math.max(4, w * 0.016);
    [0.16, 0.43, 0.7, 0.9].forEach(function (fy) {
      x.beginPath(); x.moveTo(0, h * fy); x.lineTo(w, h * fy); x.stroke();
    });
    var fills = ['#f2c33c', '#e8ad2b', '#d56248', '#e8c65c', '#b9c86a', '#f0d98b'];
    function blob(cx, cy, rad, color) {
      x.fillStyle = color; x.strokeStyle = '#264a37'; x.lineWidth = Math.max(4, w * 0.018);
      x.beginPath();
      for (var k = 0; k < 8; k++) {
        var a = k * Math.PI / 4;
        var rr = rad * (k % 2 ? 0.62 : 1);
        var px = cx + Math.cos(a) * rr, py = cy + Math.sin(a) * rr * 1.12;
        if (k === 0) x.moveTo(px, py); else x.lineTo(px, py);
      }
      x.closePath(); x.fill(); x.stroke();
    }
    function diamond(cx, cy, rad, color) {
      x.fillStyle = color; x.strokeStyle = '#264a37'; x.lineWidth = Math.max(4, w * 0.018);
      x.beginPath(); x.moveTo(cx, cy - rad); x.lineTo(cx + rad * 0.68, cy);
      x.lineTo(cx, cy + rad); x.lineTo(cx - rad * 0.68, cy); x.closePath(); x.fill(); x.stroke();
    }
    var ys = [0.08, 0.29, 0.56, 0.8, 0.96];
    for (var yi = 0; yi < ys.length; yi++) {
      var side = yi % 2 ? 1 : -1;
      var cx = side < 0 ? w * (0.24 + r() * 0.05) : w * (0.76 - r() * 0.05);
      if (yi % 2 === 0) blob(cx, h * ys[yi], w * 0.17, fills[(variant + yi) % fills.length]);
      else diamond(cx, h * ys[yi], w * 0.14, fills[(variant + yi + 2) % fills.length]);
      x.fillStyle = '#e7d9a4'; x.strokeStyle = '#264a37'; x.lineWidth = 3;
      x.beginPath(); x.arc(w * 0.5, h * ys[yi], w * 0.035, 0, Math.PI * 2); x.fill(); x.stroke();
    }
    return c;
  }

  function transomGlass(w, h, variant) {
    w = w || 384; h = h || 160;
    var c = makeCanvas(w, h), x = c.getContext('2d'), r = mulberry32(500 + variant);
    var g = x.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, '#fff2cd'); g.addColorStop(1, '#f4d99b');
    x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.strokeStyle = '#264a37'; x.lineWidth = Math.max(4, w * 0.016);
    x.beginPath(); x.moveTo(w * 0.5, 0); x.lineTo(w * 0.5, h); x.stroke();
    var colors = ['#f1c43f', '#d6624a', '#a9c06a', '#efd687'];
    for (var i = 0; i < 3; i++) {
      var cx = i === 1 ? w * 0.5 : w * (i === 0 ? 0.25 : 0.75);
      var cy = h * (0.3 + (i % 2) * 0.38);
      x.fillStyle = colors[(variant + i) % colors.length]; x.strokeStyle = '#264a37'; x.lineWidth = 4;
      x.beginPath();
      x.moveTo(cx, cy - h * 0.2); x.lineTo(cx + w * 0.1, cy);
      x.lineTo(cx, cy + h * 0.2); x.lineTo(cx - w * 0.1, cy); x.closePath(); x.fill(); x.stroke();
    }
    return c;
  }

  function rattan(size) {
    size = size || 512;
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(6301);
    x.fillStyle = '#b98a4c'; x.fillRect(0, 0, size, size);
    var cell = 22;
    for (var y = 0; y < size; y += cell) {
      for (var px = 0; px < size; px += cell) {
        x.fillStyle = '#8a5f31';
        x.fillRect(px + 2, y + 2, cell - 4, cell - 4);
        x.fillStyle = '#d2a665';
        x.fillRect(px + 4, y + 4, cell - 8, cell - 8);
        x.fillStyle = 'rgba(74,45,20,0.45)';
        x.fillRect(px + cell / 2 - 1, y + 3, 2, cell - 6);
        x.fillRect(px + 3, y + cell / 2 - 1, cell - 6, 2);
        x.fillStyle = 'rgba(255,228,170,0.16)';
        x.fillRect(px + 5, y + 5, cell - 10, 3);
      }
    }
    return c;
  }

  function menuPaper(w, h) {
    w = w || 512; h = h || 768;
    var c = makeCanvas(w, h), x = c.getContext('2d'), r = mulberry32(8812);
    x.fillStyle = '#f1e7cd'; x.fillRect(0, 0, w, h);
    x.strokeStyle = '#2b503b'; x.lineWidth = 6;
    x.strokeRect(18, 18, w - 36, h - 36);
    x.lineWidth = 2; x.strokeRect(30, 30, w - 60, h - 60);
    x.fillStyle = '#2b503b';
    x.font = 'bold 46px SimSun, serif'; x.textAlign = 'center';
    x.fillText('点心单', w / 2, 96);
    x.font = '18px Microsoft YaHei, sans-serif';
    x.fillText('胡闹茶楼', w / 2, 128);
    x.textAlign = 'left'; x.font = '20px Microsoft YaHei, sans-serif';
    for (var i = 0; i < 8; i++) {
      var y = 180 + i * 66;
      x.strokeStyle = '#2b503b'; x.lineWidth = 2;
      x.strokeRect(60, y - 12, 22, 22);
      x.beginPath(); x.moveTo(104, y); x.lineTo(w - 110, y); x.stroke();
      x.fillStyle = '#7a6a48'; x.fillRect(w - 88, y - 8, 28, 10);
    }
    x.strokeStyle = '#a44536'; x.lineWidth = 5;
    x.strokeRect(w - 150, h - 160, 96, 96);
    x.fillStyle = '#a44536'; x.font = 'bold 30px SimSun, serif'; x.textAlign = 'center';
    x.fillText('点', w - 102, h - 120); x.fillText('心', w - 102, h - 82);
    for (var s = 0; s < 900; s++) {
      x.globalAlpha = 0.03 + r() * 0.05;
      x.fillStyle = r() > 0.5 ? '#8a7550' : '#ffffff';
      x.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);
    }
    x.globalAlpha = 1;
    return c;
  }

  function porcelainFloral(size) {
    size = size || 512;
    var c = makeCanvas(size, size), x = c.getContext('2d'), r = mulberry32(31415);
    x.fillStyle = '#f5f2e8'; x.fillRect(0, 0, size, size);
    var g = x.createLinearGradient(0, 0, size, size);
    g.addColorStop(0, 'rgba(255,255,255,0.55)');
    g.addColorStop(0.5, 'rgba(255,255,255,0)');
    g.addColorStop(1, 'rgba(190,180,150,0.10)');
    x.fillStyle = g; x.fillRect(0, 0, size, size);
    // Sprigs of plum blossom, like the reference teapot and cups.
    for (var s = 0; s < 7; s++) {
      var bx = r() * size, by = r() * size;
      x.strokeStyle = '#4e7a55'; x.lineWidth = 3;
      x.beginPath(); x.moveTo(bx, by + 70);
      x.quadraticCurveTo(bx + 16, by + 20, bx + 4, by - 40);
      x.stroke();
      for (var k = 0; k < 5; k++) {
        var a = k * 1.257 + r() * 0.3;
        var px = bx + 4 + Math.cos(a) * (18 + r() * 12), py = by - 12 + Math.sin(a) * (14 + r() * 10);
        x.fillStyle = k % 2 ? '#d98b92' : '#e9a9ad';
        for (var p = 0; p < 5; p++) {
          var pa = p * Math.PI * 2 / 5;
          x.beginPath();
          x.ellipse(px + Math.cos(pa) * 8, py + Math.sin(pa) * 8, 7, 4.5, pa, 0, Math.PI * 2);
          x.fill();
        }
        x.fillStyle = '#e8c35e'; x.beginPath(); x.arc(px, py, 3.5, 0, Math.PI * 2); x.fill();
      }
    }
    x.strokeStyle = '#3f6c4d'; x.lineWidth = 5;
    x.strokeRect(10, 10, size - 20, size - 20);
    x.lineWidth = 2; x.strokeRect(22, 22, size - 44, size - 44);
    return c;
  }

  global.ShellTextures = {
    terrazzo: terrazzo,
    plaster: plaster,
    wood: wood,
    floralTile: floralTile,
    glassPanel: glassPanel,
    transomGlass: transomGlass,
    rattan: rattan,
    menuPaper: menuPaper,
    porcelainFloral: porcelainFloral
  };
})(window);
