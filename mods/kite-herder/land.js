// The painted land in the light of the hour: the sky, the sun or the moon, then the karst and the herder in front of it.
// The same land in four lights, each in two sheets, so the sun can pass between them.

import { Background, PathBuilder, div, image } from "gpui-kit";
import { clock } from "./hours.js";
import { BAND } from "./kites.js";
import { sayLunar } from "./moon.js";
import { alpha, art } from "./ui.js";

const SHEET = 2400, DISC = 170;
/** How many pictures it takes to reach a window's right edge, the first one at `from` and each `step` further on. */
export const reach = (width, step, from = 0) => Math.max(1, Math.ceil((width - from) / step));
// The buffalo's tail: how it hangs, and one flick of it (which pose, and for how many ms). It hangs still the rest of the while.
const TAIL = { x: 183.2, y: 70.4, w: 32.95, h: 34.1, every: 11000 };
const HANGS = 2, FLICK = [[1, 90], [0, 120], [1, 60], [3, 45], [4, 45], [5, 45], [6, 60], [7, 110]];
const SWAP = 24; // ms for one pose to give way to the next
// How the land sinks into the window: from where down, and how much of it the bottom covers. Each begins with nothing, so none shows an edge, and together they draw a soft S.
const SINKS = [[105.2, 0.99], [109.3, 0.56], [114.1, 1]];
const SLOW = { duration: 5000, easing: "linear" }; // the hour moves on once a minute: let no step show

/** Without the real hours, each look keeps its own: silk the dawn, lacquer the night. */
export const still = (look, hour) => (look === "dark"
  ? { ...hour, light: "night", next: null, mix: 0, night: 1, body: { kind: "moon", x: 246, y: 63.7 } }
  : { ...hour, light: "dawn", next: null, mix: 0, night: 0, body: { kind: "sun", x: 246, y: 63.7 } });

// The kite strings, and what they turn to while something runs along them.
const INK = {
  light: { dawn: "#3F3670", day: "#2B4560", dusk: "#33244F", night: "#DCDDF6" },
  dark: { dawn: "#E9BF69", day: "#FFE9B4", dusk: "#F2CB7C", night: "#E9BF69" },
};
const LIT = {
  light: { dawn: "#F0662A", day: "#F05A1E", dusk: "#FFF1C2", night: "#FFE29C" },
  dark: { dawn: "#FFE29C", day: "#FFFBEA", dusk: "#FFEDB8", night: "#FFE29C" },
};
/** The light there is most of: near the turn of the hour two of them mix. */
export const most = ({ light, next, mix }) => (mix > 0.5 ? next : light);
export const tints = (look, hour) => { const l = most(hour); return { ink: INK[look][l], lit: LIT[look][l] }; };

// Every pose lies there all the while and shows during its own stretch of one long loop, there and back. Herdr runs the
// loops by itself, so the sky isn't drawn again for a flick. Opacity past 0 and 1 is cut off: a steep loop is a switch.
function tail(look, light, windy) {
  const pose = (n) => image(art(`tail-${n}-${light}-${look}`)).size_full();
  const box = div().id("tail").absolute().left(TAIL.x).top(TAIL.y).w(TAIL.w).h(TAIL.h);
  if (!windy) return box.child(pose(HANGS));
  const half = TAIL.every / 2, steep = half / SWAP;
  const poses = [HANGS, ...FLICK.map(([n]) => n)];
  let at = half - FLICK.reduce((sum, [, ms]) => sum + ms, 0);
  const turns = FLICK.map(([, ms]) => { const turn = at / half; at += ms; return turn; }); // how far along each pose takes over from the last
  // 1 at its turn, and from there up or down: the new pose is all there before the old one goes.
  const layer = (id, turn, sign, child) => div().id(id).absolute().left(0).top(0).size_full()
    .loop("opacity", { from: 1 - sign * turn * steep, to: 1 + sign * (1 - turn) * steep, period: TAIL.every, easing: "linear" }).child(child);
  return box.children(poses.map((n, i) => {
    const out = i < turns.length ? layer(`tail-${i}-out`, turns[i], -1, pose(n)) : pose(n);
    return i > 0 ? layer(`tail-${i}-in`, turns[i - 1], 1, out) : out;
  }));
}

/**
 * Everything behind the kites. With `windy`, each minute's step glides and the tail moves; another `scene` starts afresh
 * (Herdr remembers a motion by its element's own id). */
export function land(look, { light, next, mix, body }, width, lunar, windy, scene) {
  const fade = (el, a) => el.opacity(a).when(windy, (el) => el.transition("opacity", SLOW));
  // The painting is never stretched: the herder in it would leave his strings, and the buffalo its tail. In a wider window a second one carries the land on, as often as it takes.
  // Herdr rounds a picture's box to whole px and fits the picture into it as a whole. In a box a hair too low it would shrink and leave a gap at its sides, so the box is higher by 2: enough at every zoom.
  const sheet = (name, light, a) => fade(div().id(`${name}-${light}-${scene}`).absolute().left(0).top(0).size_full(), a)
    .children(Array.from({ length: reach(width, SHEET) }, (_, i) => image(art(`${name}-${light}-${look}${i ? "-on" : ""}`)).absolute().left(i * SHEET).top(-1).w(SHEET).h(BAND + 2)));
  const face = (name, a) => fade(div().id(`${name}-${scene}`).absolute().left(0).top(0).size_full(), a).child(image(art(`${name}-${look}`)).size_full());
  const faces = body.kind === "moon" ? [face(`moon-${String(lunar).padStart(2, "0")}`, 1)]
    : [face(`sun-${light === "night" ? "dawn" : light}`, 1), ...(next && next !== "night" && light !== "night" ? [face(`sun-${next}`, mix)] : [])];
  return div().id("land").absolute().left(0).top(0).size_full()
    .child(sheet("back", light, 1)).when(next !== null, (el) => el.child(sheet("back", next, mix)))
    .child(div().id(`${body.kind}-${scene}`).absolute().left(body.x - DISC / 2).top(body.y - DISC / 2).size(DISC).when(windy, (el) => el.transition("left", SLOW).transition("top", SLOW)).children(faces))
    // The new light comes in over the old before the old one goes, or the sun would shine through the herder.
    .child(sheet("front", light, next === null ? 1 : Math.min(1, 2 - 2 * mix))).when(next !== null, (el) => el.child(sheet("front", next, Math.min(1, 2 * mix))))
    .child(tail(look, most({ light, next, mix }), windy));
}

/** The foot of the picture, on its way into the window's own color: whatever theme is on, no seam shows. */
export const sink = (chrome, width) => div().id("sink").absolute().left(0).top(0).size_full().children(SINKS.map(([from, cover]) => globalThis.window
  .paint_path(PathBuilder.fill().add_polygon([[0, from], [width, from], [width, BAND + 1], [0, BAND + 1]], true).build(), Background.linear_gradient(180, alpha(chrome, 0), alpha(chrome, cover)))
  .absolute().left(0).top(0).size_full()));

/** What the sun or the moon says when you point at it. `back`: the next turn of the sun undoes a click. */
export const says = (look, { body, rise, set }, lunar, back) => `${body.kind === "moon" ? `${sayLunar(lunar)}. ` : ""}Sunrise ${clock(rise)}, sunset ${clock(set)}. Click for the ${look === "dark" ? "light" : "dark"} theme${back ? ` until ${look === "dark" ? "sunrise" : "sunset"}` : ""}`;
