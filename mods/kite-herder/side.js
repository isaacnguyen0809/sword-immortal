// The sidebar: how much waits for you, then every space as a card with its threads.
// A state has one sign and one column, a space has its own kite, and nothing moves under the pointer.

import { Background, PathBuilder, div } from "gpui-kit";
import { ScrollHandle, h_flex, v_flex } from "gpui-base";
import { checking, layoutOptions, openOverlay, panes, run, setAgentOrder, settings, spaces, theme, window } from "herdr";
import { own } from "./id.js";
import { BAND } from "./kites.js";
import { mixed } from "./agents.js";
import { beginner, newSpace, openLauncher } from "./launch.js";
import { rest, unrest } from "./look.js";
import { Once } from "./motion.js";
import { folding, gapAt, landing } from "./order.js";
import { happened, states, toneOf } from "./signals.js";
import { age, apart, arrange, bySpace, fit, heavy, hold, nextUp, tally, tokens, whole } from "./threads.js";
import { announce, awake, clear, facts, failure, informed, pointer, rows } from "./store.js";
import { DISPLAY, EDGE, GUTTER, MONO, TITLE, alpha, badge, button, chosen, go, icon, keyFor, mark, painted, paper, picture, recall, remember, shortcut, showSidebar, spaceKite, touched, zoom } from "./ui.js";

const REST = 2500; // the list re-sorts once the pointer has rested this long
const GAP = 8; // between two cards
const END = 14; // under the last thing in the list, so that it clears the soft edge
const LEAD = 24; // the column of signs: as wide as a space's kite, so names and titles share an edge
const LIFT = 4; // px a press travels before it is a drag
const OUT = 24; // px beside the sidebar where a drag still counts
const BIG = ["asks", "blocked", "finished"]; // rows that say what they want
const FEW = 6; // with more of those than this, each says it on one line
const WASH = 2600; // ms the color of an answer stays on its row

const actions = (t) => h_flex().gap(2).flex_none().items_center()
  .child(button(t, "side-new", "plus", `New workspace or session${shortcut(own("launch"))}`, openLauncher))
  .child(button(t, "side-hide", "sidebar", `Hide the sidebar${shortcut("layout.toggle:sidebar")}`, () => showSidebar(false)));

/** The strip beside the window buttons, for when no sky is over the window. */
export class Top {
  render() { return h_flex().size_full().px(8).items_center().justify_end().child(actions(theme())); }
}

const stop = (_e, cx) => cx.stop_propagation();

// A control inside a row: its sign is small, the place to hit it is not.
const small = (t, id, name, tip, act, size = 24) => h_flex().id(id).size(size).rounded(7).flex_none().items_center().justify_center().cursor_pointer().text_color(t.dim)
  .hover((s) => s.bg(touched(t)).text_color(t.foreground)).tooltip(tip)
  .on_mouse_down("left", stop).on_click((_e, cx) => { cx.stop_propagation(); act(cx); }).child(icon(name, size > 22 ? 15 : 13));

const fold = (id, open, all) => remember("folded", folding(spaces(), recall("folded", []), id, open, all));

export class List {
  constructor(cx) {
    this.scroll = ScrollHandle.new();
    this.width = 320;
    this.held = null;
    this.moved = 0;
    this.drag = null; // the space whose name is pressed: { id, from, grab, x, y, lifted, out, gap, edge, item }
    this.dragged = false; // the last press became a drag, so its release is no click
    this.more = {}; // what tells spaces of one name apart
    this.seen = null; // each thread's state at the last look
    this.washes = new Once();
    if (checking()) return;
    cx.timer.every(500, (cx) => {
      if (this.held && Date.now() - this.moved > REST) { this.held = null; cx.notify(); }
    });
    cx.timer.every(30000, (cx) => { if (window()?.visible) cx.notify(); });
  }

  // A row whose turn just ended takes on the color of the answer for a moment.
  notice(cx, all) {
    if (!all.length || !informed() || checking()) return;
    const before = this.seen;
    this.seen = states(all);
    if (layoutOptions().wind === false || !awake()) return;
    for (const { id, what } of happened(before, all)) if (what === "answered") this.washes.add(cx, { id, tone: toneOf(this.seen.get(id)) }, WASH);
  }

  wash(t, one) {
    const color = { amber: t.blocked, jade: t.done, gold: t.accent }[one.tone];
    return div().id(one.key).absolute().left(0).top(0).size_full().rounded(9).bg(alpha(color, 0.3)).opacity(one.going ? 0 : 1).transition("opacity", { duration: WASH - 300, delay: 200, easing: "ease-in" });
  }

  // ---- dragging a space -------------------------------------------------

  press(id, e, cx) {
    this.dragged = false;
    this.drag = { id, from: e.position, grab: { x: (e.local_position?.x ?? 40) / zoom(), y: (e.local_position?.y ?? 18) / zoom() }, x: 0, y: 0, lifted: false, out: false, gap: null, edge: 0, item: null };
    cx.notify();
  }

  carry(e, cx) {
    const d = this.drag;
    if (!d) return;
    // Let go outside the window, where no release is reported.
    if (e.pressed_button !== "left") { this.drag = null; cx.notify(); return; }
    const { x, y } = e.local_position;
    d.x = x / zoom();
    d.y = y / zoom();
    // Over the sky or the pond is past an end of the list, beside the sidebar is nowhere.
    if (y < 0) d.gap = 0;
    if (y > e.bounds.height) d.gap = spaces().length;
    d.out = x < -OUT * zoom() || x > e.bounds.width + OUT * zoom();
    if (!d.lifted) {
      if (Math.hypot(e.position.x - d.from.x, e.position.y - d.from.y) < LIFT * zoom()) return;
      d.lifted = this.dragged = true;
      pointer.space = null;
      unrest();
      this.creep(cx);
    }
    cx.notify();
  }

  // Near an end of the list a drag scrolls it.
  creep(cx) {
    cx.timer.after(110, (cx) => {
      const d = this.drag;
      if (!d?.lifted) return;
      if (d.edge && d.item !== null) { d.item = Math.max(0, Math.min(this.count - 1, d.item + d.edge)); this.scroll.scroll_to_item(d.item); cx.notify(); }
      this.creep(cx);
    });
  }

  aim(place, e, item) {
    const d = this.drag;
    if (!d) return;
    d.item = item;
    d.gap = gapAt(spaces().findIndex((s) => s.id === d.id), { ...place, part: e.local_position.y / Math.max(1, e.bounds.height) });
  }

  /** Where the space in hand would go now, or null when it would go back. */
  target() {
    const d = this.drag;
    return d?.lifted && !d.out ? landing(spaces(), d.id, d.gap) : null;
  }

  drop(cx) {
    const to = this.target();
    if (to) run("space.move", { id: this.drag.id, index: to.index });
    this.drag = null;
    cx.notify();
  }

  // Where it would land: a line between two cards.
  line(t, top) {
    return div().absolute().left(3).right(3).top(top).h(2).rounded(1).bg(t.accent)
      .child(div().absolute().left(-4).top(-3).size(8).rounded_full().border(2).border_color(t.accent).bg(t.chrome));
  }

  // The space in hand, held where it was picked up.
  hand(t, to) {
    const d = this.drag, all = spaces();
    const s = all.find((x) => x.id === d.id);
    if (!s) return div();
    const wide = Math.min(250, this.width - EDGE - GUTTER - 20);
    const next = to && all[to.gap], last = to && all[to.gap - 1];
    const left = Math.max(4, Math.min(this.width - wide - GUTTER, d.x - Math.min(d.grab.x, wide - 16)));
    return h_flex().absolute().left(left).top(d.y - d.grab.y).w(wide).h(36).px(12).gap(8).items_center().rounded(11)
      .bg(alpha(t.popover, 0.94)).border(1).border_color(t.input).shadow_lg()
      .child(spaceKite(s.id, LEAD))
      .child(this.name(t, s))
      .child(div().flex_1())
      .when(Boolean(to), (el) => el.child(div().flex_none().max_w(110).truncate().text_size(11.5).text_color(t.muted).child(last ? `below ${whole(last.name, this.more[last.id])}` : `above ${whole(next.name, this.more[next.id])}`)));
  }

  // ---- the cards --------------------------------------------------------

  // One row of a card. The list's children stay flat, so that it can scroll to a single row.
  slice(t, id, { index, slice, slices }, item, to, child) {
    const first = slice === 0, last = slice === slices - 1;
    const lifted = this.drag?.lifted;
    return div().id(id).relative().w_full().flex_none().when(first && index > 0, (el) => el.mt(GAP))
      // It reaches a little under the next one, or the window's color shows through between them.
      .child(div().absolute().left(0).right(0).top(0).bottom(last ? 0 : -1).bg(paper(t)).when(first, (el) => el.rounded_t(12)).when(last, (el) => el.rounded_b(12)))
      .child(div().relative().w_full().when(slices > 1, (el) => el.px(4).when(first, (el) => el.pt(4).pb(3)).when(last, (el) => el.pb(4))).when(lifted && index === to?.from, (el) => el.opacity(0.35)).child(child))
      .when(Boolean(this.drag), (el) => el.on_mouse_move((e) => this.aim({ index, slice, slices }, e, item)))
      .when(first && lifted && to?.gap === index, (el) => el.child(this.line(t, index ? -GAP / 2 - 1 : -5)));
  }

  row(t, r, now, roomy, bySpace) {
    const big = BIG.includes(r.state);
    const quiet = !big && r.state !== "working" && r.state !== "background";
    const old = r.state === "parked";
    const lifted = this.drag?.lifted;
    const over = pointer.row === r.id && !lifted;
    // Two lines of it at most: the rest is a rest of the pointer away.
    const across = Math.max(18, Math.floor((this.width - EDGE - GUTTER - LEAD - 32) / 5.9));
    const text = quiet ? "" : big && roomy ? fit(r.text ?? "", across * 2 - 3) : (r.text ?? "").slice(0, 300);
    const time = r.since ? age(now - r.since) : "";
    const meta = quiet ? null : this.meta(t, r, bySpace);
    return h_flex().id(`row-${r.id}`).relative().w_full().px(8).pt(5).pb(quiet ? 5 : 7).gap(8).items_start().rounded(9)
      .children(this.washes.items.filter((one) => one.id === r.id).map((one) => this.wash(t, one)))
      .when(!lifted, (el) => el.cursor_pointer())
      .when(r.focused, (el) => el.bg(chosen(t)))
      .when(!r.focused && !lifted, (el) => el.hover((s) => s.bg(touched(t))))
      .on_hover((over, cx) => { if (!over || !this.drag?.lifted) rest(cx, r, over, () => ({ x: (this.width + 12) * zoom(), y: (painted() ? BAND + 6 : 52) * zoom() })); })
      .on_click(() => { unrest(); go(r); })
      .on_mouse_down("right", (_e, cx) => {
        cx.stop_propagation();
        unrest();
        openOverlay({ mod: "menu", kind: "popup", width: 200, props: { tab: "tab", target: { id: r.tab, space: r.space } } });
      })
      .child(h_flex().w(LEAD).h(18).flex_none().items_center().justify_center()
        .when(!bySpace, (el) => el.child(div().opacity(old ? 0.6 : 1).child(spaceKite(r.space, 20))))
        .when(bySpace && r.state !== "idle" && !old, (el) => el.child(mark(t, r, paper(t)))))
      .child(v_flex().flex_1().min_w(0).gap(2)
        .child(h_flex().h(18).gap(8).items_center()
          .child(div().flex_1().min_w(0).truncate().text_size(13)
            .text_color(old && !r.focused ? t.dim : t.foreground)
            .when(big || r.focused, (el) => el.font_family(TITLE))
            .child(r.title))
          // Under the pointer the time gives way to a button, and on a thread that asks the sign does to a second one, so that nothing jumps.
          .when(this.mixed && r.state !== "shell" && !(over && r.state === "asks"), (el) => el.child(div().id(`agent-${r.id}`).flex_none().opacity(old ? 0.5 : 0.85).tooltip(r.program.name).child(badge(t, r.program, 12))))
          .child(h_flex().min_w(over ? 30 : 26).h(18).flex_none().justify_end().items_center().text_size(11).text_color(t.dim)
            .when(over, (el) => el.mr(-4)
              .when(r.state === "asks", (el) => el.child(small(t, `clear-${r.id}`, "check", "Clear until it answers again", (cx) => { this.held = null; clear(r); cx.notify(); }, 22)))
              .child(small(t, `close-${r.id}`, "x", "Close", () => { unrest(); run("tab.close", { id: r.tab }); }, 22)))
            .when(!over, (el) => el.child(time))))
        .when(Boolean(text), (el) => el.child(div().w_full().text_size(12).line_height("17px").text_color(big ? t.muted : t.dim)
          .when(!big || !roomy, (el) => el.truncate()).when(big && roomy, (el) => el.max_h(34).overflow_hidden().whitespace_normal())
          .child(text)))
        .children(meta ? [meta] : [])
        .children(r.helpers.map((h) => h_flex().id(`helper-${h.id}`).h(20).gap(5).items_center().rounded(5).text_size(11.5).text_color(t.dim)
          .hover((s) => s.text_color(t.foreground))
          .on_mouse_down("left", stop)
          .on_click((_e, cx) => { cx.stop_propagation(); run("terminal.peek", { terminal: h.id }); })
          .child(mark(t, { state: h.status === "working" ? "working" : h.status === "blocked" ? "blocked" : "idle" }, paper(t)))
          .child(div().flex_1().min_w(0).truncate().child(h.msg ? `${h.name}: ${h.msg}` : h.name)))));
  }

  // What a row links to, and its context once that is long. The rest is in the quick look.
  meta(t, r, bySpace) {
    const long = heavy(r);
    if (bySpace && !r.links.length && !long && !r.crew.length) return null;
    return h_flex().h(17).gap(8).items_center().text_size(11.5).text_color(t.dim).overflow_hidden()
      .when(!bySpace, (el) => el.child(div().min_w(0).truncate().child(r.spaceName ?? "")))
      .when(r.crew.length > 0, (el) => el.child(div().id(`crew-${r.id}`).flex_none().tooltip(r.crew.map((c) => c.name).join(" · ")).child(`${r.crew.length} ${r.crew.length === 1 ? "sub-agent" : "sub-agents"}`)))
      .children(r.links.map((l) => div().id(`mr-${r.id}-${l.label}`).flex_none().font_family(MONO).text_size(10.5).text_color(t.accent).cursor_pointer()
        .hover((s) => s.text_color(t.foreground)).tooltip(l.url)
        .on_mouse_down("left", stop)
        .on_click((_e, cx) => { cx.stop_propagation(); cx.open_url(l.url); }).child(l.label)))
      .when(long, (el) => el.child(div().id(`ctx-${r.id}`).flex_none().text_color(t.muted).tooltip("A long context: about where you usually compact").child(`${tokens(r.context)} context`)));
  }

  headline(t, all) {
    const n = tally(all);
    const waiting = n.needs || n.finished;
    const say = n.needs ? [n.needs, n.needs === 1 ? "needs you" : "need you", t.blocked] : n.finished ? [n.finished, "finished", t.done] : [null, "Nothing waiting"];
    const others = [n.needs && n.finished ? `${n.finished} finished` : null, n.working ? `${n.working} working` : null, n.background ? `${n.background} in background` : null].filter(Boolean);
    return v_flex().pl(EDGE + 2).pr(GUTTER).pt(painted() ? 4 : 0).flex_none()
      .child(h_flex().h(34).gap(8).items_center()
        .child(h_flex().id("headline").min_w(0).h(34).gap(8).items_center().font_family(DISPLAY).text_size(26).text_color(t.foreground)
          .when(Boolean(waiting), (el) => el.cursor_pointer().hover((s) => s.opacity(0.78)).tooltip(`Go to the next one${shortcut(own("next"))}`)
            .on_click(() => { const next = nextUp(rows()); if (next) go(next); })
            .child(div().text_color(say[2]).child(String(say[0]))))
          .child(div().min_w(0).truncate().child(say[1])))
        .child(div().flex_1())
        .when(painted(), (el) => el.child(actions(t))))
      .child(div().h(18).pl(1).text_size(12).text_color(t.muted).child(others.join(", ")));
  }

  // The top row of a card. A folded one is all there is of it, so it fills the card; what is on it stays put either way.
  header(id, folded, children) {
    return h_flex().id(id).w_full().when(folded, (el) => el.px(4).rounded(12)).when(!folded, (el) => el.rounded(9))
      .child(h_flex().w_full().h(folded ? 36 : 28).pl(8).pr(4).gap(8).items_center().children(children));
  }

  name(t, s) {
    const more = this.more[s.id];
    return h_flex().min_w(0).gap(6).items_end()
      .child(div().min_w(0).truncate().text_size(14.5).font_family(TITLE).text_color(t.foreground).child(s.name))
      .when(Boolean(more), (el) => el.child(div().min_w(0).mb(1).truncate().text_size(12).text_color(t.muted).child(more))); // up a point: onto the same baseline
  }

  // A space: its kite and name, and what it holds while it is folded.
  space(t, g, open) {
    const s = g.space;
    const all = [...g.rows, ...g.parked];
    const n = tally(all);
    const lifted = this.drag?.lifted;
    const here = !open && all.some((r) => r.focused); // open, the thread's own row says so
    const key = s.index <= 9 ? keyFor(`space.select:${s.index}`) : "";
    const fresh = all.some((r) => r.state === "blocked" || (r.state === "asks" && r.unseen));
    const inside = [["asks", n.needs, fresh], ["finished", n.finished, true], ["working", n.working + n.background, true]].filter(([, count]) => count);
    const next = open ? beginner(s, all) : null;
    const number = (count, color) => div().flex_none().text_size(12).text_color(color).child(String(count));
    return this.header(`space-${s.id}`, !open, [
      h_flex().id(`space-name-${s.id}`).flex_1().min_w(0).h_full().gap(8).items_center()
        .when(!lifted, (el) => el.tooltip(`${key ? `${key} goes here · ` : ""}drag to move · ⌥-click ${open ? "folds" : "opens"} all`))
        .child(spaceKite(s.id, LEAD))
        .child(this.name(t, s)),
      open ? small(t, `space-new-${s.id}`, "plus", `New ${next.name} session in ${whole(s.name, this.more[s.id])}`, next.begin)
        : h_flex().gap(9).flex_none().items_center().pr(2)
          .children(inside.map(([state, count, unseen]) => h_flex().gap(3).items_center().child(mark(t, { state, unseen }, paper(t))).when(count > 1, (el) => el.child(number(count, t.muted)))))
          .when(inside.length === 0, (el) => el.child(number(all.length, t.dim))),
      this.chevron(t, open),
    ])
      .when(!lifted, (el) => el.cursor_pointer())
      .when(here, (el) => el.bg(chosen(t))).when(!here && !lifted, (el) => el.hover((s) => s.bg(touched(t))))
      .on_hover((over) => {
        if (over && !this.drag?.lifted) pointer.space = s.id;
        else if (pointer.space === s.id) pointer.space = null;
        announce();
      })
      .on_mouse_down("left", (e, cx) => this.press(s.id, e, cx))
      .on_click((e) => { if (!this.dragged) fold(s.id, open, e.modifiers?.alt); })
      // Herdr's own menu for a space: name, worktrees, color, close.
      .on_mouse_down("right", (_e, cx) => { cx.stop_propagation(); openOverlay({ mod: "sheet-side", kind: "popup", width: 216, height: 260, props: { menu: "space", space: s.id } }); });
  }

  // Under the last card the next one waits: a kite with no paper on it yet.
  blank(t) {
    const key = keyFor(own("workspace")), here = keyFor("space.new");
    return h_flex().id("space-blank").w_full().h(36).px(12).gap(8).flex_none().items_center().rounded(12).text_color(t.muted)
      .when(!this.drag?.lifted, (el) => el.cursor_pointer().hover((s) => s.bg(touched(t)).text_color(t.foreground))
        .tooltip(`Choose its folder${key && ` (${key})`}${here && ` · ${here} takes the one you are in`}`)
        .on_click(() => newSpace()))
      .child(icon("kite-new", LEAD))
      .child(div().min_w(0).truncate().text_size(13).font_family(TITLE).child("New workspace"));
  }

  chevron(t, open) { return h_flex().size(24).flex_none().items_center().justify_center().text_color(t.dim).child(icon(open ? "chevron-down" : "chevron-right", 15)); }

  spaceItems(t, all, now, roomy, put) {
    const folded = recall("folded", []);
    const groups = bySpace(all, spaces());
    this.more = apart(spaces(), panes());
    const d = this.drag;
    const from = d ? groups.findIndex((g) => g.id === d.id) : -1;
    const to = d?.lifted ? { from, gap: null, ...this.target() } : undefined;
    groups.forEach((g, index) => {
      const open = !folded.includes(g.id);
      const threads = [...g.rows, ...g.parked];
      const slices = 1 + (open ? threads.length : 0);
      put((item) => this.slice(t, `card-${g.id}`, { index, slice: 0, slices }, item, to, this.space(t, g, open)), !open && threads.some((r) => r.focused));
      if (open) threads.forEach((r, i) => put((item) => this.slice(t, `part-${r.id}`, { index, slice: i + 1, slices }, item, to, this.row(t, r, now, roomy, true)), r.focused));
    });
    // For a drag, all that is left under the last card means "at the end".
    put(() => div().id("list-end").relative().w_full().flex_1().min_h(GAP + 36 + END).pt(GAP).pb(END)
      .when(Boolean(d), (el) => el.on_mouse_move(() => { if (this.drag) this.drag.gap = spaces().length; }))
      .when(to?.gap === groups.length, (el) => el.child(this.line(t, GAP / 2 - 1)))
      .child(this.blank(t)));
    this.groups = null; // Herdr's order holds still by itself
    return groups.flatMap((g) => [...g.rows, ...g.parked]);
  }

  stateItems(t, all, now, roomy, put) {
    const parked = recall("parked", false);
    const groups = arrange(all, this.held);
    const sign = { needs: "asks", finished: "finished", working: "background", recent: "idle" };
    groups.forEach((g, index) => {
      const folds = g.id === "parked";
      const open = !folds || parked;
      const threads = open ? g.rows : [];
      const slices = 1 + threads.length;
      const here = !open && g.rows.some((r) => r.focused);
      const head = this.header(`head-${g.id}`, slices === 1, [
        h_flex().w(LEAD).flex_none().items_center().justify_center()
          .child(folds ? picture(`egret-a-${settings().dark ? "dark" : "light"}`, 22, 14) : mark(t, { state: sign[g.id], unseen: true }, paper(t))),
        div().flex_1().min_w(0).truncate().text_size(14.5).font_family(TITLE).text_color(t.foreground).child(g.label),
        div().flex_none().pr(folds ? 0 : 4).text_size(12).text_color(t.dim).child(String(g.rows.length)),
        ...(folds ? [this.chevron(t, open)] : []),
      ]).when(here, (el) => el.bg(chosen(t))).when(folds, (el) => el.cursor_pointer().when(!here, (el) => el.hover((s) => s.bg(touched(t)))).on_click(() => remember("parked", !parked)));
      put((item) => this.slice(t, `group-${g.id}`, { index, slice: 0, slices }, item, undefined, head), here);
      threads.forEach((r, i) => put((item) => this.slice(t, `part-${r.id}`, { index, slice: i + 1, slices }, item, undefined, this.row(t, r, now, roomy, false)), r.focused));
    });
    put(() => div().w_full().flex_none().pt(GAP).pb(END).child(this.blank(t)));
    this.groups = groups;
    return groups.flatMap((g) => g.rows);
  }

  // Scroll to a row, and to its neighbours: at an end of the list it would lie under the soft edge.
  show(cx, at) {
    this.scroll.scroll_to_item(Math.min(this.count - 1, at + 1));
    cx.timer.after(40, (cx) => { this.scroll.scroll_to_item(Math.max(0, at - 1)); cx.notify(); });
  }

  render(cx) {
    const t = theme();
    const all = rows();
    this.notice(cx, all);
    this.mixed = mixed(all);
    const error = failure();
    const roomy = all.filter((r) => BIG.includes(r.state)).length <= FEW;
    const items = [div().h(8).flex_none()]; // room above the first card that scrolls with it: the soft edge lies over what is at the top
    let at = -1;
    const put = (draw, here = false) => { if (here) at = items.length; items.push(draw(items.length)); };
    const byState = layoutOptions().group === "state";
    const order = byState ? this.stateItems(t, all, Date.now(), roomy, put) : this.spaceItems(t, all, Date.now(), roomy, put);
    this.count = items.length;
    setAgentOrder(order.map((r) => r.id).filter((id) => !id.startsWith("tab:")));
    // To the thread you went to, and once more when the first reading has filled the rows above it.
    const here = all.find((r) => r.focused)?.id ?? null;
    const read = Object.keys(facts()).length > 0;
    if (here !== this.here || read !== this.read) { this.here = here; this.read = read; if (at >= 0 && !checking()) this.show(cx, at); }

    const lifted = this.drag?.lifted;
    // A soft end where the cards run under the headline or down to the pond.
    const fade = (side, tall) => globalThis.window.paint_path(
      PathBuilder.fill().add_polygon([[0, 0], [this.width, 0], [this.width, tall], [0, tall]], true).build(),
      Background.linear_gradient(180, alpha(t.chrome, side === "top" ? 1 : 0), alpha(t.chrome, side === "top" ? 0 : 1)),
    ).absolute().left(0).w(this.width).h(tall);
    return v_flex().id("side").relative().size_full()
      .on_size_change((size, cx) => { this.width = size.width / zoom(); cx.notify(); })
      .when(Boolean(this.drag), (el) => el.on_window_mouse_move((e, cx) => this.carry(e, cx)).on_mouse_up("left", (_e, cx) => this.drop(cx))
        // Let go outside this part: over the sky or the pond, or beside the sidebar.
        .on_window_mouse_up("left", (e, cx) => { const at = e.local_position, box = e.bounds; if (at && box && (at.x < 0 || at.y < 0 || at.x > box.width || at.y > box.height)) this.drop(cx); }))
      .when(lifted, (el) => el.cursor_grabbing())
      .child(this.headline(t, all).when(Boolean(this.drag), (el) => el.on_mouse_move(() => { if (this.drag) this.drag.gap = 0; })))
      .when(Boolean(error), (el) => el.child(div().id("side-error").pl(EDGE + 3).pr(GUTTER).pt(4).flex_none().truncate().text_size(12).text_color(t.blocked).tooltip(fit(error, 300))
        .child("Session details can't be read")))
      .child(div().relative().flex_1().min_h(0)
        .child(v_flex().id("side-list").size_full().pl(EDGE).pr(GUTTER).overflow_y_scrollbar().mode("hover").track_scroll(this.scroll)
          .on_hover((over, cx) => { if (!over) { this.held = null; cx.notify(); } })
          .on_mouse_move((e) => {
            this.moved = Date.now();
            if (!this.held && this.groups) this.held = hold(this.groups);
            if (this.drag?.lifted) { const y = e.local_position.y / zoom(), tall = e.bounds.height / zoom(); this.drag.edge = y < 34 ? -1 : y > tall - 34 ? 1 : 0; }
          })
          .children(all.length ? items : [])
          .when(all.length === 0, (el) => el.child(v_flex().px(2).pt(8).gap(10).items_start()
            .child(div().text_size(12.5).line_height("18px").text_color(t.muted).whitespace_normal().child("No sessions yet. Pick a folder and an agent starts there."))
            .child(button(t, "side-first", "plus", "Start or resume a session", openLauncher, { label: "Start a session" })))))
        .child(fade("top", 8).top(0)).child(fade("bottom", 16).bottom(0)))
      .when(lifted && !byState, (el) => el.child(this.hand(t, this.target())));
  }
}
