/* Small PlayCanvas geometry + material helpers used by the shell builder. */
(function (global) {
  'use strict';

  function material(device, canvas, opts) {
    opts = opts || {};
    var tex = new pc.Texture(device, {
      width: canvas.width,
      height: canvas.height,
      format: pc.PIXELFORMAT_RGBA8,
      mipmaps: true,
      addressU: pc.ADDRESS_REPEAT,
      addressV: pc.ADDRESS_REPEAT,
      minFilter: pc.FILTER_LINEAR_MIPMAP_LINEAR,
      magFilter: pc.FILTER_LINEAR
    });
    tex.setSource(canvas);
    tex.anisotropy = 8;

    var m = new pc.StandardMaterial();
    m.diffuse = new pc.Color(1, 1, 1);
    m.diffuseMap = tex;
    m.diffuseMapTiling = new pc.Vec2(opts.tileU || 1, opts.tileV || 1);
    if (opts.offsetU || opts.offsetV) m.diffuseMapOffset = new pc.Vec2(opts.offsetU || 0, opts.offsetV || 0);
    m.useMetalness = !!opts.metalness;
    if (m.useMetalness) { m.metalness = opts.metalness; m.gloss = opts.gloss === undefined ? 0.35 : opts.gloss; }
    else { m.shininess = opts.shininess === undefined ? 16 : opts.shininess; m.specular = new pc.Color(0.10, 0.10, 0.10); }
    if (opts.emissive) {
      m.emissive = new pc.Color(opts.emissive[0], opts.emissive[1], opts.emissive[2]);
      m.emissiveMap = tex;
      m.emissiveMapTiling = m.diffuseMapTiling.clone();
    }
    if (opts.opacity !== undefined && opts.opacity < 1) { m.opacity = opts.opacity; m.blendType = pc.BLEND_NORMAL; }
    m.update();
    m._exportCanvas = canvas;
    return m;
  }

  function plainMaterial(color, opts) {
    opts = opts || {};
    var m = new pc.StandardMaterial();
    m.diffuse = new pc.Color(color[0], color[1], color[2]);
    m.useMetalness = false;
    m.shininess = opts.shininess === undefined ? 18 : opts.shininess;
    m.specular = new pc.Color(0.08, 0.08, 0.08);
    if (opts.emissive) m.emissive = new pc.Color(opts.emissive[0], opts.emissive[1], opts.emissive[2]);
    m.update();
    m._exportColor = color;
    return m;
  }

  function mesh(device, positions, normals, uvs, indices) {
    var m = new pc.Mesh(device);
    m.setPositions(positions);
    if (normals) m.setNormals(normals);
    if (uvs) m.setUvs(0, uvs);
    if (indices) m.setIndices(indices);
    m.update(pc.PRIMITIVE_TRIANGLES);
    return m;
  }

  function meshEntity(parent, name, m, mat, pos) {
    var e = new pc.Entity(name);
    if (pos) e.setLocalPosition(pos[0], pos[1], pos[2]);
    var mi = new pc.MeshInstance(m, mat, e);
    e.addComponent('render', { meshInstances: [mi], castShadows: false, receiveShadows: false });
    parent.addChild(e);
    return e;
  }

  function box(parent, name, pos, scale, mat, rot) {
    var e = new pc.Entity(name);
    e.setLocalPosition(pos[0], pos[1], pos[2]);
    if (rot) e.setLocalEulerAngles(rot[0], rot[1], rot[2]);
    e.addComponent('render', { type: 'box', material: mat, castShadows: false, receiveShadows: false });
    e.setLocalScale(scale[0], scale[1], scale[2]);
    parent.addChild(e);
    return e;
  }

  function cylinder(parent, name, pos, scale, mat, rot) {
    var e = new pc.Entity(name);
    e.setLocalPosition(pos[0], pos[1], pos[2]);
    if (rot) e.setLocalEulerAngles(rot[0], rot[1], rot[2]);
    e.addComponent('render', { type: 'cylinder', material: mat, castShadows: false, receiveShadows: false });
    e.setLocalScale(scale[0], scale[1], scale[2]);
    parent.addChild(e);
    return e;
  }

  function cone(parent, name, pos, scale, mat, rot) {
    var e = new pc.Entity(name);
    e.setLocalPosition(pos[0], pos[1], pos[2]);
    if (rot) e.setLocalEulerAngles(rot[0], rot[1], rot[2]);
    e.addComponent('render', { type: 'cone', material: mat, castShadows: false, receiveShadows: false });
    e.setLocalScale(scale[0], scale[1], scale[2]);
    parent.addChild(e);
    return e;
  }

  function sphere(parent, name, pos, scale, mat, rot) {
    var e = new pc.Entity(name);
    e.setLocalPosition(pos[0], pos[1], pos[2]);
    if (rot) e.setLocalEulerAngles(rot[0], rot[1], rot[2]);
    e.addComponent('render', { type: 'sphere', material: mat, castShadows: false, receiveShadows: false });
    e.setLocalScale(scale[0], scale[1], scale[2]);
    parent.addChild(e);
    return e;
  }

  function v3(p) { return p instanceof pc.Vec3 ? p : new pc.Vec3(p[0], p[1], p[2]); }

  // Tube along a polyline. Used for the carved corner scrollwork.
  function tube(device, parent, name, points, radius, mat, sides) {
    sides = sides || 8;
    var pts = points.map(v3);
    var pos = [], nor = [], uv = [], idx = [];
    for (var i = 0; i < pts.length; i++) {
      var tangent;
      if (i === 0) tangent = pts[1].clone().sub(pts[0]).normalize();
      else if (i === pts.length - 1) tangent = pts[i].clone().sub(pts[i - 1]).normalize();
      else tangent = pts[i + 1].clone().sub(pts[i - 1]).normalize();
      var ref = Math.abs(tangent.y) < 0.9 ? new pc.Vec3(0, 1, 0) : new pc.Vec3(1, 0, 0);
      var side = new pc.Vec3().cross(tangent, ref).normalize();
      var up = new pc.Vec3().cross(side, tangent).normalize();
      for (var j = 0; j < sides; j++) {
        var a = j * Math.PI * 2 / sides;
        var n = side.clone().mulScalar(Math.cos(a)).add(up.clone().mulScalar(Math.sin(a))).normalize();
        var p = pts[i].clone().add(n.clone().mulScalar(radius));
        pos.push(p.x, p.y, p.z); nor.push(n.x, n.y, n.z);
        uv.push(i / Math.max(1, pts.length - 1), j / sides);
      }
    }
    for (var r = 0; r < pts.length - 1; r++) {
      for (var s = 0; s < sides; s++) {
        var a0 = r * sides + s, a1 = r * sides + (s + 1) % sides;
        var b0 = (r + 1) * sides + s, b1 = (r + 1) * sides + (s + 1) % sides;
        idx.push(a0, b0, a1, a1, b0, b1);
      }
    }
    return meshEntity(parent, name, mesh(device, pos, nor, uv, idx), mat);
  }

  function bezier(p0, p1, p2, p3, steps) {
    var out = [];
    for (var i = 0; i <= steps; i++) {
      var t = i / steps, u = 1 - t;
      out.push(new pc.Vec3(
        u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
        u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
        u * u * u * p0[2] + 3 * u * u * t * p1[2] + 3 * u * t * t * p2[2] + t * t * t * p3[2]
      ));
    }
    return out;
  }

  global.ShellGeometry = {
    material: material,
    plainMaterial: plainMaterial,
    mesh: mesh,
    meshEntity: meshEntity,
    box: box,
    cylinder: cylinder,
    cone: cone,
    sphere: sphere,
    tube: tube,
    bezier: bezier
  };
})(window);
