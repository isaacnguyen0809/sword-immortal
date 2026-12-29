// The painted sky over the window. The herder holds a string for every thread, and each thread is a kite:
// near and tugging when it needs you, high in the wind while it works, small and pale once it rests.

import { Background, PathBuilder, div, image } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { checking, layoutOptions, openOverlay, settings, theme, window } from "herdr";
import { asInHanoi, follows, skyAt, themeAt } from "./hours.js";
import { BAND, HAND, TRAIN, coach, flock, pigment, string, track } from "./kites.js";
import { land, reach, says, sink, still, tints } from "./land.js";
import { lunarDay } from "./moon.js";
import { Once, carry, during, flare } from "./motion.js";
import { across, rest, unrest } from "./look.js";
import { happened, states, toneOf } from "./signals.js";
import { awake, cloudsSay, informed, kites, pointer, rows, turn, weather } from "./store.js";
import { TITLE, alpha, art, go, mark, picture, remember, sidebarShows, spaceKey, zoom } from "./ui.js";

const stop = (_e, cx) => cx.stop_propagation();
const DRIFT = { duration: 1500, easing: "ease-in-out" };
const APPEAR = { duration: 900, delay: 900, easing: "ease-out" };
const SUN = 51; // how big it is, from its middle
const FIREFLIES = [[34, 84, 13, 4100], [92, 91, 9, 5300], [137, 78, 11, 3700], [322, 92, 10, 4700], [363, 82, 13, 5900], [408, 99, 9, 3300], [497, 95, 10, 6100], [588, 103, 8, 4900]];
// Where a seal sits on each kite, from the point its string is tied to.
const SEAL = { flute: [44, -34], diamond: [25, -35], carp: [6, -36], butterfly: [47, -35], swallow: [42, -33], star: [33, -33] };
const LEAVE = 3400;
// Storm clouds, and where they begin. Both ends are thin; in a wide window each bank comes again there, but not where the other one does.
const BANK = { x: 340, w: 2070, h: 74, sways: 26, next: { back: 1940, front: 2050 } };
const MIST = { w: 2760, h: 53, from: -230, to: -90 }; // its box is higher by 1, as the land's is
const RAIN = { w: 1240, h: 1420, slant: 0.16, ms: 4200 }; // a sheet of rain, how far it goes sideways, and how long it takes to fall past
const SHOWER = 5; // sheets
const GATHER = 6000; // ms until the clouds are there, and until they are gone
const CATCH = { response: 1050, damping: 0.52 }; // a kite that finds the wind goes a little too high first

// Herdr cuts a drawing off after about 50 ms, and a busy Mac is slow. A string costs the most to work out and seldom
// moves, so its shape is kept.
const lines = new Map();

function stroke(points, width, from, to) {
  const key = `${width}:${points.join(" ")}`;
  let line = lines.get(key);
  if (!line) {
    const p = PathBuilder.stroke(width);
    p.move_to(...points[0]);
    p.cubic_bezier_to(...points[3], ...points[1], ...points[2]);
    line = p.build();
    if (lines.size > 400) lines.clear();
    lines.set(key, line);
  }
  return globalThis.window.paint_path(line, Background.linear_gradient(90, from, to)).absolute().left(0).top(0).size_full();
}

const lookNow = () => (settings().dark === true ? "dark" : "light");

export class Sky {
  constructor(cx) {
    this.width = 1636;
    this.scene = Date.now(); // a new sky takes nothing over from the one before it
    this.at(lookNow());
    this.aloft = new Set(); // kites that have left the hand
    this.there = new Set(); // and those that have reached their place: only then do they let their coaches out
    this.lifting = false;
    this.once = new Once();
    this.seen = null; // each thread's state at the last look
    this.last = new Map(); // where each kite flew at the last look
    this.level = 0; // the weather at the last look
    this.clouds = null; // null: none. false: just put up, unseen. true: over us
    this.rain = new Once();
    this.bolts = new Once();
    this.trains = new Map(); // each thread's coaches: how many there should be, are drawn, and are let out
    this.held = new Map(); // threads whose news is still on its way along the string: the sky shows them as they were
    if (checking()) return;
    cx.timer.every(60000, (cx) => { if (awake()) cx.notify(); });
  }

  // The hour the sky shows, and the colors that go with it.
  at(look) {
    const was = this.hour;
    const now = asInHanoi(Date.now());
    this.day = lunarDay(now);
    this.hour = skyAt(now);
    if (layoutOptions().hours === false) this.hour = still(look, this.hour);
    // When the light jumps, the land is a new one: the old would be seen through while it changes.
    if (was && !follows(was, this.hour)) this.scene += 1;
    this.tint = tints(look, this.hour);
    // Where to reach for the sun or the moon: when it is under the hill, right above it.
    this.spot = { x: this.hour.body.x, y: Math.min(76, this.hour.body.y) };
  }

  // A kite new to the sky leaves the herder's hand and climbs to its place, one after another.
  lift(cx, flying) {
    const [aloft, there] = [this.aloft, this.there].map((was) => new Set(flying.map((k) => k.row.id).filter((id) => was.has(id) || layoutOptions().wind === false)));
    this.aloft = aloft;
    this.there = there;
    const next = flying.filter((k) => !this.aloft.has(k.row.id)).sort((a, b) => b.x - a.x)[0];
    if (!next || this.lifting || checking()) return;
    this.lifting = true;
    cx.timer.after(120, (cx) => { this.lifting = false; this.aloft.add(next.row.id); cx.notify(); });
    cx.timer.after(120 + DRIFT.duration, (cx) => { this.there.add(next.row.id); cx.notify(); });
  }

  // News runs along its string: a letter up to a thread you gave work, a light down to your hand once it answers.
  // A thread that ends lets its kite go, one left alone for a day sends it to the egrets.
  notice(cx, real) {
    if (!real.length || !informed() || checking()) return; // no threads at all is Herdr still connecting
    const before = this.seen;
    this.seen = states(real);
    if (layoutOptions().wind === false || !awake()) return;
    for (const { id, what } of happened(before, real)) {
      const k = this.last.get(id);
      if (!k || !this.aloft.has(id) || this.held.has(id)) continue;
      if (what === "closed" || what === "parked") { this.once.add(cx, { what, k }, LEAVE); continue; }
      const up = what === "sent", ms = 560 + (k.x - HAND.x) * 0.66;
      const points = track(k.x, k.y, k.slack);
      this.held.set(id, before.get(id));
      this.once.add(cx, { what, id, k, up, ms, points: up ? points : points.reverse() }, ms + 1400);
      cx.timer.after(ms, (cx) => { this.held.delete(id); cx.notify(); });
    }
  }

  // The string glowing behind what runs along it: a window slides along, and the string in the window stays where it is.
  trail(look, one) {
    const { key, k, up, ms, points, going } = one;
    const line = string(k.x, k.y, k.slack).whole;
    const slide = { duration: ms, easing: "linear" };
    const [x] = going ? points[points.length - 1] : points[0];
    const glow = (long, a, wide, n) => {
      const left = x - (up ? long : 0);
      return div().id(`${key}-glow${n}`).absolute().left(left).top(0).w(long).h(BAND).overflow_hidden().transition("left", slide)
        .child(div().id(`${key}-still${n}`).absolute().left(-left).top(0).w(this.width).h(BAND).transition("left", slide).child(stroke(line, wide, alpha(this.tint.lit, a), alpha(this.tint.lit, a))));
    };
    return during(`${key}-tail`, going, 0, ms, [[190, 0.22, 1.5], [120, 0.3, 1.7], [64, 0.45, 2], [28, 0.7, 2.3]].map((g, n) => glow(...g, n)), 420);
  }

  // The letter or the light itself, and the flares where it leaves and arrives.
  news(look, one) {
    const { key, up, ms, points, going } = one;
    const from = points[0], to = points[points.length - 1];
    const tone = up ? "gold" : toneOf(rows().find((r) => r.id === one.id)?.state);
    const ember = (size) => picture(`ember-${look}`, size, size).absolute().left(-size / 2).top(-size / 2);
    const head = div().absolute().left(0).top(0).child(ember(up ? 26 : 32)).when(up, (el) => el.child(image(art(`letter-${look}`)).absolute().left(-10).top(-8).w(20).h(16)));
    const end = { look, going, tone };
    return div().id(key).absolute().left(0).top(0).size_full()
      .child(flare(`${key}-from`, from[0], from[1], up ? 62 : 96, { ...end, tone: "gold", ms: 620 })) // what it says is known when it arrives
      .child(during(`${key}-head`, going, 0, ms - 30, [carry(`${key}-way`, points, going, ms, head)], 90))
      .child(flare(`${key}-to`, to[0], to[1], up ? 124 : 74, { ...end, delay: ms - 20 }))
      // The sun or the moon wears the color of the answer for a moment.
      .when(!up, (el) => el.child(flare(`${key}-halo`, this.spot.x, this.spot.y, look === "dark" ? 206 : 166, { ...end, delay: ms + 60, ms: 1300 })));
  }

  // A kite nobody holds any more: downwind and away while its string drops, or up to the egrets.
  leave(look, one) {
    const { key, k, going, what } = one;
    const away = what === "parked" ? { x: this.width - 128, y: 30, k: 0.12 } : { x: k.x + 460, y: -18, k: 0.46 };
    const box = going ? { left: away.x - 82 * k.k * away.k, top: away.y - 72 * k.k * away.k, w: k.box.w * away.k, h: k.box.h * away.k } : k.box;
    const drift = { duration: LEAVE, easing: "ease-in-out" };
    const line = string(k.x, k.y, k.slack).whole, ink = alpha(this.tint.ink, 0.5);
    return div().id(key).absolute().left(0).top(0).size_full()
      .child(div().id(`${key}-string`).absolute().left(0).top(going ? 58 : 0).size_full().opacity(going ? 0 : 1)
        .transition("top", { duration: 1100, easing: "ease-in" }).transition("opacity", { duration: 1100, easing: "ease-in" }).child(stroke(line, 1, ink, alpha(this.tint.ink, 0.12))))
      .child(div().id(`${key}-kite`).absolute().left(box.left).top(box.top).w(box.w).h(box.h).opacity(going ? 0 : k.alpha)
        .transition("left", drift).transition("top", { ...drift, easing: "ease-in" }).transition("width", drift).transition("height", drift).transition("opacity", { duration: 900, delay: LEAVE - 950 })
        .child(image(art(`kite-${k.shape}-${pigment(spaceKey(k.row.space))}-${look}-${k.small ? "s" : "l"}`)).size_full()));
  }

  // Clouds gather while this Mac labors. When it is out of breath, it rains and thunders.
  brew(cx, level) {
    if (level === this.level) return;
    const was = this.level;
    this.level = level;
    if (level && this.clouds === null) { this.clouds = false; cx.timer.after(60, (cx) => { this.clouds = true; cx.notify(); }); }
    if (!level) cx.timer.after(GATHER + 500, (cx) => { if (!this.level) { this.clouds = null; cx.notify(); } });
    if (level === 2 && was !== 2 && layoutOptions().wind !== false) { cx.timer.after(GATHER * 0.4, (cx) => this.pour(cx)); cx.timer.after(GATHER * 0.7, (cx) => this.thunder(cx)); }
  }

  // Showers: a few sheets of rain one after another, then a while without.
  pour(cx, sheet = 1) {
    if (this.level !== 2) return;
    if (awake()) this.rain.add(cx, {}, RAIN.ms);
    const last = sheet === SHOWER;
    cx.timer.after(RAIN.ms - 700 + (last ? 9000 + Math.random() * 12000 : 0), (cx) => this.pour(cx, last ? 1 : sheet + 1));
  }

  thunder(cx) {
    if (this.level !== 2) return;
    if (awake()) this.bolts.add(cx, { x: 420 + Math.random() * (this.width - 620), n: Math.floor(Math.random() * 3) }, 1000);
    cx.timer.after(4000 + Math.random() * 9000, (cx) => this.thunder(cx));
  }

  // The sky darkens, one bank drifts in behind the other, and lightning strikes between them.
  storm(look, windy) {
    const here = this.clouds && this.level > 0;
    const come = { duration: GATHER, easing: "ease-out" }, night = look === "dark";
    const shade = night ? "#05070B" : "#2B2B58";
    const bank = (name, from, period) => div().id(`bank-${name}`).absolute().left(here ? BANK.x : BANK.x + from).top(here ? 0 : -14).w(BANK.w).h(BANK.h).opacity(here ? (this.level === 2 ? 1 : 0.82) : 0)
      .transition("left", come).transition("top", come).transition("opacity", { duration: GATHER * 0.7 })
      .child(div().id(`bank-${name}-drift`).absolute().left(0).top(0).size_full().when(windy, (el) => el.loop("left", { from: -BANK.sways, to: BANK.sways, period }))
        .children(Array.from({ length: reach(this.width, BANK.next[name], BANK.x - BANK.sways) }, (_, i) => image(art(`storm-${name}-${look}`)).absolute().left(i * BANK.next[name]).top(0).w(BANK.w).h(BANK.h))));
    const flash = (one) => {
      const strike = (id, from, until, fade, a) => during(`${one.key}-${id}`, one.going, from, until, [
        div().absolute().left(0).top(0).size_full().bg(alpha(night ? "#FFE3A6" : "#FFFFFF", (night ? 0.13 : 0.24) * a)),
        image(art(`bolt-${one.n}-${look}`)).absolute().left(one.x - 105).top(0).w(210).h(120).opacity(a)], fade);
      return div().id(one.key).absolute().left(0).top(0).size_full().child(strike("a", 0, 120, 60, 0.85)).child(strike("b", 210, 430, 460, 1));
    };
    return div().id("storm").absolute().left(0).top(0).size_full()
      .child(div().id("storm-shade").absolute().left(0).top(0).size_full().opacity(here ? 1 : 0).transition("opacity", { duration: GATHER * 0.7 })
        .child(globalThis.window.paint_path(PathBuilder.fill().add_polygon([[0, 0], [this.width, 0], [this.width, BAND], [0, BAND]], true).build(), Background.linear_gradient(180, alpha(shade, night ? 0.6 : 0.4), alpha(shade, 0.08))).absolute().left(0).top(0).size_full()))
      .child(bank("back", -150, 41000)).children(this.bolts.items.map(flash)).child(bank("front", 170, 29000));
  }

  // Sheets of rain, one after another, slanting down the wind.
  falling(look) {
    const high = RAIN.h - BAND, from = -high * RAIN.slant, sheets = Array.from({ length: reach(this.width, RAIN.w, from) }, (_, i) => i * RAIN.w);
    return this.rain.items.map((one) => {
      const fall = { duration: RAIN.ms, easing: "linear" };
      return div().id(one.key).absolute().left(one.going ? 0 : from).top(one.going ? 0 : -high).w(sheets.length * RAIN.w).h(RAIN.h).transition("left", fall).transition("top", fall)
        .child(during(`${one.key}-seen`, one.going, 0, RAIN.ms - 750, sheets.map((x) => image(art(`rain-${look}`)).absolute().left(x).top(0).w(RAIN.w).h(RAIN.h)), 700));
    });
  }

  // What shows only once a kite is up: its string, its light, its seal.
  shown(id, k, child) {
    return div().id(`${id}-${k.row.id}`).absolute().left(0).top(0).size_full().opacity(this.aloft.has(k.row.id) ? 1 : 0).transition("opacity", APPEAR).child(child);
  }

  kite(t, k, look, windy, space) {
    const { row } = k, gale = this.level;
    const wind = gale ? { x: k.wind.x * 1.7, y: k.wind.y * 1.8, period: k.wind.period / 1.5 } : k.wind;
    const up = this.aloft.has(row.id);
    const box = up ? k.box : { left: HAND.x - 12, top: HAND.y - 8, w: 23, h: 15 };
    const near = space ? space === row.space : row.focused || pointer.row === row.id;
    const loud = near || row.state === "asks" || row.state === "blocked";
    const { ink } = this.tint;
    const full = near ? 0.95 : k.line;
    const { far } = string(k.x, k.y, k.slack, loud);
    // The last stretch of string swings with its kite; its other end is lost in the light.
    const reach = far.map(([x, y]) => [x - k.box.left, y - k.box.top]);
    const sway = (id, side, by, period, child) => div().id(`${id}-${row.id}`).absolute().left(0).top(0).size_full()
      .when(windy, (el) => el.loop(side, { from: -by, to: by, period })).child(child);
    // Under the pointer or on screen a kite stands in its own light; at night they are all lanterns.
    const lamp = near ? 148 : loud ? 128 : 96;
    const glow = picture(`glow-${look}`, lamp, lamp).absolute().left(82 * k.k - lamp / 2).top(72 * k.k - lamp / 2).opacity(near ? 1 : loud ? 0.8 : 0.5);
    const body = div().absolute().left(0).top(0).size_full()
      .child(this.shown("line", k, stroke(reach, near ? 1.3 : loud ? 1.1 : 0.8, alpha(ink, 0), alpha(ink, full))))
      .when(near || (look === "dark" && !k.small), (el) => el.child(this.shown("glow", k, glow)))
      .child(image(art(`kite-${k.shape}-${pigment(spaceKey(row.space))}-${look}-${k.small ? "s" : "l"}`)).absolute().left(0).top(0).size_full())
      .when(up, (el) => el.children(this.train(k, look, windy)))
      .when(row.state === "asks" || row.state === "blocked" || row.state === "finished", (el) => el.child(this.shown("tag", k, this.tag(t, k))));
    return div().id(`kite-${row.id}`).absolute().left(box.left).top(box.top).w(box.w).h(box.h).opacity(!up ? 0 : near ? 1 : space ? 0.28 : k.alpha)
      .transition("left", DRIFT).spring("top", CATCH).transition("width", DRIFT).transition("height", DRIFT).transition("opacity", 600)
      .child(sway("x", "left", wind.x, wind.period * 1.37, sway("y", "top", wind.y, wind.period, body)));
  }

  // A coach is drawn folded up behind its kite before it is let out, and for a while longer once it is called back.
  couple(cx, { id, crew }) {
    const want = Math.min(TRAIN, crew.length), t = this.trains.get(id) ?? { want: 0, drawn: 0, out: 0, due: false };
    if (!want && !t.drawn) return void this.trains.delete(id);
    this.trains.set(id, t);
    t.want = want;
    if (want < t.out) { t.out = want; cx.timer.after(1600, (cx) => { t.drawn = Math.max(t.out, t.want); cx.notify(); }); }
    if (want <= t.out || t.due || !this.there.has(id) || checking()) return;
    t.drawn = Math.max(t.drawn, want);
    t.due = true;
    cx.timer.after(60, (cx) => { t.due = false; t.out = Math.min(t.want, t.drawn); cx.notify(); });
  }

  // Its sub-agents: small kites that unfold down the wind as they start, and fold back into it when they are done.
  train(k, look, windy) {
    const t = this.trains.get(k.row.id), tie = [82 * k.k, 72 * k.k], s = 0.18 * (k.k / 0.42);
    return Array.from({ length: t?.drawn ?? 0 }, (_, i) => {
      const out = i < t.out, [x, y] = out ? coach(i, k.k) : [6, 10], [px, py] = i ? coach(i - 1, k.k) : [5, 15];
      const w = 230 * s, h = 150 * s, id = `coach-${k.row.id}-${i}`, unfold = { duration: 900, delay: i * 90, easing: "ease-out" };
      // The line to the one before it, seen from its own tie point. Folding up it would hang in the wrong place.
      const line = () => stroke([[82 * s - x + px, 72 * s - y + py], [82 * s - x + px + 2, 72 * s - (y - py) * 0.3], [82 * s - 4, 72 * s - 1], [82 * s, 72 * s]], 0.8, alpha(this.tint.ink, 0.55), alpha(this.tint.ink, 0.55));
      return div().id(id).absolute().left(tie[0] + x - 82 * s).top(tie[1] + y - 72 * s).w(w).h(h).opacity(out ? 1 : 0)
        .transition("left", unfold).transition("top", unfold).transition("opacity", { duration: 500, delay: i * 90 })
        .child(div().id(`${id}-bob`).absolute().left(0).top(0).size_full().when(windy && out, (el) => el.loop("top", { from: -1.6 - i * 0.35, to: 1.6 + i * 0.35, period: 1900 + i * 260 }))
          .when(out, (el) => el.child(line())).child(image(art(`kite-diamond-${pigment(spaceKey(k.row.space))}-${look}-s`)).absolute().left(0).top(0).size_full()));
    });
  }

  // A round seal on the paper: the same mark the list uses.
  tag(t, k) {
    const { row } = k;
    const finished = row.state === "finished";
    const size = finished ? 11 : 17;
    const [x, y] = SEAL[k.shape];
    return div().absolute().left((82 + x) * k.k - size / 2).top((72 + y) * k.k - size / 2).size(size).rounded_full().border(1.5).border_color(t.background)
      .bg(finished ? t.done : t.blocked).flex().items_center().justify_center().text_size(11).font_bold().text_color(t.background)
      .when(!finished, (el) => el.child(row.state === "asks" ? "?" : "!"));
  }

  hit(t, k) {
    const { row, hit } = k;
    return div().id(`hit-${row.id}`).absolute().left(hit.left).top(hit.top).w(hit.w).h(hit.h).cursor_pointer()
      .on_hover((over, cx) => rest(cx, row, over, () => ({ x: across(k.x, this.width) * zoom(), y: (BAND + 2) * zoom() }), 450))
      .on_mouse_down("left", stop)
      .on_click(() => { unrest(); go(row); })
      .on_mouse_down("right", (_e, cx) => {
        cx.stop_propagation();
        unrest();
        openOverlay({ mod: "menu", kind: "popup", width: 200, props: { tab: "tab", target: { id: row.tab, space: row.space } } });
      });
  }

  // The name of the kite under the pointer, on a slip of paper, and who works for it.
  slip(t, k) {
    const { title, crew } = k.row;
    const said = crew.map((c) => c.name).join(" · ");
    const w = Math.min(crew.length ? 420 : 330, Math.max(44 + title.length * 6.1, 24 + said.length * 5.6)), h = crew.length ? 39 : 23;
    return v_flex().absolute().left(Math.max(6, Math.min(this.width - w - 6, k.x - w / 2))).top(Math.min(BAND - h - 4, k.y + 62 * k.k)).max_w(crew.length ? 420 : 330).h(h).px(9).rounded(6).justify_center()
      .bg(t.popover).border(1).border_color(t.input).shadow_md()
      .child(h_flex().gap(6).items_center().child(mark(t, k.row, t.popover)).child(div().min_w(0).truncate().text_size(12).font_family(TITLE).text_color(t.foreground).child(title)))
      .when(crew.length > 0, (el) => el.child(div().min_w(0).truncate().text_size(10.5).line_height("14px").text_color(t.muted).child(said)));
  }

  // Threads left alone for more than a day have flown off with the egrets.
  egrets(t, parked, look, windy) {
    const n = Math.min(11, parked);
    const x = this.width - 128, y = 30;
    return div().id("egrets").absolute().left(x - 92).top(y - 24).w(176).h(56).cursor_pointer()
      .tooltip(`${parked} parked ${parked === 1 ? "thread" : "threads"}: show ${parked === 1 ? "it" : "them"} in the list`)
      .on_mouse_down("left", stop).on_click(() => { remember("parked", true); remember("folded", []); })
      .child(div().id("egrets-glide").absolute().left(0).top(0).size_full().when(windy, (el) => el.loop("left", { from: -9, to: 9, period: 17000 }))
        .children(Array.from({ length: n }, (_, i) => {
          const rank = Math.ceil(i / 2), side = i % 2 ? 1 : -1, s = 1 - rank * 0.045;
          // Two poses that change places at once: each fades through far more than it has, so only the turn of the loop shows. Every third one glides.
          const pose = (name, up) => div().id(`egret-${i}-${name}`).absolute().left(0).top(0).opacity(up ? 1 : 0)
            .when(windy && i % 3 !== 2, (el) => el.loop("opacity", { from: up ? 7 : -6, to: up ? -6 : 7, period: 980 + i * 70 })).child(picture(`egret-${name}-${look}`, 19 * s, 12 * s));
          return div().absolute().left(82 + side * rank * 14.5 - (i % 3)).top(12 + rank * 4.6 + (i % 4) * 1.1).child(pose("a", i % 3 !== 1)).child(pose("b", i % 3 === 1));
        })));
  }

  render(cx) {
    const t = theme();
    const look = lookNow();
    this.at(look);
    const windy = layoutOptions().wind !== false && window()?.active !== false;
    const real = rows();
    this.notice(cx, real);
    this.brew(cx, layoutOptions().storms === false ? 0 : weather());
    const all = real.map((r) => (this.held.has(r.id) ? { ...r, state: this.held.get(r.id) } : r));
    const parked = real.filter((r) => r.state === "parked").length;
    const flying = flock(all, kites(), this.width - (parked ? 128 : 0));
    this.last = new Map(flying.map((k) => [k.row.id, k]));
    this.lift(cx, flying);
    for (const k of flying) this.couple(cx, k.row);
    const over = flying.find((k) => k.row.id === pointer.row);
    // On a space's name in the list, its kites come forward and the others fade.
    const space = sidebarShows() && flying.some((k) => k.row.space === pointer.space) ? pointer.space : null;
    const { ink } = this.tint;
    return div().id("sky").relative().size_full().overflow_hidden().bg(t.chrome)
      .on_size_change((size, cx) => { const w = size.width / zoom(); if (Math.abs(w - this.width) > 0.5) { this.width = w; cx.notify(); } })
      .child(land(look, this.hour, this.width, this.day, windy, this.scene))
      .child(sink(t.chrome, this.width))
      .when(parked > 0, (el) => el.child(this.egrets(t, parked, look, windy)))
      .child(div().id("mist").absolute().left((MIST.from + MIST.to) / 2).top(70).when(windy, (el) => el.loop("left", { from: MIST.from, to: MIST.to, period: 110000 }))
        .children(Array.from({ length: reach(this.width, MIST.w - 1, MIST.from) }, (_, i) => div().absolute().left(i * (MIST.w - 1)).top(0).child(picture(`mist-${look}${i ? "-on" : ""}`, MIST.w, MIST.h)))))
      .when(this.clouds !== null, (el) => el.child(this.storm(look, windy)))
      .children(flying.map((k) => {
        const near = space ? space === k.row.space : k.row.focused || pointer.row === k.row.id;
        const loud = near || k.row.state === "asks" || k.row.state === "blocked";
        return this.shown("held", k, stroke(string(k.x, k.y, k.slack, loud).near, near ? 1.3 : loud ? 1.1 : 0.8, alpha(ink, space && !near ? 0.12 : Math.max(0.3, (near ? 0.95 : k.line) * 0.85)), alpha(ink, 0)));
      }))
      .children(this.once.items.filter((one) => one.points).map((one) => this.trail(look, one)))
      .children(flying.map((k) => this.kite(t, k, look, windy, space)))
      .children(this.once.items.map((one) => (one.points ? this.news(look, one) : this.leave(look, one))))
      .when(this.hour.night > 0, (el) => el.child(div().id("fireflies").absolute().left(0).top(0).size_full().opacity(this.hour.night).children(FIREFLIES.map(([x, y, s, period], i) => div().id(`fly-${i}`).absolute().left(x).top(y).opacity(windy ? 0 : 0.6)
        .when(windy, (el) => el.loop("opacity", { from: 0, to: 0.95, period })).child(picture("firefly", s, s))))))
      .children(this.falling(look))
      // Whatever theme is on, the picture ends in the window's own color.
      .child(globalThis.window.paint_path(PathBuilder.fill().add_polygon([[0, BAND - 9], [this.width, BAND - 9], [this.width, BAND + 1], [0, BAND + 1]], true).build(), Background.linear_gradient(180, alpha(t.chrome, 0), t.chrome)).absolute().left(0).top(0).size_full())
      .child(div().id("disc").absolute().left(this.spot.x - SUN).top(this.spot.y - SUN).size(SUN * 2).rounded_full().cursor_pointer()
        .tooltip(says(look, this.hour, this.day, layoutOptions().daylight === true && themeAt(asInHanoi(Date.now())).look === look))
        .on_mouse_down("left", stop).on_click((_e, cx) => turn(look === "light" ? "dark" : "light", cx)))
      .when(this.level > 0, (el) => el.child(div().id("clouds-say").absolute().left(BANK.x + 60).top(0).w(Math.max(0, this.width - BANK.x - 60)).h(44).tooltip(cloudsSay())))
      .children(flying.map((k) => this.hit(t, k)))
      .when(Boolean(over), (el) => el.child(this.slip(t, over)));
  }
}
