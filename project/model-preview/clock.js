// 店内动态挂钟：不改动 Hi3D 原始模型，在后墙空位叠加一个真正的 3D 表盘。
// 三个时段显示不同时间，让「清早/近午/夜里」一眼可辨。
import * as T from 'three';

const TIMES = {
  morning: { hour: 6, minute: 10, label: '06:10' },
  noon:    { hour: 11, minute: 45, label: '11:45' },
  night:   { hour: 21, minute: 30, label: '21:30' }
};

function drawFace(hour, minute, phase = 0) {
  const S = 512, c = S / 2, R = 232;
  const cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d');

  // 表盘底：米白 + 轻微做旧
  g.beginPath(); g.arc(c, c, R, 0, Math.PI * 2);
  g.fillStyle = '#f3ecdc'; g.fill();
  g.lineWidth = 10; g.strokeStyle = '#5c3c22'; g.stroke();
  g.beginPath(); g.arc(c, c, R - 14, 0, Math.PI * 2);
  g.lineWidth = 2; g.strokeStyle = '#b9a17c'; g.stroke();

  // 12 个刻度
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    const r1 = R - 34, r2 = R - 18;
    g.beginPath();
    g.moveTo(c + Math.cos(a) * r1, c + Math.sin(a) * r1);
    g.lineTo(c + Math.cos(a) * r2, c + Math.sin(a) * r2);
    g.lineWidth = i % 3 === 0 ? 7 : 4;
    g.strokeStyle = '#4a3520'; g.stroke();
  }
  // 数字
  g.font = 'bold 46px Georgia, serif';
  g.fillStyle = '#3d2b1a'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const n of [12, 3, 6, 9]) {
    const a = (n / 12) * Math.PI * 2 - Math.PI / 2;
    g.fillText(String(n), c + Math.cos(a) * (R - 68), c + Math.sin(a) * (R - 68));
  }

  // 时针 / 分针（分针带平滑过渡）
  const hA = ((hour % 12) + minute / 60) / 12 * Math.PI * 2 - Math.PI / 2;
  const mA = (minute + phase) / 60 * Math.PI * 2 - Math.PI / 2;
  const hand = (angle, len, w, color) => {
    g.save(); g.translate(c, c); g.rotate(angle);
    g.beginPath(); g.moveTo(-w, 0); g.lineTo(0, -len); g.lineTo(w, 0); g.lineTo(0, 14);
    g.closePath(); g.fillStyle = color; g.fill(); g.restore();
  };
  hand(hA, R * 0.52, 11, '#33261a');
  hand(mA, R * 0.76, 7, '#4a3520');
  g.beginPath(); g.arc(c, c, 13, 0, Math.PI * 2); g.fillStyle = '#8a2f22'; g.fill();

  // 木质外框
  g.beginPath(); g.arc(c, c, R + 6, 0, Math.PI * 2);
  g.lineWidth = 18; g.strokeStyle = '#6b4426'; g.stroke();
  return cv;
}

export function createClock(scene, T3 = T) {
  const tex = new T3.CanvasTexture(drawFace(6, 10));
  tex.colorSpace = T3.SRGBColorSpace;
  const mat = new T3.MeshBasicMaterial({ map: tex, transparent: true, side: T3.DoubleSide });
  const mesh = new T3.Mesh(new T3.PlaneGeometry(0.44, 0.44), mat);
  // 后墙空位：z=-1.52 平面，茶柜上方偏左，正对门口
  mesh.position.set(0.24, 1.78, -1.495);
  mesh.rotation.set(0, 0, 0);
  mesh.renderOrder = 3;
  scene.add(mesh);

  let current = 'morning';
  function setTime(name, animate = false) {
    const t = TIMES[name] || TIMES.morning;
    current = name;
    if (!animate) {
      tex.image = drawFace(t.hour, t.minute);
      tex.needsUpdate = true;
      return;
    }
    // 分针平滑走过 40 分钟，约 1.4 秒
    const start = performance.now();
    const tick = (now) => {
      const p = Math.min(1, (now - start) / 1400);
      tex.image = drawFace(t.hour, t.minute - 40 * (1 - p));
      tex.needsUpdate = true;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  return {
    mesh,
    setTime,
    get time() { return current; },
    get label() { return TIMES[current].label; }
  };
}

export const CLOCK_TIMES = TIMES;
