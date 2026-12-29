// The real time of day, told by the sky: which light lies on the land, and where the sun or the moon stands.
// No Herdr imports, so `bun test` can run it.

const DAY = 86400000, MIN = 60000, RAD = Math.PI / 180;
const HANOI = { lat: 21.03, lon: 105.85, offset: 420 }; // offset: minutes ahead of UTC
const PATH = { x: 246, wide: 46, top: 57, arch: 15, down: 108 }; // the way across the sky, around the herder; `down` is how far under the hill it starts

/** The moment Hanoi's clocks show what yours do now, so that noon is noon under this sky wherever you are. */
export const asInHanoi = (now, behind = new Date(now).getTimezoneOffset()) => now - (HANOI.offset + behind) * MIN;

/** Sunrise and sunset, in ms, of the day a moment falls on, to a minute or two. */
export function sunTimes(now, at = HANOI) {
  const s = (deg) => Math.sin(deg * RAD), c = (deg) => Math.cos(deg * RAD);
  const midday = (Math.floor((now + at.offset * MIN) / DAY) + 0.5) * DAY - at.offset * MIN;
  const n = Math.round(midday / DAY + 2440587.5 - 2451545 + at.lon / 360) - at.lon / 360; // mean solar noon, days since January 2000
  const M = 357.5291 + 0.98560028 * n;
  const L = M + 1.9148 * s(M) + 0.02 * s(2 * M) + 0.0003 * s(3 * M) + 282.9372;
  const noon = (n + 0.0053 * s(M) - 0.0069 * s(2 * L) + 2451545 - 2440587.5) * DAY;
  const tilt = Math.asin(s(L) * s(23.4397));
  const half = Math.acos((s(-0.833) - s(at.lat) * Math.sin(tilt)) / (c(at.lat) * Math.cos(tilt))) / (2 * Math.PI) * DAY;
  return { rise: noon - half, set: noon + half };
}

/** 0 before `from`, 1 after `to`, smooth in between. */
const ease = (from, to, now) => { const t = Math.max(0, Math.min(1, (now - from) / (to - from))); return t * t * (3 - 2 * t); };

// It climbs out from behind the hill, crosses over the herder and sinks behind the hill again.
function pass(kind, up, down, now) {
  const p = Math.max(0, Math.min(1, (now - up) / (down - up)));
  const hidden = 1 - ease(up, up + 54 * MIN, now) + ease(down - 54 * MIN, down, now);
  return { kind, x: PATH.x + PATH.wide * (2 * p - 1), y: PATH.top + PATH.arch * (1 - Math.sin(Math.PI * p)) + PATH.down * hidden };
}

/** The sky at a moment: `light` on the land, `next` coming over it by `mix`, and the `body` in it, a sun or a moon. */
export function skyAt(now) {
  const { rise, set } = sunTimes(now);
  const turns = [["dawn", rise - 70 * MIN, rise - 12 * MIN], ["day", rise + 45 * MIN, rise + 150 * MIN], ["dusk", set - 130 * MIN, set - 30 * MIN], ["night", set + 10 * MIN, set + 62 * MIN]];
  let light = "night", next = null, mix = 0;
  for (const [name, from, to] of turns) {
    if (now >= to) { light = name; continue; }
    if (now > from) { next = name; mix = ease(from, to, now); }
    break;
  }
  const first = rise - 14 * MIN, last = set + 14 * MIN;
  const body = now >= first && now <= last ? pass("sun", first, last, now)
    : now > last ? pass("moon", last, sunTimes(now + DAY).rise - 14 * MIN, now) : pass("moon", sunTimes(now - DAY).set + 14 * MIN, first, now);
  return { light, next, mix, body, rise, set, night: light === "night" ? 1 - mix : next === "night" ? mix : 0 };
}

/** The theme that goes with a moment, light from sunrise to sunset, and the turn of the sun it began with. */
export function themeAt(now) {
  const { rise, set } = sunTimes(now), turn = (ms) => Math.round(ms / MIN);
  if (now < rise) return { look: "dark", turn: turn(sunTimes(now - DAY).set) };
  return now < set ? { look: "light", turn: turn(rise) } : { look: "dark", turn: turn(set) };
}

const LIGHTS = ["night", "dawn", "day", "dusk"];
/** Whether the light went from `a` to `b` minute by minute: not after this Mac slept, or a setting changed. */
export function follows(a, b) {
  const far = Math.abs(LIGHTS.indexOf(a.light) + a.mix - LIGHTS.indexOf(b.light) - b.mix);
  return Math.min(far, LIGHTS.length - far) < 0.1;
}

/** "6:31", as clocks in Hanoi show it. */
export const clock = (ms, at = HANOI) => { const m = Math.round((ms + at.offset * MIN) / MIN) % 1440; return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}`; };
