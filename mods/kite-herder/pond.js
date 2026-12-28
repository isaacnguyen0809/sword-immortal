// The lotus pond at the window's foot, and what was finished today: a paper lantern for every thread.

import { div, image } from "gpui-kit";
import { layoutOptions, settings, window } from "herdr";
import { afloat } from "./harvest.js";
import { pigment } from "./kites.js";
import { Once, flare } from "./motion.js";
import { awake, harvest, informed, rows } from "./store.js";
import { art, go } from "./ui.js";

export const POND = 92; // the painting's height
const LANTERN = { w: 38, h: 34, x: 19, y: 27 }, LIGHT = { w: 84, h: 66, x: 42, y: 38 }; // a sprite, and where in it the lantern meets the water
const GLIDE = { duration: 2600, easing: "ease-in-out" };
const NEAR = 0.6; // lanterns this big pass in front of the lotus

// A sprite of `box`, `k` times its size, set down on (0, 0).
const sprite = (id, file, box, k) => div().id(id).absolute().left(-box.x * k).top(-box.y * k).w(box.w * k).h(box.h * k)
  .transition("left", GLIDE).transition("top", GLIDE).transition("width", GLIDE).transition("height", GLIDE).child(image(art(file)).size_full());

export class Pond {
  constructor() {
    this.once = new Once();
    this.seen = null; // each lantern's answers at the last look
    this.set = new Set(); // lanterns already on the water
  }

  // A new lantern is set on the water beside you; one that gets another answer flares where it floats.
  notice(cx, list) {
    if (!informed()) return;
    const before = this.seen;
    this.seen = new Map(list.map((l) => [l.id, l.count]));
    if (!before || layoutOptions().wind === false || !awake()) { this.set = new Set(this.seen.keys()); return; }
    for (const l of list) {
      if (before.get(l.id) === l.count) continue;
      this.once.add(cx, { id: l.id }, 1900);
      if (!before.has(l.id)) cx.timer.after(60, (cx) => { this.set.add(l.id); cx.notify(); });
    }
  }

  lantern(l, look, windy, thread) {
    const name = pigment(l.color), here = this.set.has(l.id), k = l.k;
    const pace = 2300 + ((l.x * 37) % 1700); // each on its own ripple
    const wide = Math.max(9, 27 * k), high = Math.max(8, 23 * k);
    return div().id(`lantern-${l.id}`).absolute().left(l.x).top(here ? l.y : l.y - 10).opacity(here ? 1 : 0)
      .transition("left", GLIDE).transition("top", GLIDE).transition("opacity", { duration: 500 })
      .child(div().id(`${l.id}-bob`).absolute().left(0).top(0).when(windy && k > 0.3, (el) => el.loop("top", { from: -0.9 * k, to: 1.1 * k, period: pace, easing: "ease-in-out" }))
        .child(div().id(`${l.id}-burn`).absolute().left(0).top(0).opacity(l.light).when(windy && k > 0.45, (el) => el.loop("opacity", { from: l.light * 0.78, to: l.light, period: pace * 0.41, easing: "ease-in-out" }))
          .child(sprite(`${l.id}-light`, `light-${name}-${look}`, LIGHT, k)))
        .child(sprite(`${l.id}-paper`, `lantern-${name}-${look}-${k < 0.5 ? "s" : "l"}`, LANTERN, k)))
      .child(div().id(`${l.id}-hit`).absolute().left(-wide / 2).top(2 * k - high).w(wide).h(high).tooltip(l.tip).when(Boolean(thread), (el) => el.cursor_pointer().on_click(() => go(thread))));
  }

  // Rings on the water and a breath of jade, where an answer came in.
  lit(one, l, look) {
    const { key, going } = one;
    const ring = (n) => {
      const s = l.k * (going ? 0.9 : 0.12), open = { duration: 1300, delay: n * 280, easing: "ease-out" };
      return div().id(`${key}-ring${n}`).absolute().left(l.x - 46 * s).top(l.y - 13 * s).w(92 * s).h(26 * s).opacity(going ? 0 : 0.9)
        .transition("left", open).transition("top", open).transition("width", open).transition("height", open).transition("opacity", { ...open, easing: "ease-in" }).child(image(art(`ripple-${look}`)).size_full());
    };
    return div().id(key).absolute().left(0).top(0).size_full().child(ring(0)).child(ring(1))
      .child(flare(`${key}-flare`, l.x, l.y - 9 * l.k, 40 + 60 * l.k, { tone: "jade", look, going, delay: 120, ms: 900 }));
  }

  element(cx) {
    const look = settings().dark ? "dark" : "light";
    const windy = layoutOptions().wind !== false && window()?.active !== false;
    const list = afloat(harvest(), Date.now());
    this.notice(cx, list);
    const open = new Map(rows().filter((r) => r.key).map((r) => [r.key.slice(0, r.key.lastIndexOf(":")), r]));
    const show = (l) => this.lantern(l, look, windy, open.get(l.id));
    const near = list.filter((l) => l.k >= NEAR), far = list.filter((l) => l.k < NEAR);
    const plate = (name) => image(art(`${name}-${look}`)).absolute().left(0).top(0).size_full();
    return div().id("pond").absolute().left(0).bottom(0).w(470).h(POND)
      .children([plate("pond"), ...far.map(show), plate("plants"), ...near.map(show)])
      .children(this.once.items.flatMap((one) => { const l = list.find((x) => x.id === one.id); return l ? [this.lit(one, l, look)] : []; }));
  }
}
