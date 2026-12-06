/* Static GLB exporter. Handles both custom meshes and PlayCanvas primitives. */
(function (global) {
  'use strict';

  function align4(n) { return (n + 3) & ~3; }

  function base64ToBytes(b64) {
    var bin = atob(b64), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function unitGeometry(type) {
    var pos = [], nor = [], uv = [], ind = [];
    function quad(a, b, c, d, n) {
      var base = pos.length / 3;
      [a, b, c, d].forEach(function (p, i) {
        pos.push(p[0], p[1], p[2]); nor.push(n[0], n[1], n[2]);
        uv.push(i === 1 || i === 2 ? 1 : 0, i >= 2 ? 1 : 0);
      });
      ind.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    if (type === 'box') {
      quad([-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5], [0, 0, 1]);
      quad([0.5, -0.5, -0.5], [-0.5, -0.5, -0.5], [-0.5, 0.5, -0.5], [0.5, 0.5, -0.5], [0, 0, -1]);
      quad([0.5, -0.5, 0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [0.5, 0.5, 0.5], [1, 0, 0]);
      quad([-0.5, -0.5, -0.5], [-0.5, -0.5, 0.5], [-0.5, 0.5, 0.5], [-0.5, 0.5, -0.5], [-1, 0, 0]);
      quad([-0.5, 0.5, 0.5], [0.5, 0.5, 0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5], [0, 1, 0]);
      quad([-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, -0.5, 0.5], [-0.5, -0.5, 0.5], [0, -1, 0]);
    } else if (type === 'cylinder' || type === 'cone') {
      var seg = 18, topR = type === 'cone' ? 0 : 0.5, botR = 0.5;
      for (var i = 0; i <= seg; i++) {
        var a = i * Math.PI * 2 / seg, c = Math.cos(a), s = Math.sin(a);
        var base = pos.length / 3;
        pos.push(c * botR, -0.5, s * botR, c * topR, 0.5, s * topR);
        nor.push(c, type === 'cone' ? 0.45 : 0, s, c, type === 'cone' ? 0.45 : 0, s);
        uv.push(i / seg, 0, i / seg, 1);
        if (i < seg) ind.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
      }
      var bc = pos.length / 3;
      pos.push(0, -0.5, 0); nor.push(0, -1, 0); uv.push(0.5, 0.5);
      for (var j = 0; j <= seg; j++) {
        var b = j * Math.PI * 2 / seg;
        pos.push(Math.cos(b) * botR, -0.5, Math.sin(b) * botR); nor.push(0, -1, 0); uv.push(0.5 + Math.cos(b) * 0.5, 0.5 + Math.sin(b) * 0.5);
      }
      for (var k = 0; k < seg; k++) ind.push(bc, bc + 2 + k, bc + 1 + k);
      if (type === 'cylinder') {
        var tc = pos.length / 3;
        pos.push(0, 0.5, 0); nor.push(0, 1, 0); uv.push(0.5, 0.5);
        for (var t = 0; t <= seg; t++) {
          var q = t * Math.PI * 2 / seg;
          pos.push(Math.cos(q) * topR, 0.5, Math.sin(q) * topR); nor.push(0, 1, 0); uv.push(0.5 + Math.cos(q) * 0.5, 0.5 + Math.sin(q) * 0.5);
        }
        for (var u = 0; u < seg; u++) ind.push(tc, tc + 1 + u, tc + 2 + u);
      }
    } else if (type === 'sphere') {
      var lat = 10, lon = 16;
      for (var y = 0; y <= lat; y++) {
        var v = y / lat, phi = v * Math.PI;
        for (var x = 0; x <= lon; x++) {
          var th = x / lon * Math.PI * 2;
          var nx = Math.sin(phi) * Math.cos(th), ny = Math.cos(phi), nz = Math.sin(phi) * Math.sin(th);
          pos.push(nx * 0.5, ny * 0.5, nz * 0.5); nor.push(nx, ny, nz); uv.push(x / lon, v);
        }
      }
      for (var a2 = 0; a2 < lat; a2++) {
        for (var b2 = 0; b2 < lon; b2++) {
          var p0 = a2 * (lon + 1) + b2, p1 = p0 + lon + 1;
          ind.push(p0, p1, p0 + 1, p0 + 1, p1, p1 + 1);
        }
      }
    } else {
      return null;
    }
    return { positions: pos, normals: nor, uvs: uv, indices: ind };
  }

  function exportGLB(app, root) {
    var bufferChunks = [], byteOffset = 0;
    var bufferViews = [], accessors = [], materials = [], primitives = [];
    var images = [], textures = [], samplers = [];
    var materialMap = new Map(), canvasMap = new Map();

    samplers.push({ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 });

    function addBufferView(typed) {
      var bytes = new Uint8Array(typed.buffer, typed.byteOffset, typed.byteLength);
      var view = { buffer: 0, byteOffset: byteOffset, byteLength: typed.byteLength };
      bufferViews.push(view);
      bufferChunks.push(bytes);
      byteOffset = align4(byteOffset + typed.byteLength);
      return bufferViews.length - 1;
    }

    function addAccessor(typed, componentType, count, type, min, max, target) {
      var view = addBufferView(typed);
      var a = { bufferView: view, componentType: componentType, count: count, type: type };
      if (min) a.min = min;
      if (max) a.max = max;
      accessors.push(a);
      if (target !== undefined) bufferViews[view].target = target;
      return accessors.length - 1;
    }

    function imageIndex(canvas) {
      if (canvasMap.has(canvas)) return canvasMap.get(canvas);
      var bytes = base64ToBytes(canvas.toDataURL('image/png').split(',')[1]);
      var bv = addBufferView(bytes);
      images.push({ bufferView: bv, mimeType: 'image/png' });
      textures.push({ sampler: 0, source: images.length - 1 });
      var idx = textures.length - 1;
      canvasMap.set(canvas, idx);
      return idx;
    }

    function materialIndex(mat) {
      if (materialMap.has(mat)) return materialMap.get(mat);
      var pbr = {
        baseColorFactor: mat._exportColor ? [mat._exportColor[0], mat._exportColor[1], mat._exportColor[2], 1]
          : [mat.diffuse.r, mat.diffuse.g, mat.diffuse.b, 1],
        metallicFactor: mat.useMetalness ? mat.metalness : 0,
        roughnessFactor: mat.useMetalness ? 1 - (mat.gloss === undefined ? 0.35 : mat.gloss) : 0.8
      };
      if (mat._exportCanvas) pbr.baseColorTexture = { index: imageIndex(mat._exportCanvas) };
      var def = { name: mat.name || 'material_' + materials.length, pbrMetallicRoughness: pbr, doubleSided: true };
      materials.push(def);
      var idx = materials.length - 1;
      materialMap.set(mat, idx);
      return idx;
    }

    function walk(entity) {
      if (entity.render && entity.render.meshInstances) {
        var world = entity.getWorldTransform();
        entity.render.meshInstances.forEach(function (mi) {
          var m = mi.mesh;
          var data = null;
          if (m) {
            try {
              var p = m.getPositions(), n = m.getNormals(), u = m.getUvs(0), ii = m.getIndices();
              if (p && ii) data = { positions: p, normals: n, uvs: u, indices: ii };
            } catch (err) { data = null; }
          }
          if (!data && entity.render.type) data = unitGeometry(entity.render.type);
          if (!data) return;
          var pos = data.positions, nor = data.normals, uv = data.uvs, ind = data.indices;
          var count = pos.length / 3;
          var wp = new Float32Array(pos.length), wn = new Float32Array(pos.length);
          var wu = new Float32Array(count * 2), wi = new Uint32Array(ind.length);
          var v = new pc.Vec3(), nv = new pc.Vec3();
          var min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
          for (var i = 0; i < pos.length; i += 3) {
            v.set(pos[i], pos[i + 1], pos[i + 2]);
            world.transformPoint(v, v);
            wp[i] = v.x; wp[i + 1] = v.y; wp[i + 2] = v.z;
            min[0] = Math.min(min[0], v.x); min[1] = Math.min(min[1], v.y); min[2] = Math.min(min[2], v.z);
            max[0] = Math.max(max[0], v.x); max[1] = Math.max(max[1], v.y); max[2] = Math.max(max[2], v.z);
            if (nor) {
              nv.set(nor[i], nor[i + 1], nor[i + 2]);
              world.transformVector(nv, nv); nv.normalize();
              wn[i] = nv.x; wn[i + 1] = nv.y; wn[i + 2] = nv.z;
            }
          }
          for (var uu = 0; uu < count; uu++) {
            wu[uu * 2] = uv && uv[uu * 2] !== undefined ? uv[uu * 2] : 0;
            wu[uu * 2 + 1] = uv && uv[uu * 2 + 1] !== undefined ? uv[uu * 2 + 1] : 0;
          }
          for (var k = 0; k < ind.length; k++) wi[k] = ind[k];
          var aPos = addAccessor(wp, 5126, count, 'VEC3', min, max, 34962);
          var aNor = addAccessor(wn, 5126, count, 'VEC3', null, null, 34962);
          var aUv = addAccessor(wu, 5126, count, 'VEC2', null, null, 34962);
          var aIdx = addAccessor(wi, 5125, ind.length, 'SCALAR', null, null, 34963);
          primitives.push({
            attributes: { POSITION: aPos, NORMAL: aNor, TEXCOORD_0: aUv },
            indices: aIdx,
            material: materialIndex(mi.material)
          });
        });
      }
      for (var c = 0; c < entity.children.length; c++) walk(entity.children[c]);
    }

    walk(root);

    var binLength = byteOffset;
    var json = {
      asset: { version: '2.0', generator: 'WorkBuddy PlayCanvas walk-in teahouse' },
      scene: 0,
      scenes: [{ nodes: [0] }],
      nodes: [{ name: root.name || 'teahouse', mesh: 0 }],
      meshes: [{ name: 'walk-in-teahouse', primitives: primitives }],
      materials: materials,
      textures: textures,
      samplers: samplers,
      images: images,
      accessors: accessors,
      bufferViews: bufferViews,
      buffers: [{ byteLength: binLength }]
    };

    var jsonBytes = new TextEncoder().encode(JSON.stringify(json));
    var jsonPad = (4 - jsonBytes.length % 4) % 4;
    var binPad = (4 - binLength % 4) % 4;
    var jsonLen = jsonBytes.length + jsonPad;
    var binLen = binLength + binPad;
    var total = 12 + 8 + jsonLen + 8 + binLen;
    var out = new Uint8Array(total), dv = new DataView(out.buffer);
    dv.setUint32(0, 0x46546C67, true);
    dv.setUint32(4, 2, true);
    dv.setUint32(8, total, true);
    dv.setUint32(12, jsonLen, true);
    dv.setUint32(16, 0x4E4F534A, true);
    out.set(jsonBytes, 20);
    var off = 20 + jsonLen;
    dv.setUint32(off, binLen, true);
    dv.setUint32(off + 4, 0x004E4942, true);
    var bo = off + 8;
    bufferChunks.forEach(function (chunk) { out.set(chunk, bo); bo += chunk.length; });
    return new Blob([out], { type: 'model/gltf-binary' });
  }

  function download(app, root, filename) {
    var blob = exportGLB(app, root);
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = filename || '胡闹茶楼_可走入场景.glb';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  }

  global.ShellGLB = { export: exportGLB, download: download };
})(window);
