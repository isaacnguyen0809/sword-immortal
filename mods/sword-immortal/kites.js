// Which kite a thread flies, where, and its string. No Herdr imports, so `bun test` can run it.

export const BAND = 124.09; // the sky's height: 273 physical px at zoom 1.1 on a 2x display
export const HAND = { x: 284.2, y: 17.2 }; // where every string starts, in the herder's hand
export const SHAPES = ["flute", "diamond", "carp", "butterfly", "swallow", "star"];
const BOX = { w: 230, h: 230, x: 115, y: 115 }; // a sprite, and the point its string is tied to

// Pigments ground for the kites; the palette colors spaces wear map onto them by name, others by hue.
const PIGMENTS = { vermilion: "#C9432E", indigo: "#3A56A6", ochre: "#DD9A26", verdigris: "#27877C", violet: "#7650B8", peach: "#D65D86", azure: "#3E93C2", leaf: "#6E9A3C" };
const NAMED = { ansi1: "vermilion", ansi2: "leaf", ansi3: "ochre", ansi4: "violet", ansi5: "peach", ansi6: "azure" };
function hue(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const top = Math.max(r, g, b), span = top - Math.min(r, g, b);
  if (span < 0.08) return null;
  const h = top === r ? ((g - b) / span) % 6 : top === g ? (b - r) / span + 2 : (r - g) / span + 4;
  return (h * 60 + 360) % 360;
}
export function pigment(color) {
  if (NAMED[color]) return NAMED[color];
  const h = /^#[0-9a-f]{6}/i.test(color ?? "") ? hue(color) : null;
  if (h === null) return "indigo";
  const off = (p) => { const d = Math.abs(hue(PIGMENTS[p]) - h); return Math.min(d, 360 - d); };
  return Object.keys(PIGMENTS).reduce((best, p) => (off(p) < off(best) ? p : best));
}

/** The pigment as a color for small marks, lifted a little at night. */
export function dye(color, night) {
  const hex = PIGMENTS[pigment(color)];
  return night ? `#${[1, 3, 5].map((i) => { const c = parseInt(hex.slice(i, i + 2), 16); return Math.round(c + (255 - c) * 0.3).toString(16).padStart(2, "0"); }).join("")}` : hex;
}

// The colors Herdr gives spaces, in its order ("space.colors", shared by every layout).
const WHEEL = ["ansi6", "ansi3", "ansi4", "ansi5", "ansi2", "ansi1"];
/** Give each space without a color the one fewest others wear, as Herdr's own list does. Returns `kept` itself when all have one. */
export function colored(kept, spaces) {
  const next = { ...kept };
  for (const s of spaces) {
    if (next[s.id] || s.name === "~") continue;
    const worn = (c) => Object.values(next).filter((v) => v === c).length;
    next[s.id] = WHEEL.reduce((best, c) => (worn(c) < worn(best) ? c : best));
  }
  return Object.keys(next).length === Object.keys(kept).length ? kept : next;
}
export const spaceColorOf = (kept, id) => kept[id] ?? WHEEL[0];

// Sub-agents fly as small kites on one line behind their thread's, each a little further down the wind.
export const TRAIN = 6;
/** Where the `i`th of them is, from the point the big one's string is tied to, for a kite of size `k`. */
export const coach = (i, k) => [-(20 + i * 17) * (k / 0.52), (19 + i * 7.5) * (k / 0.52)];

const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; return Math.imul(h, 1540483477) >>> 0; };
export const flies = (r) => r.state !== "parked" && r.state !== "shell";

/**
 * Give every flying thread a shape and a place, and keep them for as long as it flies, so you learn
 * where each one is. Threads of a space take the shapes its others don't. Returns `kept` itself when nothing changed.
 */
export function assign(kept, rows) {
  const next = {};
  const live = new Map(rows.filter((r) => !r.id.startsWith("tab:")).map((r) => [r.id, r]));
  let moved = false;
  for (const [id, k] of Object.entries(kept)) {
    const r = live.get(id);
    if (!r) { moved = true; continue; }
    if (k.slot !== null && !flies(r)) { next[id] = { ...k, slot: null }; moved = true; } else next[id] = k;
  }
  for (const [id, r] of live) {
    const known = next[id];
    if (known && (known.slot !== null || !flies(r))) continue;
    const slots = new Set(Object.values(next).map((k) => k.slot));
    let slot = null;
    if (flies(r)) { slot = 0; while (slots.has(slot)) slot += 1; }
    let shape = known?.shape;
    if (!shape) {
      const worn = Object.entries(next).filter(([other]) => live.get(other)?.space === r.space).map(([, k]) => k.shape);
      const count = (s) => worn.filter((w) => w === s).length;
      const from = hash(id) % SHAPES.length;
      const order = SHAPES.map((_, i) => SHAPES[(from + i) % SHAPES.length]);
      shape = order.reduce((best, s) => (count(s) < count(best) ? s : best));
    }
    next[id] = { shape, slot };
    moved = true;
  }
  return moved ? next : kept;
}

// How a sword holds itself says what its thread does: flat at work, upright in mid-air when it calls you,
// leaning once it is done, planted low in the hills while it rests.
const FLIGHT = {
  blocked: { y: 55, k: 0.54, alpha: 1, wind: [0.5, 1.8, 1700], pose: "stand" }, asks: { y: 55, k: 0.54, alpha: 1, wind: [0.5, 1.8, 2300], pose: "stand" },
  finished: { y: 66, k: 0.42, alpha: 1, wind: [0, 1.6, 5200], pose: "lean" },
  working: { y: 42, k: 0.52, alpha: 1, wind: [9, 3, 3400], pose: "flat" }, background: { y: 44, k: 0.42, alpha: 0.95, wind: [6, 3, 4600], pose: "flat" },
  idle: { y: 72, k: 0.36, alpha: 0.72, wind: [0, 0, 7600], pose: "plant" },
};
const FROM = 446, EDGE = 74;

/** The kites of a sky `width` px wide, far ones first. */
export function flock(rows, kept, width) {
  const up = rows.filter((r) => flies(r) && kept[r.id] && kept[r.id].slot !== null);
  const slots = Math.max(1, ...up.map((r) => kept[r.id].slot + 1));
  const room = Math.max(60, width - EDGE - FROM);
  const step = Math.min(148, room / slots);
  const crowd = Math.max(0.62, Math.min(1, step / 74));
  return apart(up.map((r) => {
    const { shape, slot } = kept[r.id];
    const f = FLIGHT[r.state] ?? FLIGHT.idle, flat = f.pose === "flat", calls = f.pose === "stand", h = hash(r.id), side = slot % 2 ? 1 : -1;
    // A flat sword is long. Where two would touch they take two lanes, and grow shorter only when even those are full.
    const k = flat ? Math.max(0.26, Math.min(f.k, (2 * step) / 262)) : f.k * (calls ? Math.max(0.8, crowd) : crowd);
    const x = FROM + step * (slot + 0.5) + ((h % 17) - 8) * Math.min(1, step / 90);
    const y = f.y + side * (flat && step < 140 ? 15 : 1 + ((h >> 5) % 3));
    const reach = { flat: [113, 22], stand: [31, 92], lean: [58, 72], plant: [46, 86] }[f.pose].map((v) => v * k + 2);
    return {
      row: r, shape, x, y, k, slack: ((h >> 3) % 11) / 10, alpha: f.alpha, pose: f.pose, calls, small: k < 0.33,
      wind: { x: f.wind[0] * Math.min(1, step / 140), y: f.wind[1], period: f.wind[2] + (h % 9) * 130 },
      box: { left: x - BOX.x * k, top: y - BOX.y * k, w: BOX.w * k, h: BOX.h * k },
      hit: { left: x - reach[0], top: Math.max(0, y - reach[1]), w: reach[0] * 2, h: reach[1] * 2 },
    };
  })).sort((a, b) => FRONT.indexOf(a.pose) - FRONT.indexOf(b.pose) || a.k - b.k || a.x - b.x);
}

const FRONT = ["plant", "flat", "lean", "stand"]; // what you should see first is drawn last, so no light lies over its seal

// Two swords never share a spot to click: where their areas meet, each keeps its own half.
function apart(all) {
  const row = [...all].sort((a, b) => a.x - b.x);
  row.forEach((a, i) => row.slice(i + 1, i + 9).forEach((b) => {
    const [p, q] = [a.hit, b.hit], over = p.left + p.w - q.left;
    if (over <= 0 || p.top >= q.top + q.h || q.top >= p.top + p.h) return;
    const mid = Math.max(a.x + 1, Math.min(b.x - 1, q.left + over / 2));
    q.w -= mid - q.left; q.left = mid; p.w = mid - p.left;
  }));
  return all;
}

// The stretch of a cubic from t0 to t1, as a cubic.
function stretch(P, t0, t1) {
  const at = (u, v, w) => [0, 1].map((i) => {
    const l = (a, b, t) => a + (b - a) * t;
    const [a, b, c] = [l(P[0][i], P[1][i], u), l(P[1][i], P[2][i], u), l(P[2][i], P[3][i], u)];
    return l(l(a, b, v), l(b, c, v), w);
  });
  return [at(t0, t0, t0), at(t0, t0, t1), at(t0, t1, t1), at(t1, t1, t1)];
}

// A whole string from the hand to (x, y), as a cubic, hanging by its slack.
function rope(x, y, slack) {
  const dx = x - HAND.x, dy = y - HAND.y, sag = -3 + slack * 19 + dx * 0.012;
  return [[HAND.x, HAND.y], [HAND.x + dx * 0.36, HAND.y + dy * 0.18 + sag], [HAND.x + dx * 0.72, HAND.y + dy * 0.62 + sag * 0.9], [x, y]];
}

/**
 * The string to (x, y) in two stretches that each fade out toward the other: one leaves the hand, one reaches the kite.
 * On a taut one they overlap, so it shows all the way. `whole` is both in one.
 */
export function string(x, y, slack = 0.5, taut = false) {
  const P = rope(x, y, slack);
  return { near: stretch(P, 0, taut ? 0.8 : 0.45), far: stretch(P, taut ? 0.1 : 0.5, 1), whole: P };
}

/** Points along a string from the hand to the kite, evenly spaced across: what runs along it at an even pace meets each in turn. */
export function track(x, y, slack = 0.5, steps = 14) {
  const P = rope(x, y, slack);
  const at = (t, i) => { const u = 1 - t; return u * u * u * P[0][i] + 3 * u * u * t * P[1][i] + 3 * u * t * t * P[2][i] + t * t * t * P[3][i]; };
  return Array.from({ length: steps + 1 }, (_, n) => {
    if (n === 0 || n === steps) return P[n ? 3 : 0];
    const want = P[0][0] + ((x - P[0][0]) * n) / steps;
    let lo = 0, hi = 1;
    for (let k = 0; k < 24; k += 1) { const mid = (lo + hi) / 2; if (at(mid, 0) < want) lo = mid; else hi = mid; }
    return [want, at(lo, 1)];
  });
}
