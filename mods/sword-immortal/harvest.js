// What got finished today: a lantern on the pond for every thread, until next morning. No Herdr imports, so `bun test` can run it.

const DAWN = 5; // a day of work ends when you sleep, not at midnight
const OVER = new Set(["finished", "idle", "parked"]);
export const dayOf = (ms) => { const d = new Date(ms - DAWN * 3600000); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };

/**
 * Add what `rows` finished today to `kept`: `{ day, items: { [session]: { title, space, color, first, at, count } } }`.
 * An answer is known by its time, so reading it twice counts it once. Returns `kept` itself when nothing changed.
 */
export function reap(kept, rows, colorOf, now) {
  const day = dayOf(now);
  const items = kept?.day === day ? kept.items : {};
  const next = { ...items };
  let grew = kept?.day !== day;
  for (const r of rows) {
    if (!OVER.has(r.state) || !r.fresh || !r.key) continue;
    const cut = r.key.lastIndexOf(":");
    const session = r.key.slice(0, cut), at = Number(r.key.slice(cut + 1));
    if (!at || dayOf(at) !== day) continue;
    const had = items[session];
    if (had && had.at === at && had.title === r.title) continue;
    next[session] = { title: r.title, space: r.spaceName, color: colorOf(r.space), first: had?.first ?? at, at, count: (had?.count ?? 0) + (had?.at === at ? 0 : 1) };
    grew = true;
  }
  return grew ? { day, items: next } : kept;
}

// Where lanterns float, along a stream that winds from your feet to the far shore: x, the waterline, scale.
// Each place is beside the next, so a new lantern moves the others on like a procession.
const STREAM = [
  [106, 84.5, 0.94], [143, 83.5, 0.86], [178, 80, 0.75], [197, 73, 0.57], [165, 71.5, 0.53], [133, 70.5, 0.5], [105, 68, 0.44], [120, 64, 0.36], [146, 64.6, 0.37], [172, 64.5, 0.36],
  [196, 63.6, 0.33], [211, 61.5, 0.285], [185, 60.9, 0.27], [160, 60.5, 0.26], [135, 60, 0.25], [111, 59.6, 0.24], [123, 58.2, 0.21], [148, 58, 0.205], [172, 57.8, 0.2], [197, 57.6, 0.195],
  [221, 57.4, 0.19], [243, 57.3, 0.185], [258, 57.2, 0.18], [273, 57.1, 0.175], [287, 57, 0.17], [300, 56.9, 0.16],
];

const clock = (ms) => { const d = new Date(ms); return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
const short = (s) => (s.length > 70 ? `${s.slice(0, 68).trimEnd()}...` : s);

/** Today's lanterns, the farthest first. A candle burns down: its light tells how long ago the last answer was. */
export function afloat(kept, now) {
  if (kept?.day !== dayOf(now)) return [];
  const all = Object.entries(kept.items).sort(([a, x], [b, y]) => y.first - x.first || (a < b ? -1 : 1));
  return all.slice(0, STREAM.length).map(([id, l], i) => {
    const [x, y, k] = STREAM[i];
    return {
      id, x, y, k, color: l.color, count: l.count, light: Math.max(0.42, 1 - Math.max(0, now - l.at) / (10 * 3600000)),
      tip: `${short(l.title)} · ${l.count > 1 ? `${l.count} answers today, the last at ${clock(l.at)}` : `finished at ${clock(l.at)}`}`,
    };
  }).sort((a, b) => a.y - b.y);
}
