// The foot: what is left of an agent's quota and of this Mac, on a card over the lotus pond.
// Every gauge is grey while all is well, so a color there means something.

import { Background, PathBuilder, div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { checking, run, theme, window } from "herdr";
import { whose } from "./agents.js";
import { installed } from "./launch.js";
import { POND, Pond } from "./pond.js";
import { follow, front, gauged, python, quota, weather } from "./store.js";
import { pace } from "./threads.js";
import { gauges, rate, traffic } from "./vitals.js";
import { EDGE, GUTTER, TITLE, alpha, badge, icon, painted, paper, shortcut, touched, zoom } from "./ui.js";

const EVERY = 5000; // while the window shows
const WHO = 30000, STORM = 10000; // how often to ask which programs use the most, and while it storms
const STALE = 45 * 60000;
const SIZE = 34, WIDE = 3; // a ring and its stroke
const SHORE = 300; // the width the pond needs to end by itself
const unread = (...names) => names.map((name, i) => ({ id: `unread-${i}${name}`, name, percent: null, level: 0, tip: "Reading" })); // their places, so nothing jumps when they come

const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const when = (ms) => { const d = new Date(ms); return `${DAYS[d.getDay()]} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
const called = (m) => (m.label === "wk" ? "Week" : m.label);

/** The quota as gauges: amber once it goes faster than its window passes. Where several agents are installed, each gauge says whose it is. */
function plan(usage, now, agent) {
  if (usage === undefined) return unread("", "");
  const all = usage?.meters ?? [];
  const old = Boolean(usage) && now - usage.at > STALE;
  return all.slice(0, 2).map((m, i) => {
    const even = pace(m, now);
    const more = i === 1 ? all.slice(2).map((x) => `${called(x)}: ${x.percent}%`) : [];
    return {
      id: `quota-${m.label}`, agent, name: called(m), percent: m.percent, even, old, level: m.percent >= 90 ? 2 : even !== null && m.percent / 100 > even + 0.05 ? 1 : 0,
      tip: [agent?.name, `${called(m)}: ${m.percent}% used`, even === null ? null : `${Math.round(even * 100)}% of the window has passed`, m.resets ? `resets ${when(m.resets)}` : null, ...more, old ? `as of ${when(usage.at)}` : null].filter(Boolean).join(" · "),
    };
  });
}

// Part of a ring from the top, clockwise, with round ends.
function arc(share, color) {
  const c = SIZE / 2, r = (SIZE - WIDE) / 2;
  const a = Math.max(0.001, Math.min(0.9999, share)) * 2 * Math.PI;
  const x = c + r * Math.sin(a), y = c - r * Math.cos(a);
  const cap = (x, y) => div().absolute().left(x - WIDE / 2).top(y - WIDE / 2).size(WIDE).rounded_full().bg(color);
  const p = PathBuilder.stroke(WIDE);
  p.move_to(c, c - r);
  p.arc_to(r, r, 0, a > Math.PI, true, x, y);
  return div().absolute().left(0).top(0).size_full().child(globalThis.window.paint_path(p.build(), color).absolute().left(0).top(0).size_full()).child(cap(c, c - r)).child(cap(x, y));
}

export class Foot {
  constructor(cx) {
    this.last = null; // the latest reading
    this.pair = [null, null]; // the two the numbers come from
    this.top = null; // the programs behind the numbers
    this.asked = 0;
    this.busy = false;
    this.width = 320;
    this.whose = null; // the agent whose quota shows
    this.pond = new Pond();
    if (checking()) return;
    follow(cx);
    const again = (cx) => { if (window()?.visible && !this.busy) cx.spawn((cx) => this.read(cx)); };
    cx.timer.after(50, again);
    cx.timer.after(1500, again);
    cx.timer.every(EVERY, again);
  }

  async read(cx) {
    this.busy = true;
    try {
      const who = Date.now() - this.asked > (weather() ? STORM : WHO);
      if (who) this.asked = Date.now();
      const now = JSON.parse(await python("vitals.py", who ? ["top"] : []));
      if (who) this.top = now.top ?? null;
      const near = this.last && now.at - this.last.at < 4 * EVERY;
      if (near) this.pair = [this.last, now];
      else cx.timer.after(1500, (cx) => { if (!this.busy) cx.spawn((cx) => this.read(cx)); }); // after a pause two fresh ones are needed
      this.last = now;
      if (near) gauged(gauges(...this.pair), this.top);
    } catch {
      this.last = null;
      this.pair = [null, null]; // empty rings say it
    } finally {
      this.busy = false;
    }
    cx.notify();
  }

  gauge(t, { id, name, percent, level, tip, even = null, old = false, agent = null }) {
    const color = old ? t.dim : [t.muted, t.blocked, t.ansi1][level]; // an old number warns of nothing
    return v_flex().id(`gauge-${id}`).w(48).gap(3).items_center().tooltip(tip)
      .child(div().relative().size(SIZE)
        .child(div().absolute().left(0).top(0).size(SIZE).rounded_full().border(WIDE).border_color(t.border))
        // How much of the window has passed lies under what is used: longer means it will last.
        .when(even !== null, (el) => el.child(arc(even, t.input)))
        .when(percent !== null, (el) => el.child(arc(percent / 100, color)))
        .child(h_flex().absolute().left(0).top(0).size_full().items_center().justify_center().text_size(11).font_family(TITLE).text_color(old || level ? color : t.foreground).child(percent === null ? "" : String(percent))))
      .child(h_flex().gap(3).items_center().text_size(10.5).line_height("13px").text_color(t.dim).when(Boolean(agent), (el) => el.child(badge(t, agent, 10))).child(name));
  }

  // The network on one line: what comes in, what goes out, and the VPN.
  network(t) {
    const net = this.pair[1]?.network;
    const flow = net ? traffic(...this.pair) : null;
    const way = (name, bytes, tip) => h_flex().id(`net-${name}`).w(70).flex_none().gap(4).items_center().tooltip(tip).child(icon(name, 11).text_color(t.dim)).child(flow ? rate(bytes) : "");
    return h_flex().h(22).pl(6).items_center().text_size(11).text_color(t.muted)
      .child(way("arrow-down", flow?.down, "Coming in over the network")).child(way("arrow-up", flow?.up, "Going out over the network"))
      .child(div().flex_1())
      .when(Boolean(net), (el) => el.child(h_flex().id("net-vpn").flex_none().gap(4).items_center().text_color(!net.online ? t.blocked : net.vpn ? t.muted : t.dim)
        .tooltip(!net.online ? "This Mac has no network address" : net.vpn ? "A VPN is connected" : "No VPN is connected")
        .child(icon(net.vpn ? "lock" : "lock-open", 11)).child(!net.online ? "Offline" : net.vpn ? "VPN" : "VPN off")))
      .child(h_flex().id("side-settings").size(22).ml(6).rounded(7).flex_none().items_center().justify_center().cursor_pointer().text_color(t.dim)
        .hover((s) => s.bg(touched(t)).text_color(t.foreground)).tooltip(`Settings${shortcut("app.settings")}`).on_click(() => run("app.settings")).child(icon("settings", 13)));
  }

  render(cx) {
    const t = theme();
    const all = quota();
    this.whose = whose(all, front(), this.whose);
    const spent = plan(all && (all[this.whose] ?? null), Date.now(), installed().length > 1 ? installed().find((a) => a.key === this.whose) : null);
    const mac = this.pair[1] ? gauges(...this.pair, this.top) : unread("CPU", "Memory", "Disk");
    return div().id("foot").relative().size_full().overflow_hidden()
      .on_size_change((size, cx) => { this.width = size.width / zoom(); cx.notify(); })
      // The pond is the floor of the window as the sky is its ceiling: whole, with nothing over it.
      .when(painted(), (el) => el.child(this.pond.element(cx)))
      // In a narrow sidebar the water would stop at a hard edge.
      .when(painted() && this.width < SHORE, (el) => el.child(globalThis.window.paint_path(PathBuilder.fill().add_polygon([[0, 0], [60, 0], [60, POND], [0, POND]], true).build(), Background.linear_gradient(90, alpha(t.chrome, 0), t.chrome)).absolute().right(0).bottom(0).w(60).h(POND)))
      .child(v_flex().absolute().left(EDGE).right(GUTTER).top(6).pt(9).px(6).pb(4).gap(5).rounded(12).bg(paper(t))
        .child(h_flex().items_center().justify_between()
          .children(spent.map((g) => this.gauge(t, g)))
          .when(spent.length > 0, (el) => el.child(div().w(1).h(30).mb(12).flex_none().bg(t.border)))
          .children(mac.map((g) => this.gauge(t, g))))
        .child(this.network(t)));
  }
}
