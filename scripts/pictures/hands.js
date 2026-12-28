/* Two hands on the keys. The model in hand.glb is a real hand with joints ("generic-hand" of the WebXR Input Profiles, see THIRD-PARTY-NOTICES.txt).
   The joints bend until every fingertip is where scene.js puts it. Then the hands are drawn flat: an outline, a shaded side, and a shadow on the keys. */
const Hands = (() => {
  const RAD = Math.PI / 180, UP = [0, 0, 1], LIGHT = unit([-.55, .3, .78]);
  const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], times = (m, p) => [0, 1, 2].map(r => m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2]);
  const spin = ([x, y, z], degrees) => {  // A turn round an axis
    const c = Math.cos(degrees * RAD), s = Math.sin(degrees * RAD), k = 1 - c;
    return [[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]];
  };
  const about = (p, axis, degrees) => { const m = spin(axis, degrees); return {m, t: sub(p, times(m, p))}; };  // The same round a joint
  const after = (a, b) => ({m: a.m.map(r => [0, 1, 2].map(c => r[0] * b.m[0][c] + r[1] * b.m[1][c] + r[2] * b.m[2][c])), t: add(times(a.m, b.t), a.t)}), move = (a, p) => add(times(a.m, p), a.t);
  let model = null;

  async function load(url) {  // A .glb: a page of JSON, then the numbers
    const b = await (await fetch(url)).arrayBuffer(), n = new DataView(b).getUint32(12, true), j = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 20, n)));
    const read = i => {
      const a = j.accessors[i], size = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16}[a.type] * a.count, Numbers = {5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array}[a.componentType];
      const from = 28 + n + (j.bufferViews[a.bufferView].byteOffset || 0) + (a.byteOffset || 0); return new Numbers(b.slice(from, from + size * Numbers.BYTES_PER_ELEMENT));
    };
    const {attributes, indices} = j.meshes[0].primitives[0], P = read(attributes.POSITION), J = read(attributes.JOINTS_0), S = read(attributes.WEIGHTS_0), I = read(indices), back = read(j.skins[0].inverseBindMatrices);
    const hand = (x, y, z) => [z * 1000, -y * 1000, x * 1000];  // A right hand flat on the table: x to the right, y forward, z up
    const joints = Array.from({length: 25}, (_, i) => { const m = back.slice(16 * i, 16 * i + 16); return hand(...times([[m[0], m[1], m[2]], [m[4], m[5], m[6]], [m[8], m[9], m[10]]], [m[12], m[13], m[14]]).map(v => -v)); });
    const seen = new Map(), at = [], pull = [], faces = [], one = Array.from({length: P.length / 3}, (_, i) => {  // Corners in the same place become one
      const p = hand(P[3 * i], P[3 * i + 1], P[3 * i + 2]), key = p.map(v => v.toFixed(2)).join();
      if (!seen.has(key)) { seen.set(key, at.length); at.push(p); pull.push(new Float32Array(25)); for (let k = 0; k < 4; k++) pull[at.length - 1][J[4 * i + k]] += S[4 * i + k]; }
      return seen.get(key);
    });
    for (let t = 0; t < I.length; t += 3) { const f = [one[I[t]], one[I[t + 1]], one[I[t + 2]]]; if (new Set(f).size === 3) faces.push(f); }
    model = {...finer(finer({at, pull, faces})), joints};
    const near = model.at.map(() => new Set()); for (const f of model.faces) for (const i of f) for (const k of f) near[i].add(k);
    model.near = near.map(all => [...all]);
  }
  function finer({at, pull, faces}) {  // Loop's subdivision: four triangles out of each, and smoother
    const edges = new Map(), near = at.map(() => new Set()), rim = at.map(() => []), key = (a, b) => a < b ? a * 1e5 + b : b * 1e5 + a;
    for (const f of faces) for (let k = 0; k < 3; k++) { const a = f[k], b = f[(k + 1) % 3], e = key(a, b); near[a].add(b); near[b].add(a); if (!edges.has(e)) edges.set(e, {a, b, over: []}); edges.get(e).over.push(f[(k + 2) % 3]); }
    for (const e of edges.values()) if (e.over.length < 2) { rim[e.a].push(e.b); rim[e.b].push(e.a); }
    const blend = (list, parts) => [at, pull].map(all => { const out = new Float32Array(all[0].length); list.forEach((i, k) => { for (let c = 0; c < out.length; c++) out[c] += all[i][c] * parts[k]; }); return out; });
    const now = at.map((_, i) => {
      if (rim[i].length) return rim[i].length === 2 ? blend([i, ...rim[i]], [.75, .125, .125]) : blend([i], [1]);
      const all = [...near[i]], b = all.length === 3 ? 3 / 16 : 3 / (8 * all.length); return blend([i, ...all], [1 - all.length * b, ...all.map(() => b)]);
    });
    for (const e of edges.values()) e.i = now.push(e.over.length < 2 ? blend([e.a, e.b], [.5, .5]) : blend([e.a, e.b, ...e.over.slice(0, 2)], [.375, .375, .125, .125])) - 1;
    return {at: now.map(v => Array.from(v[0])), pull: now.map(v => v[1]), faces: faces.flatMap(([a, b, c]) => { const x = edges.get(key(a, b)).i, y = edges.get(key(b, c)).i, z = edges.get(key(c, a)).i; return [[a, x, z], [x, b, y], [z, y, c], [x, y, z]]; })};
  }

  // Four angles for every finger, in degrees: to the side, and its three joints. How they lie at rest, how much they resist, and how far they go.
  const FINGER = {rest: [0, 22, 32, 13], stiff: [2, .6, .6, .6], least: [-25, -25, 0, 0], most: [25, 90, 105, 70], last: .35};
  const THUMB = {rest: [0, 0, 8, 10], stiff: [.6, .6, 1.2, 1.2], least: [-45, -45, -10, -15], most: [45, 45, 50, 60], last: .8, bend: unit([.62, .57, .54]), swing: unit([.35, -.1, -.93])};
  function bend(tips, lift) {  // Where the 25 joints of a right hand are when its fingers end at tips, the thumb first. A left hand is its mirror picture.
    const J = model.joints, aside = tips.reduce((all, tip, i) => all + tip[0] - J[5 * i + 4][0], 0) / 5;
    const wrist = [J[0][0] + aside + 8, (tips[2][1] + tips[3][1]) / 2 - 160, 39 + lift], turned = [[UP, 8], [[1, 0, 0], 9], [[0, 1, 0], 9]].map(([axis, a]) => ({m: spin(axis, a), t: [0, 0, 0]})).reduce(after);
    const whole = {m: turned.m, t: sub(wrist, times(turned.m, J[0]))}, all = Array(25).fill(whole);
    tips.forEach((tip, f) => {
      const first = f ? 5 * f + 1 : 1, [a, b, c, end] = J.slice(first, first + 4), kind = f ? FINGER : THUMB, side = f ? unit(cross(UP, sub(b, a))) : THUMB.bend, over = f ? unit(cross(sub(b, a), side)) : THUMB.swing, goal = [tip[0], tip[1], tip[2] + 9];
      const chain = v => { const p = after(whole, after(about(a, over, v[0]), about(a, side, v[1]))), q = after(p, about(b, side, v[2])); return [p, q, after(q, about(c, side, v[3]))]; };
      const miss = v => [...sub(move(chain(v)[2], end), goal).map(x => x / 2), ...v.map((x, k) => (x - kind.rest[k]) * RAD * kind.stiff[k]), (v[3] - kind.last * v[2]) * RAD * 3];
      let v = kind.rest, e = miss(v), damp = 1;
      for (let round = 0; round < 80 && damp < 1e6; round++) {  // Levenberg-Marquardt: a step counts only if it brings the finger closer
        const D = v.map((_, k) => miss(v.map((x, i) => i === k ? x + .01 : x)).map((x, i) => (x - e[i]) / .01 / RAD)), A = D.map((p, i) => [...D.map((q, k) => dot(p, q) + (i === k ? damp : 0)), -dot(p, e)]);
        for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) if (k !== i) { const r = A[k][i] / A[i][i]; for (let c = i; c < 5; c++) A[k][c] -= r * A[i][c]; }
        const next = v.map((x, i) => Math.max(kind.least[i], Math.min(kind.most[i], x + A[i][4] / A[i][i] / RAD))), left = miss(next);
        if (dot(left, left) < dot(e, e)) { v = next; e = left; damp /= 4; } else damp *= 5;
      }
      const off = 2 * Math.hypot(e[0], e[1], e[2]); if (off > 4) throw Error(`Finger ${f + 1} ends ${off.toFixed(1)} mm beside its place`);
      [all[first], all[first + 1], all[first + 2]] = chain(v); all[first + 3] = all[first + 2];
    });
    return {all, wrist};
  }
  function skin(all, side) {  // The surface over these joints: its corners, and where they look
    const at = model.at.map((p, i) => { const q = [0, 0, 0]; model.pull[i].forEach((w, j) => { if (w) { const m = move(all[j], p); q[0] += m[0] * w; q[1] += m[1] * w; q[2] += m[2] * w; } }); return [q[0] * side, q[1], q[2]]; });
    const faces = side > 0 ? model.faces : model.faces.map(([a, b, c]) => [a, c, b]); let look = at.map(() => [0, 0, 0]);
    for (const f of faces) { const c = cross(sub(at[f[1]], at[f[0]]), sub(at[f[2]], at[f[0]])); for (const i of f) { look[i][0] += c[0]; look[i][1] += c[1]; look[i][2] += c[2]; } }
    for (let n = 0; n < 6; n++) { const old = look.map(v => { const l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }); look = n === 5 ? old : model.near.map(list => { const q = [0, 0, 0]; for (const k of list) { q[0] += old[k][0]; q[1] += old[k][1]; q[2] += old[k][2]; } return q; }); }
    return {at, look, faces};
  }
  function sleeve(a, b, ra, rb) {  // From the wrist to the elbow, a little flat
    const along = unit(sub(b, a)), wide = unit(cross(along, UP)), high = cross(wide, along), at = [], look = [], faces = [], N = 40;
    for (const u of [0, .25, .5, .75, 1]) for (let k = 0; k < N; k++) { const c = Math.cos(2 * Math.PI * k / N), s = Math.sin(2 * Math.PI * k / N), r = ra + (rb - ra) * u; at.push(add(add(mix(a, b, u), wide, r * c), high, .8 * r * s)); look.push(unit(add(wide.map(x => .8 * x * c), high, s))); }
    for (let i = 0; i + N < at.length; i++) { const next = i % N === N - 1 ? i + 1 - N : i + 1; faces.push([i, i + N, next], [next, i + N, next + N]); }
    return {at, look, faces};
  }

  const canvas = document.createElement('canvas'), g = canvas.getContext('webgl', {preserveDrawingBuffer: true, stencil: true}), program = g.createProgram(), made = new Map(); g.getExtension('OES_standard_derivatives');
  for (const [kind, text] of [[g.VERTEX_SHADER, `attribute vec3 at, look; varying vec3 n; uniform vec2 size, deep;
      void main() { n = look; gl_Position = vec4(at.x / size.x * 2. - 1., 1. - at.y / size.y * 2., (at.z - deep.x) / (deep.y - deep.x) * 2. - 1., 1.); }`], [g.FRAGMENT_SHADER, `#extension GL_OES_standard_derivatives : enable
      precision highp float; varying vec3 n; uniform vec3 light; uniform vec4 lit, dim; uniform float edge;
      void main() { float s = dot(normalize(n), light) - edge; vec4 c = mix(dim, lit, clamp(s / max(fwidth(s), 1e-4) + .5, 0., 1.)); gl_FragColor = vec4(c.rgb * c.a, c.a); }`]]) {
    const s = g.createShader(kind); g.shaderSource(s, text); g.compileShader(s); g.attachShader(program, s);
  }
  g.linkProgram(program); if (!g.getProgramParameter(program, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(program));
  g.useProgram(program); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); const where = name => g.getUniformLocation(program, name), rgba = (hex, a = 1) => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255).concat(a);
  ['at', 'look'].forEach((name, i) => { const a = g.getAttribLocation(program, name); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 3, g.FLOAT, false, 24, 12 * i); });

  function layer(w, h, see, now, line) {  // Both hands and their shadow as an SVG image that covers a picture of this size
    const key = JSON.stringify([w, h, now.left, now.right, now.lift, line]); if (made.has(key)) return made.get(key);
    canvas.width = Math.round(2 * w); canvas.height = Math.round(2 * h); g.viewport(0, 0, canvas.width, canvas.height); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT | g.STENCIL_BUFFER_BIT); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    const point = p => { const q = see(p); return [q.x, q.y, 1e3 / q.s]; }, parts = [];
    for (const [side, tips] of [[-1, now.left], [1, now.right]]) {
      const {all, wrist} = bend(tips.map(([x, y, z]) => [x * side, y, z]), now.lift), from = [wrist[0] * side, wrist[1], wrist[2]];
      parts.push([sleeve(from, add(from, [46 * side, -300, 20]), 33, 52), '#3F4651', '#2D3138', .2, '#16181B'], [skin(all, side), INK, '#C9CBD1', .38]);
    }
    for (const [S] of parts) S.flat = S.at.map(point);
    const depth = parts.flatMap(([S]) => S.flat.map(q => q[2])), least = depth.reduce((a, b) => Math.min(a, b)), most = depth.reduce((a, b) => Math.max(a, b)); g.uniform2f(where('size'), w, h); g.uniform2f(where('deep'), .9 * least, 1.1 * most); g.uniform3f(where('light'), ...LIGHT);
    const paint = (S, verts, front, lit, dim = lit, edge = 0) => {  // front: only the faces towards the eye, or only the others, or all of them
      const list = new Float32Array(S.faces.length * 18); let n = 0;
      for (const f of S.faces) { const [p, q, r] = f.map(i => S.flat[i]); if (front === undefined || ((q[0] - p[0]) * (r[1] - p[1]) < (q[1] - p[1]) * (r[0] - p[0])) === front) for (const i of f) { list.set(verts[i], n); list.set(S.look[i], n + 3); n += 6; } }
      g.bufferData(g.ARRAY_BUFFER, list.subarray(0, n), g.STREAM_DRAW); g.uniform4f(where('lit'), ...lit); g.uniform4f(where('dim'), ...dim); g.uniform1f(where('edge'), edge); g.drawArrays(g.TRIANGLES, 0, n / 6);
    };
    g.disable(g.DEPTH_TEST); g.enable(g.STENCIL_TEST); g.stencilFunc(g.EQUAL, 0, 255); g.stencilOp(g.KEEP, g.KEEP, g.INCR);  // Every point of the keys gets the shadow once
    for (const [S] of parts) paint(S, S.at.map((p, i) => { const q = add(p, S.look[i], 1.5); return point(add(q, LIGHT, -q[2] / LIGHT[2])); }), undefined, [0, 0, 0, .38]);
    g.disable(g.STENCIL_TEST); g.enable(g.DEPTH_TEST);
    for (const [S, lit, dim, edge, inside] of parts) {
      paint(S, S.flat.map((q, i) => { const e = see(add(S.at[i], S.look[i])), x = e.x - q[0], y = e.y - q[1], l = Math.hypot(x, y) || 1; return [q[0] + x / l * line, q[1] + y / l * line, q[2] * 1.003]; }), false, rgba(LINE));
      if (inside) paint(S, S.flat, false, rgba(inside)); paint(S, S.flat, true, rgba(lit), rgba(dim), edge);
    }
    made.set(key, `<image href="${canvas.toDataURL()}" width="${w}" height="${h}"/>`); return made.get(key);
  }
  return {load, layer};
})();
