// Things that move once. A script draws them at their start, then at their end, and Herdr moves them by itself in between.

import { div, image } from "gpui-kit";
import { art } from "./ui.js";

const PAINTED = 60; // ms until the start has been on screen: a change before that would be no move at all

let made = 0; // Herdr remembers a motion by its element's id: no two may ever share one

/** What is on its way in one part of the mod. Each item is drawn while `going` is false, then true, and dropped after `ms`. */
export class Once {
  constructor() { this.items = []; }
  add(cx, item, ms, done) {
    const one = { ...item, key: `once-${made += 1}`, going: false };
    this.items.push(one);
    cx.timer.after(1, (cx) => cx.notify()); // added by a timer, its start would never be seen; and a render may not ask for another itself
    cx.timer.after(PAINTED, (cx) => { one.going = true; cx.notify(); });
    cx.timer.after(PAINTED + ms, (cx) => { this.items = this.items.filter((x) => x !== one); done?.(cx); cx.notify(); });
    return one;
  }
}

/** Carry `child` along `points` at an even pace: one box in another for every stretch, each moving in its turn. */
export function carry(id, points, going, ms, child) {
  const step = ms / (points.length - 1);
  let el = child;
  for (let i = points.length - 1; i > 0; i -= 1) {
    const move = { duration: step, delay: (i - 1) * step, easing: "linear" };
    el = div().id(`${id}-${i}`).absolute().left(going ? points[i][0] - points[i - 1][0] : 0).top(going ? points[i][1] - points[i - 1][1] : 0)
      .transition("left", move).transition("top", move).child(el);
  }
  return div().absolute().left(points[0][0]).top(points[0][1]).child(el);
}

/** Show `children` from `from` ms until `until` ms, on a layer of their own. */
export const during = (id, going, from, until, children, fade = 120) => div().id(`${id}-in`).absolute().left(0).top(0).size_full().opacity(going ? 1 : 0).transition("opacity", { duration: 80, delay: from })
  .child(div().id(`${id}-out`).absolute().left(0).top(0).size_full().opacity(going ? 0 : 1).transition("opacity", { duration: fade, delay: until }).children(children));

/** Gold powder at night, a drop of color on wet silk by day: it opens to `size` around (x, y) and is gone after `ms`. */
export function flare(id, x, y, size, { tone, look, going, delay = 0, ms = 760 }) {
  const s = going ? size : size * 0.12;
  const open = { duration: ms, delay, easing: "ease-out" };
  return div().id(id).absolute().left(x - s / 2).top(y - s / 2).w(s).h(s).opacity(going ? 1 : 0)
    .transition("left", open).transition("top", open).transition("width", open).transition("height", open).transition("opacity", { duration: 60, delay })
    .child(div().id(`${id}-gone`).size_full().opacity(going ? 0 : 1).transition("opacity", { duration: ms * 0.7, delay: delay + ms * 0.3 })
      .child(image(art(`flare-${tone}-${look}`)).size_full()));
}
