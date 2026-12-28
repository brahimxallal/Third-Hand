// A keyboard, two hands and the third one, drawn as flat shapes through a real camera view. Millimetres: x along the keys, y away from the player, z up.
const INK = '#F3F2EE', LINE = '#111214', KEY = '#616875', KEY_SIDE = '#434954', BLACK = '#181A1D', BLACK_SIDE = '#0E0F11', BLACK_EDGE = '#3A404A', LIT = '#F5B700', LIT_SIDE = '#B38600';
const W = 23.6, sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0),
  cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a); return a.map(v => v / l); },
  mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), n = v => v.toFixed(1);

function eye(pos, at, f, cx, cy, roll = 0) {
  const look = unit(sub(at, pos)); let right = unit(cross(look, [0, 0, 1])), up = cross(right, look);
  const c = Math.cos(roll), s = Math.sin(roll); [right, up] = [right.map((v, i) => v * c + up[i] * s), up.map((v, i) => v * c - right[i] * s)];
  return p => { const d = sub(p, pos), z = dot(d, look); return {x: cx + f * dot(d, right) / z, y: cy - f * dot(d, up) / z, s: f / z}; };
}
const WHITE = [0, 2, 4, 5, 7, 9, 11], isWhite = note => WHITE.includes(note % 12);
const whites = note => Math.floor(note / 12) * 7 + WHITE.filter(k => k < note % 12).length;  // white keys below this one
const ZERO = 60, keyX = note => (whites(note) - whites(ZERO)) * W + (isWhite(note) ? W / 2 : {1: -2, 3: 2, 6: -3, 8: 0, 10: 3}[note % 12]);
const poly = (see, points, fill, more = '') => `<path d="M${points.map(p => { const q = see(p); return n(q.x) + ' ' + n(q.y); }).join('L')}Z" fill="${fill}" ${more}/>`;

function keys(see, from, to, down, o = {}) {  // down: {note: 0..1}
  let out = ''; const dip = (note, y) => -9 * (down[note] || 0) * (230 - y) / 230, notes = Array.from({length: to - from + 1}, (_, i) => from + i);
  for (const note of notes.filter(isWhite)) {
    const x = keyX(note), a = x - W / 2 + .7, b = x + W / 2 - .7, on = down[note] > .35, z = y => dip(note, y);
    out += poly(see, [[a, 0, z(0)], [b, 0, z(0)], [b, 0, -24], [a, 0, -24]], on ? LIT_SIDE : KEY_SIDE);
    out += poly(see, [[a, 0, z(0)], [b, 0, z(0)], [b, 150, z(150)], [a, 150, z(150)]], on ? LIT : KEY);
  }
  for (const note of notes.filter(k => !isWhite(k))) {
    const x = keyX(note), z = y => dip(note, y), on = down[note] > .35, t = 12, a = x - 6.6, b = x + 6.6, c = x - 4.9, d = x + 4.9;
    out += poly(see, [[a, 53, z(53) - 1], [b, 53, z(53) - 1], [b, 150, z(150) - 1], [a, 150, z(150) - 1]], on ? LIT_SIDE : BLACK_SIDE);
    out += poly(see, [[a, 53, z(53) - 1], [b, 53, z(53) - 1], [d, 60, z(60) + t], [c, 60, z(60) + t]], on ? LIT_SIDE : BLACK_EDGE);
    out += poly(see, [[a, 53, z(53) - 1], [c, 60, z(60) + t], [c, 150, z(150) + t], [a, 150, z(150) - 1]], on ? LIT_SIDE : BLACK_SIDE);
    out += poly(see, [[b, 53, z(53) - 1], [d, 60, z(60) + t], [d, 150, z(150) + t], [b, 150, z(150) - 1]], on ? LIT_SIDE : BLACK_SIDE);
    out += poly(see, [[c, 60, z(60) + t], [d, 60, z(60) + t], [d, 150, z(150) + t], [c, 150, z(150) + t]], on ? LIT : BLACK);
  }
  return out;
}

// The outline of two circles and what lies between them.
function pill(p, r, q, s) {
  const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy);
  if (d <= Math.abs(r - s) + .01) { const [c, e] = r > s ? [p, r] : [q, s]; return `M${n(c.x - e)} ${n(c.y)}a${n(e)} ${n(e)} 0 1 1 ${n(2 * e)} 0a${n(e)} ${n(e)} 0 1 1 ${n(-2 * e)} 0Z`; }
  const a = Math.atan2(dy, dx), b = Math.acos((r - s) / d), at = (c, e, w) => `${n(c.x + e * Math.cos(w))} ${n(c.y + e * Math.sin(w))}`;
  return `M${at(p, r, a + b)}A${n(r)} ${n(r)} 0 ${b < Math.PI / 2 ? 1 : 0} 1 ${at(p, r, a - b)}L${at(q, s, a - b)}A${n(s)} ${n(s)} 0 ${b < Math.PI / 2 ? 0 : 1} 1 ${at(q, s, a + b)}Z`;
}
/* A hand: side 1 is the right one, -1 the left one. at: where the middle of its knuckles is. tips: where the five fingers end, the thumb first. */
function hand(see, side, tips, at, lift = 0, o = {}) {
  const [cx, cy] = at, z = v => v + lift, S = side, line = o.line || LINE;
  const knuckle = [null, [cx - 27 * S, cy + 3, z(47)], [cx - 8 * S, cy + 9, z(50)], [cx + 11 * S, cy + 5, z(48)], [cx + 28 * S, cy - 6, z(43)]];
  const wrist = [cx + 10 * S, cy - 82, z(52)], elbow = [cx + (o.out || 46) * S, cy - 330, z(o.high || 60)], root = [cx - 24 * S, cy - 52, z(40)];
  const c = (a, r, b, s) => { const p = see(a), q = see(b); return pill(p, r * p.s, q, s * q.s); };
  const finger = tips.map((tip, i) => {
    const t = [tip[0], tip[1], tip[2] + 7];
    if (!i) { const m = mix(root, t, .52); m[0] -= 7 * S; m[2] += 6; return [[root, 14, m, 11.5], [m, 11.5, t, 8.8]]; }
    const k = knuckle[i], m = mix(k, t, .5), e = mix(k, t, .8); m[2] += 15; e[2] += 9;
    return [[k, 10.8, m, i === 4 ? 8.6 : 9.6], [m, i === 4 ? 8.6 : 9.6, e, i === 4 ? 7.8 : 8.8], [e, i === 4 ? 7.8 : 8.8, t, i === 4 ? 6.8 : 7.6]];
  });
  const back = [[wrist, 27, knuckle[1], 12], [wrist, 27, knuckle[2], 12], [wrist, 27, knuckle[3], 12], [wrist, 27, knuckle[4], 12], [root, 15, wrist, 24], [knuckle[1], 12, knuckle[4], 12],
    [root, 15, knuckle[1], 12], [mix(wrist, knuckle[2], .5), 24, mix(wrist, knuckle[3], .6), 22]];
  const arm = [[wrist, 26, elbow, 41]], d = list => list.map(part => c(...part)).join(''), w = o.width || 3;
  const draw = (list, fill) => `<path d="${d(list)}" fill="${line}" stroke="${line}" stroke-width="${2 * w}" stroke-linejoin="round"/><path d="${d(list)}" fill="${fill}"/>`;
  const order = [0, 1, 2, 3, 4], ink = o.ink || INK, sleeve = o.sleeve || '#2D3138', cuff = mix(wrist, elbow, .2);
  let out = draw(arm, ink);
  out += order.map(i => draw(finger[i], ink)).join('') + `<path d="${d(back)}" fill="${ink}"/>`;
  const a = see(cuff), b = see(elbow), l = Math.hypot(b.x - a.x, b.y - a.y), u = [(b.y - a.y) / l, (a.x - b.x) / l], r = 32 * a.s, q = 47 * b.s, f = 7 * a.s, v = [(b.x - a.x) / l * f, (b.y - a.y) / l * f];
  const rim = (p, w) => [p.x + u[0] * w, p.y + u[1] * w].map(n).join(' ');
  const cloth = `M${rim(a, r)}Q${n(a.x - v[0])} ${n(a.y - v[1])} ${rim(a, -r)}L${rim(b, -q)}L${rim(b, q)}Z`;
  out += `<path d="${cloth}" fill="${sleeve}" stroke="${line}" stroke-width="${w * 1.2}" stroke-linejoin="round"/>`;
  return out;
}

// What the demo plays, a chord a bar: C, G/B, Am7, Fmaj7. The left hand has the lowest note, its little finger on it, the right one the rest with thumb, middle and little finger.
const TURN = [[48, 60, 64, 67], [47, 55, 59, 62], [45, 55, 60, 64], [41, 57, 60, 64]], REACH = 44;
const spot = (white, dy, up) => [(white - whites(ZERO)) * W + W / 2, REACH + dy, up];
function fingers(chord, press) {  // press: 0 to 1, how far the keys are down
  const [low, ...high] = chord, t = high.map(whites), b = whites(low), down = -9 * press, off = 9 * (1 - press);
  const right = [spot(t[0], -12, down + off), spot((t[0] + t[1]) / 2, 13, 9 + off), spot(t[1], 17, down + off), spot((t[1] + t[2]) / 2, 14, 9 + off), spot(t[2], 0, down + off)];
  const left = [spot(b + 4.1, -10, 8 + off), spot(b + 3, 14, 10 + off), spot(b + 2, 18, 10 + off), spot(b + 1, 13, 8 + off), spot(b, -2, down + off)];
  return {right: [right, [(right[0][0] + right[4][0]) / 2 + 7, -36]], left: [left, [(left[0][0] + left[4][0]) / 2 - 7, -36]], lift: 6 * (1 - press), down: Object.fromEntries(chord.map(k => [k, press]))};
}
function picture(w, h, now, view) {
  const {down, right, left, lift} = now;
  const see = eye(view.pos, view.at, view.f * h, w / 2, h * view.mid, view.roll);
  const floor = poly(see, [[-900, -24.5, -26], [900, -24.5, -26], [900, 0, -26], [-900, 0, -26]], '#1C1F23');
  const case_ = poly(see, [[-900, 151, 34], [900, 151, 34], [900, 620, 34], [-900, 620, 34]], '#1C1F23') + poly(see, [[-900, 150, -8], [900, 150, -8], [900, 151, 34], [-900, 151, 34]], '#0B0C0E') + poly(see, [[-900, 148, 1], [900, 148, 1], [900, 150, 5], [-900, 150, 5]], '#C62828');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="${view.room || '#23272D'}"/>${floor}${keys(see, 24, 96, down)}${case_}${hand(see, -1, ...left, lift, {width: view.line, sleeve: '#3F4651'})}${hand(see, 1, ...right, lift, {width: view.line, sleeve: '#3F4651'})}</svg>`;
}
const HELD = 3.7;  // Of the four beats of a chord, as in demo_take.py
const between = (a, b, u) => ({right: [a.right[0].map((p, i) => p.map((v, k) => v + (b.right[0][i][k] - v) * u)), a.right[1].map((v, k) => v + (b.right[1][k] - v) * u)],
  left: [a.left[0].map((p, i) => p.map((v, k) => v + (b.left[0][i][k] - v) * u)), a.left[1].map((v, k) => v + (b.left[1][k] - v) * u)], lift: a.lift + (b.lift - a.lift) * u, down: {}});
const soft = u => u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u);
function pose(beats) {  // Where the hands are, that many beats after the first chord began
  const bar = Math.floor(beats / 4 + 1e-9), part = beats - 4 * bar;
  if (part < HELD) return fingers(TURN[bar % 4], 1);
  const u = (part - HELD) / (4 - HELD), now = between(fingers(TURN[bar % 4], 0), fingers(TURN[(bar + 1) % 4], 0), soft(u));
  now.lift += 12 * Math.sin(Math.PI * u); return now;
}
function rest() {  // Nobody plays: the hands are off the keys
  const now = fingers(TURN[0], 0), away = ([tips, at]) => [tips.map(([x, y, z]) => [x, y - 34, z]), [at[0], at[1] - 34]];
  return {right: away(now.right), left: away(now.left), lift: 16, down: {}};
}
