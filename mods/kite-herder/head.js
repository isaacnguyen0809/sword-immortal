// The strip over the terminal: which thread this is, where it works, and what it left uncommitted.
// It always shows, so it also drives the shared reading, the Dock badge, the flutes and the mod's commands.

import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { checking, exec, layoutOptions, nextCommand, notify, panes, playSound, props, run, setBadge, settings, spaces, theme, window } from "herdr";
import { ID, own } from "./id.js";
import { news, nextUp, tally } from "./threads.js";
import { pigment } from "./kites.js";
import { listen } from "./signals.js";
import { newSpace, openLauncher, reread } from "./launch.js";
import { openRecent } from "./recent.js";
import { nudge } from "./order.js";
import { informed, rows, tick, visit } from "./store.js";
import { LIGHTS, MONO, TITLE, button, fitMargin, go, icon, kite, mark, painted, panelShows, shortcut, showSidebar, sidebarShows, spaceKey, togglePanel } from "./ui.js";

const stop = (_e, cx) => cx.stop_propagation();
const BREATH = 850; // ms between two flutes, so that several make a tune

export class Head {
  constructor(cx) {
    this.badge = null;
    this.git = null;
    this.asked = "";
    this.askedAt = 0;
    this.here = null;
    this.heard = null;
    if (checking()) return;
    cx.timer.every(1000, (cx) => {
      tick(cx);
      const n = news(rows());
      const badge = n ? String(n) : null;
      if (badge !== this.badge) { this.badge = badge; setBadge(badge); }
      this.flutes(cx);
      this.changes(cx);
    });
    cx.timer.after(5000, (cx) => cx.spawn(async () => { try { await reread(); } catch { /* the launcher says so when it opens */ } }));
    cx.spawn(async () => {
      for (;;) {
        const command = await nextCommand();
        if (command === "launch") openLauncher();
        else if (command === "workspace") newSpace(); // not awaited: the other commands go on working while its dialog is open
        else if (command === "recent") openRecent();
        else if (command === "files") togglePanel("files");
        else if (command === "space_up" || command === "space_down") {
          const here = spaces().find((s) => s.active);
          const to = here && nudge(spaces(), here.id, command === "space_up" ? -1 : 1);
          if (to) run("space.move", { id: here.id, index: to.index });
        }
        else if (command === "next") {
          const row = nextUp(rows());
          if (row) go(row);
          else notify({ title: "Nothing is waiting for you", timeout: 2500 });
        }
      }
    });
  }

  close() { setBadge(null); }

  // Every kite carries a flute tuned to its space's color. It sounds when the thread begins to need you.
  flutes(cx) {
    if (!informed()) return;
    const { heard, calling } = listen(this.heard, rows(), window()?.active !== false);
    this.heard = heard;
    if (layoutOptions().flutes === false || settings().sounds?.enabled === false) return;
    calling.slice(0, 5).forEach((r, i) => cx.timer.after(1 + i * BREATH, () => playSound(`mods/${ID}/sounds/${pigment(spaceKey(r.space))}.mp3`)));
  }

  // Uncommitted files where the shown thread works: on a switch or a change of state, else twice a minute.
  changes(cx) {
    const row = rows().find((r) => r.focused);
    const machine = spaces().find((s) => s.active)?.machine;
    if (!row?.branch || !row.cwd || machine) { this.git = null; return; }
    const asked = `${row.cwd} ${row.id} ${row.state}`;
    if (asked === this.asked && (!window()?.visible || Date.now() - this.askedAt < 30000)) return;
    if (!asked.startsWith(`${this.asked.split(" ")[0]} `)) this.git = null;
    this.asked = asked;
    this.askedAt = Date.now();
    cx.spawn(async (cx) => {
      let count = null;
      try {
        const r = await exec("git", ["--no-optional-locks", "status", "--porcelain=v1", "--untracked-files=normal"], { cwd: row.cwd, timeout: 5000 });
        if (r.code === 0) count = r.stdout.split("\n").filter(Boolean).length;
      } catch { /* git is missing or slow here: show no count */ }
      if (this.asked !== asked) return;
      this.git = count;
      cx.notify();
    });
  }

  render() {
    const t = theme();
    const all = rows();
    const row = all.find((r) => r.focused) ?? null;
    const n = tally(all);
    const hidden = !sidebarShows();
    const files = panelShows("files"), changes = panelShows("changes");
    fitMargin();
    // Once per switch: a second window writes its own visits into the same list.
    if (row && row.id !== this.here) { this.here = row.id; visit(row); }
    const waiting = n.needs || n.finished;
    const split = row ? panes().filter((p) => p.tab === row.tab).length > 1 : false;
    return h_flex().id("head").size_full().pl(hidden && !painted() && window()?.platform === "macos" && !window()?.fullscreen ? LIGHTS : hidden ? 14 : 6).pr(8).gap(10).items_center()
      .when(hidden, (el) => el
        .child(button(t, "head-side", "sidebar", `Show the sidebar${shortcut("layout.toggle:sidebar")}`, () => showSidebar(true)))
        .when(Boolean(waiting), (el) => el.child(h_flex().id("head-waiting").h(24).px(9).gap(6).rounded(7).flex_none().items_center().cursor_pointer()
          .bg(t.raised).text_size(12).font_family(TITLE).text_color(t.foreground).hover((s) => s.bg(t.hover))
          .tooltip(`Go to the next one${shortcut(own("next"))}`)
          .on_mouse_down("left", stop).on_click(() => { const next = nextUp(rows()); if (next) go(next); })
          .child(div().text_color(n.needs ? t.blocked : t.done).child(String(n.needs || n.finished))).child(n.needs ? (n.needs === 1 ? "needs you" : "need you") : "finished"))))
      .when(Boolean(row), (el) => el
        .child(kite(t, row, 23))
        .child(div().id("head-title").min_w(0).truncate().text_size(13.5).font_family(TITLE).text_color(t.foreground).tooltip("Double-click to rename")
          .on_mouse_down("left", (e, cx) => { if (e.click_count === 2) { cx.stop_propagation(); run("tab.rename", { id: row.tab }); } })
          .child(row.title))
        .child(h_flex().gap(10).min_w(0).flex_shrink(1).items_center().text_size(12).text_color(t.dim)
          .child(div().flex_none().text_color(t.muted).child(row.repo))
          .when(Boolean(row.branch), (el) => el.child(h_flex().gap(4).min_w(0).items_center().child(icon("branch", 12)).child(div().min_w(0).truncate().max_w(260).font_family(MONO).text_size(11).child(row.branch))))
          .children(row.links.map((l) => div().id(`head-${l.label}`).flex_none().font_family(MONO).text_size(11).text_color(t.accent).cursor_pointer()
            .hover((s) => s.text_color(t.foreground)).tooltip(l.url).on_mouse_down("left", stop).on_click((_e, cx) => cx.open_url(l.url)).child(l.label)))))
      .child(div().flex_1())
      .when(Boolean(row), (el) => el.child(h_flex().gap(2).flex_none().items_center()
        .when(this.git > 0 || changes, (el) => el.child(button(t, "head-changes", "git-compare", changes ? "Hide the changes" : "Uncommitted changes here", () => togglePanel("changes"), { on: changes, size: 15, label: this.git ? `${this.git} changed` : "Changes" })))
        .child(button(t, "head-files", "file-text", `${files ? "Hide" : "Show"} the files here${shortcut(own("files"))}`, () => togglePanel("files"), { on: files, size: 15, label: "Files" }))
        .child(button(t, "head-right", "split-right", `Split right${shortcut("pane.split:right")}`, () => run("pane.split", { direction: "right" }), { size: 15 }))
        .child(button(t, "head-down", "split-down", `Split down${shortcut("pane.split:down")}`, () => run("pane.split", { direction: "down" }), { size: 15 }))
        .when(split, (el) => el.child(button(t, "head-zoom", "zoom", `Zoom this pane${shortcut("pane.zoom")}`, () => run("pane.zoom"), { size: 15 })))));
  }
}

/** A split pane's own header: just enough to tell the panes apart. */
export class PaneHead {
  constructor() { this.over = false; }

  render() {
    const t = theme();
    const id = props()?.pane;
    const p = panes().find((p) => p.pane === id);
    if (!p) return div();
    const row = rows().find((r) => r.pane === id);
    const act = (name, tip, run) => h_flex().id(`${name}-${id}`).size(20).rounded(5).flex_none().items_center().justify_center().cursor_pointer().text_color(t.dim)
      .hover((s) => s.bg(t.hover).text_color(t.foreground)).tooltip(tip).on_click((_e, cx) => { cx.stop_propagation(); run(); }).child(icon(name, 13));
    return h_flex().id(`pane-${id}`).size_full().px(12).gap(8).items_center().bg(t.background)
      .on_hover((over, cx) => { this.over = over; cx.notify(); })
      .on_click(() => run("pane.focus", { pane: id }))
      .child(mark(t, row ?? { state: "shell" }, t.background))
      .child(div().flex_1().min_w(0).truncate().text_size(12).font_family(TITLE).text_color(p.focused ? t.foreground : t.muted).child(row && !row.id.startsWith("tab:") ? row.title : `${p.program?.name ?? "Terminal"}${p.cwd ? ` in ${p.cwd.split("/").pop()}` : ""}`))
      .when(this.over || p.zoomed, (el) => el
        .child(act(p.zoomed ? "unzoom" : "zoom", p.zoomed ? "Show all panes" : "Zoom", () => run("pane.zoom", { pane: id })))
        .child(act("x", "Close pane", () => run("pane.close", { pane: id }))));
  }
}
