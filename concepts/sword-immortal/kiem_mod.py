"""Đổi cảnh thả diều thành ngự kiếm trong một bản mod chạy thử. usage: kiem_mod.py <mod gốc> <mod bản thử> (chạy sau kiem_art.py, đọc trung.json)"""
import sys, os
src, dst = sys.argv[1:]; tomb = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trung.json")).read()
def patch(f, *subs):
    t = open(f"{src}/{f}", encoding="utf-8").read()
    for a, b in subs:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(f"{dst}/{f}", "w", encoding="utf-8").write(t)
def cut(t, a, b): return t[t.index(a):t.index(b)]
K = open(f"{src}/kites.js", encoding="utf-8").read(); S = open(f"{src}/sky.js", encoding="utf-8").read()
patch("kites.js",
 ("export const HAND = { x: 241.98, y: 51.39 };", "export const HAND = { x: 284.2, y: 17.2 };"),
 ("const BOX = { w: 230, h: 150, x: 82, y: 72 };", "const BOX = { w: 230, h: 230, x: 115, y: 115 };"),
 ("[(17 + i * 14.5) * (k / 0.42), (31 + 17 * (1 - Math.exp(-i * 0.5))) * (k / 0.42)]", "[-(20 + i * 17) * (k / 0.52), (19 + i * 7.5) * (k / 0.52)]"),
 (cut(K, "// How near and how high", "const FROM = 446"), '''// How a sword holds itself says what its thread does: flat at work, upright in mid-air when it calls you,
// leaning once it is done, planted low in the hills while it rests.
const FLIGHT = {
  blocked: { y: 55, k: 0.54, alpha: 1, wind: [0.5, 1.8, 1700], pose: "stand" }, asks: { y: 55, k: 0.54, alpha: 1, wind: [0.5, 1.8, 2300], pose: "stand" },
  finished: { y: 66, k: 0.42, alpha: 1, wind: [0, 1.6, 5200], pose: "lean" },
  working: { y: 42, k: 0.52, alpha: 1, wind: [9, 3, 3400], pose: "flat" }, background: { y: 44, k: 0.42, alpha: 0.95, wind: [6, 3, 4600], pose: "flat" },
  idle: { y: 72, k: 0.36, alpha: 0.72, wind: [0, 0, 7600], pose: "plant" },
};
'''),
 (cut(K, "  return up.map((r) => {\n    const { shape, slot }", "// The stretch of a cubic"), '''  return apart(up.map((r) => {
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

'''))
im = lambda n: "image(art(`%s-${k.shape}-${pig}`)).absolute().left(0).top(0).size_full()" % n
new_kite = '''    const pig = pigment(spaceKey(row.space)), { calls } = k, turning = this.once.items.find((one) => one.what === "turn" && one.id === row.id);
    const loop = (id, prop, from, to, period, child) => div().id(`${id}-${row.id}`).absolute().left(0).top(0).size_full().when(windy && from !== to, (el) => el.loop(prop, { from, to, period })).child(child);
    // While a sword turns, neither the pose it leaves nor the one it takes is there: only the steps between.
    const pose = (id, children) => div().id(`${id}-${row.id}`).absolute().left(0).top(0).size_full().opacity(k.pose === id ? 1 : 0)
      .transition("opacity", turning ? { duration: 30, delay: k.pose === id ? 60 + turning.steps.length * STEP : 60 } : { duration: windy ? 160 : 1 }).children(children);
    const lamp = near ? 156 : 132, mid = 115 * k.k;
    const body = div().absolute().left(0).top(0).size_full()
      .when(near || calls, (el) => el.child(this.shown("glow", k, picture(`glow-${look}`, lamp, lamp).absolute().left(mid - lamp / 2).top(mid - lamp / 2).opacity(near ? 1 : 0.7))))
      .child(pose("flat", [loop("shine", "opacity", 0.76, 1, 1500, @quang), div().absolute().left(0).top(0).size_full().opacity(0.4).child(loop("stream", "left", -7 * k.k, 3 * k.k, 1300, @gio)), ...ink(look, "kiem", k.shape), @kiem]))
      // One that calls you hums: its light swells, the spirit of the sword shows behind it, and the blade trembles.
      .child(pose("stand", [loop("hum", "opacity", 0.5, 1, 1100, @minh), loop("tremble", "left", -0.55, 0.55, 150, div().absolute().left(0).top(0).size_full().children([...ink(look, "dung", k.shape), @dung]))]))
      .child(pose("lean", [...ink(look, "nghieng", k.shape), @nghieng]))
      .child(pose("plant", [div().id(`wake-${row.id}`).absolute().left(0).top(0).size_full().opacity(near ? 0.7 : 0).transition("opacity", 400).child(@minh), ...ink(look, "cam", k.shape), @cam]))
      .when(Boolean(turning), (el) => el.children(turning.steps.map((deg, i) => blink(`${turning.key}-${deg}`, turning.going, i * STEP, (i + 1) * STEP, div().absolute().left(0).top(0).size_full().children([...ink(look, `xoay${deg}`, k.shape), image(art(`xoay${deg}-${k.shape}-${pig}`)).absolute().left(0).top(0).size_full()])))))
      .when(up, (el) => el.children(this.train(k, look, windy)))
      .when(!turning && (calls || row.state === "finished"), (el) => el.child(this.shown("tag", k, this.tag(t, k))));
    return div().id(`kite-${row.id}`).absolute().left(box.left).top(box.top).w(box.w).h(box.h).opacity(!up ? 0 : near ? 1 : space ? 0.28 : k.alpha)
      .transition("left", DRIFT).spring("top", CATCH).transition("width", DRIFT).transition("height", DRIFT).transition("opacity", 600)
      .child(loop("x", "left", -wind.x, wind.x, wind.period * 1.37, loop("y", "top", -wind.y, wind.y, wind.period, body)));
  }

  // A sword that changes its pose turns through the steps between. A newer turn takes the place of one still going on.
  swing(cx, flying) {
    const was = this.poses;
    this.poses = new Map(flying.map((k) => [k.row.id, k.pose]));
    if (checking() || layoutOptions().wind === false || !awake()) return;
    for (const { row: { id }, pose } of flying) {
      if (!was.has(id) || was.get(id) === pose) continue;
      const [from, to] = [ANGLE[was.get(id)], ANGLE[pose]], steps = STEPS.filter((d) => d > Math.min(from, to) && d < Math.max(from, to));
      this.once.items = this.once.items.filter((one) => one.what !== "turn" || one.id !== id);
      if (steps.length) this.once.add(cx, { what: "turn", id, steps: from < to ? steps : steps.reverse() }, steps.length * STEP + 120);
    }
  }

  // Under a sword that calls you, the name of its thread: as long as the next one that calls leaves room for it.
  names(t, flying, over) {
    const calls = flying.filter((k) => k.calls).sort((a, b) => a.x - b.x);
    const gap = (i) => Math.min(...[i - 1, i + 1].filter((j) => calls[j]).map((j) => Math.abs(calls[j].x - calls[i].x)), 2 * (this.width - calls[i].x));
    return calls.flatMap((k, i) => (k === over || gap(i) < 64 ? [] : [this.name(t, k, gap(i))]));
  }

  name(t, k, gap) {
    const { title, id } = k.row, w = Math.min(gap - 8, 200, 16 + title.length * 5.9);
    return h_flex().id(`name-${id}`).absolute().left(k.x - w / 2).top(BAND - 18).w(w).h(16).px(6).rounded(5).justify_center().bg(alpha(t.popover, 0.82)).opacity(this.there.has(id) ? 1 : 0).transition("opacity", 300)
      .child(div().min_w(0).truncate().text_size(10.5).font_family(TITLE).text_color(t.foreground).child(title));
  }

'''
for n in ("quang", "gio", "kiem", "minh", "dung", "nghieng", "cam"): new_kite = new_kite.replace("@"+n, im(n))
new_train = '''    return Array.from({ length: t?.drawn ?? 0 }, (_, i) => {
      const out = i < t.out, [x, y] = out ? coach(i, k.k) : [0, 0], w = 230 * s, id = `coach-${k.row.id}-${i}`, unfold = { duration: 900, delay: i * 90, easing: "ease-out" };
      return div().id(id).absolute().left(tie[0] + x - w / 2).top(tie[1] + y - w / 2).w(w).h(w).opacity(out ? 0.95 - i * 0.07 : 0)
        .transition("left", unfold).transition("top", unfold).transition("opacity", { duration: 500, delay: i * 90 })
        .child(div().id(`${id}-bob`).absolute().left(0).top(0).size_full().when(windy && out, (el) => el.loop("left", { from: -2 - i * 0.6, to: 2 + i * 0.6, period: 1500 + i * 230 }))
          .child(image(art(`kite-flute-${pigment(spaceKey(k.row.space))}-${look}-s`)).absolute().left(0).top(0).size_full()));
    });
  }

'''
new_leave = '''  // A sword called back flies to your hand, hilt first. One left alone for a day goes to rest in the tomb of swords.
  leave(look, one) {
    const { key, k, going, what } = one, rest = what === "parked", pig = pigment(spaceKey(k.row.space));
    const to = rest ? { left: this.width - 84 - 22, top: 40, w: 44, h: 44 } : { left: HAND.x - 17, top: HAND.y - 15, w: 34, h: 34 };
    const box = going ? to : k.box, move = { duration: rest ? LEAVE : HOME, easing: rest ? "ease-in-out" : "ease-in" };
    const sprite = (name) => image(art(`${name}-${k.shape}-${pig}`)).absolute().left(0).top(0).size_full();
    return div().id(key).absolute().left(0).top(0).size_full()
      .child(div().id(`${key}-sword`).absolute().left(box.left).top(box.top).w(box.w).h(box.h).opacity(going ? 0 : k.alpha)
        .transition("left", move).transition("top", move).transition("width", move).transition("height", move).transition("opacity", { duration: rest ? 900 : 110, delay: rest ? LEAVE - 950 : HOME - 60 })
        .children(ink(look, rest ? "cam" : "kiem", k.shape)).child(sprite(rest ? "cam" : "kiem")))
      .when(!rest, (el) => el.child(flare(`${key}-home`, HAND.x, HAND.y, 110, { look, going, tone: "gold", delay: HOME - 40 })));
  }

'''
new_tomb = '''  // The tomb of swords: threads left alone for more than a day stand in the far hill.
  tomb(t, parked, look) {
    const x = this.width - TOMB.w + 8;
    return div().id("tomb").absolute().left(x).top(BAND - TOMB.h).w(TOMB.w).h(TOMB.h).cursor_pointer()
      .tooltip(`${parked} parked ${parked === 1 ? "thread" : "threads"}: show ${parked === 1 ? "it" : "them"} in the list`)
      .on_mouse_down("left", stop).on_click(() => { remember("parked", true); remember("folded", []); })
      .children(TOMB.at.slice(0, parked).map(([px, py], i) => { const s = 46 - (i % 3) * 5; return image(art(`co-${(i * 2) % 3}`)).absolute().left(px - s / 2).top(py + 7 - s * 0.86).w(s).h(s); }))
      .child(image(art(`trung-${look === "light" && this.hour.night > 0.5 ? "night" : look}`)).absolute().left(0).top(0).w(TOMB.w).h(TOMB.h));
  }

'''
patch("sky.js",
 (cut(S, "    const { far } = string(", "  // A coach is drawn folded"), new_kite), (cut(S, "    return Array.from({ length: t?.drawn ?? 0 }", "  // A round seal on the paper"), new_train),
 (cut(S, "  // A kite nobody holds any more", "  // Clouds gather while this Mac"), new_leave), (cut(S, "  // Threads left alone for more than a day have flown", "  render(cx) {"), new_tomb),
 (cut(S, "      .children(flying.map((k) => {\n        const near = space ? space", "      .children(this.once.items.filter((one) => one.points).map((one) => this.trail"), ""),
 ("s = 0.18 * (k.k / 0.42)", "s = 0.26 * (k.k / 0.52)"), ("tie = [82 * k.k, 72 * k.k]", "tie = [115 * k.k, 115 * k.k]"),
 ("const SEAL = { flute: [44, -34], diamond: [25, -35], carp: [6, -36], butterfly: [47, -35], swallow: [42, -33], star: [33, -33] };", '''const SEAL = { stand: [42, -56], lean: [62, -30] };
const ANGLE = { flat: 0, stand: 90, plant: 90, lean: 128 }, STEPS = [18, 36, 54, 72, 109], STEP = 55; // how far each pose is turned, the steps between that are drawn, and ms for each
const HOME = 820; // ms for a sword to fly back to the hand
const TOMB = { w: 168, h: 84, at: '''+tomb+''' };'''),
 ("const [x, y] = SEAL[k.shape];", "const [x, y] = SEAL[k.pose] ?? SEAL.stand;"), ("left((82 + x) * k.k - size / 2).top((72 + y) * k.k - size / 2)", "left((115 + x) * k.k - size / 2).top((115 + y) * k.k - size / 2)"),
 ("export class Sky {", '''/** A white blade is lost in a bright sky, so there a line of ink lies under it. */
const ink = (look, pose, shape) => (look === "light" ? [image(art(`vien-${pose}-${shape}`)).absolute().left(0).top(0).size_full()] : []);
/** Show `child` from `from` ms until `until` ms, without a fade: one step of a turn. */
const blink = (id, going, from, until, child) => div().id(`${id}-in`).absolute().left(0).top(0).size_full().opacity(going ? 1 : 0).transition("opacity", { duration: 14, delay: from })
  .child(div().id(`${id}-out`).absolute().left(0).top(0).size_full().opacity(going ? 0 : 1).transition("opacity", { duration: 14, delay: until }).child(child));

export class Sky {'''),
 ("{ left: HAND.x - 12, top: HAND.y - 8, w: 23, h: 15 }", "{ left: HAND.x - 14, top: HAND.y - 14, w: 28, h: 28 }"),
 ("    const { ink } = this.tint;\n    const full = near ? 0.95 : k.line;\n", ""), ("const loud = near || row.state === \"asks\" || row.state === \"blocked\";\n", "\n"),
 ("this.seen = null; // each thread's state at the last look", "this.seen = null; // each thread's state at the last look\n    this.poses = new Map(); // and how each sword held itself"),
 ("if (!real.length || !informed() || checking()) return; // no threads at all is Herdr still connecting", "if ((!real.length && this.seen?.size !== 1) || !informed() || checking()) return; // no threads at all is Herdr still connecting, unless the last one just ended"),
 ("      if (!k || !this.aloft.has(id) || this.held.has(id)) continue;\n      if (what === \"closed\" || what === \"parked\") { this.once.add(cx, { what, k }, LEAVE); continue; }",
  "      if (!k || !this.aloft.has(id)) continue;\n      if (what === \"closed\" || what === \"parked\") {\n        this.held.delete(id);\n        this.once.items = this.once.items.filter((one) => one.id !== id);\n        this.once.add(cx, { what, k }, what === \"parked\" ? LEAVE : HOME + 800);\n        continue;\n      }\n      if (this.held.has(id)) continue;"),
 (".children(this.once.items.map((one) => (one.points ? this.news(look, one) : this.leave(look, one))))", ".children(this.once.items.filter((one) => one.what !== \"turn\").map((one) => (one.points ? this.news(look, one) : this.leave(look, one))))"),
 ("    for (const k of flying) this.couple(cx, k.row);", "    this.swing(cx, flying);\n    for (const k of flying) this.couple(cx, k.pose === \"flat\" ? k.row : { ...k.row, crew: [] });"),
 ("    const { ink } = this.tint;\n    return div().id(\"sky\")", "    return div().id(\"sky\")"),
 ("this.width - (parked ? 128 : 0)", "this.width - (parked ? 150 : 0)"), ("this.egrets(t, parked, look, windy)", "this.tomb(t, parked, look)"),
 ("Math.min(BAND - h - 4, k.y + 62 * k.k)", "Math.min(BAND - h - 4, k.y + (k.pose === \"flat\" ? 44 : 92) * k.k)"),
 ("      .child(div().id(\"disc\")", "      .children(this.names(t, flying, over))\n      .child(div().id(\"disc\")"),
)
patch("recent.js", (".left(x - 82 * k).top(y - 72 * k).w(230 * k).h(150 * k)", ".left(x - 115 * k).top(y - 115 * k).w(230 * k).h(230 * k)"), (".left(82 * k - 56).top(72 * k - 56)", ".left(115 * k - 56).top(115 * k - 56)"))
open(f"{dst}/icons/kite-new.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path stroke-dasharray="2.6 2.6" d="M8.5 13 18.500 3 21 3 21 5.500 11 15.500"/><path d="M5.800 11.800 12.200 18.200M8.200 15.800 4 20"/></svg>')
