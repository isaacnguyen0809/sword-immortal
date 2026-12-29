// Shared pieces: icons, buttons, status marks, and the layout's own nodes.

import { div, image, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { ID, own } from "./id.js";
import { dye, pigment, spaceColorOf } from "./kites.js";
import { kites } from "./store.js";
import { find, panelOf, shown } from "./tree.js";
import { keys, layout, layoutOptions, run, setShared, settings, shared, window } from "herdr";

export const LIGHTS = 78; // room for the macOS window buttons
export const MONO = "Geist Mono";
export const TITLE = "Kite Herder Title"; // Geist semibold: the bundled Geist draws every weight alike
export const DISPLAY = "Bangers"; // the headline over the list: comic-book lettering that has all of Vietnamese (SIL OFL)
export const EDGE = 10, GUTTER = 5; // beside a card of the sidebar: the space to the terminal is the other half of the right one

export const art = (name) => `mods/${ID}/art/${name}.png`;
/** Whether the painted sky is over the window (a layout option). */
export const painted = () => layoutOptions().sky !== "off";
/** A picture cut half a px inside its edges: scaled ones let their neighbour in the atlas through there. */
export const picture = (name, w, h) => div().relative().w(w - 1).h(h - 1).flex_none().overflow_hidden().child(image(art(name)).absolute().left(-0.5).top(-0.5).w(w).h(h));
export const alpha = (hex, a) => hex + Math.round(Math.max(0, Math.min(1, a)) * 255).toString(16).padStart(2, "0");
/** What the sidebar's cards are made of, and a row on one that is chosen or under the pointer. */
export const paper = (t) => (settings().dark === true ? t.surface : t.popover);
export const chosen = (t) => alpha(t.accent, settings().dark === true ? 0.2 : 0.13);
export const touched = (t) => alpha(t.foreground, 0.06);
export const zoom = () => settings().zoom ?? 1;
export const icon = (name, size) => svg(`mods/${ID}/icons/${name}.svg`).size(size).flex_none();
const stop = (_e, cx) => cx.stop_propagation();
/** The sign of an agent, as Herdr's own menus draw it. */
export const badge = (t, program, size) => (!program?.icon ? icon("terminal", size).text_color(t.dim) : program.tint ? svg(program.icon).size(size).flex_none().text_color(t.muted) : image(program.icon).size(size).flex_none());
// Every step of a turning ring draws the whole window again, nine times a second: behind another app it stands still.
const ring = (t, size) => icon("spinner", size).text_color(t.working).when(window()?.active !== false, (el) => el.spin(1100));

/** The key for a command as macOS writes it, or "". */
export function keyFor(action) {
  const found = keys().find((k) => k.action === action && (k.section === `layout:${ID}` || k.section === "global"));
  if (!found) return "";
  const held = { ctrl: "⌃", alt: "⌥", shift: "⇧", cmd: "⌘" }; // in the order macOS writes them
  const pressed = found.keys.split("-");
  return `${Object.keys(held).filter((k) => pressed.includes(k)).map((k) => held[k]).join("")}${pressed.filter((k) => !held[k]).join("-").toUpperCase()}`;
}
/** The same at the end of a tooltip. */
export const shortcut = (action) => { const key = keyFor(action); return key && ` (${key})`; };

export function button(t, id, name, tip, act, { on = false, size = 16, label = null } = {}) {
  return h_flex().id(id).h(28).min_w(28).px(label ? 9 : 6).gap(6).rounded(7).flex_none().items_center().justify_center().cursor_pointer()
    .text_size(12.5).text_color(on ? t.foreground : t.muted)
    .when(on, (el) => el.bg(t.selected))
    .hover((s) => s.bg(on ? t.selected : t.hover).text_color(t.foreground))
    .tooltip(tip)
    .on_mouse_down("left", stop)
    .on_click((_e, cx) => { cx.stop_propagation(); act(cx); })
    .child(icon(name, size))
    .when(Boolean(label), (el) => el.child(label));
}

/** The state of a thread, as one 16px mark. */
export function mark(t, row, on = t.chrome) {
  const slot = h_flex().w(16).h(18).flex_none().items_center().justify_center();
  switch (row.state) {
    case "blocked":
    case "asks": {
      const seen = row.state === "asks" && !row.unseen;
      return slot.child(h_flex().size(15).rounded_full().items_center().justify_center().text_size(10.5).font_bold()
        .when(seen, (el) => el.border(1.5).border_color(t.blocked).text_color(t.blocked))
        .when(!seen, (el) => el.bg(t.blocked).text_color(on))
        .child(row.state === "asks" ? "?" : "!"));
    }
    case "finished": return slot.child(h_flex().size(15).rounded_full().items_center().justify_center().bg(t.done).text_color(on).child(icon("tick", 9)));
    case "working": return slot.child(ring(t, 13));
    case "background": return slot.child(icon("clock", 13).text_color(t.working));
    case "shell": return slot.child(icon("terminal", 13).text_color(t.dim));
    default: return slot.child(div().size(7).rounded_full().border(1.5).border_color(t.idle));
  }
}

// Space colors are Herdr's own ("space.colors"), so a space keeps its color in every layout.
export const spaceKey = (id) => spaceColorOf(shared("space.colors") ?? {}, id);
/** The pigment its kites are painted with. */
export const spaceColor = (id) => dye(spaceKey(id), settings().dark === true);

/** The kite that stands for a space, wherever its name is. */
export const spaceKite = (id, size) => image(art(`kite-diamond-${pigment(spaceKey(id))}-${settings().dark ? "dark" : "light"}-a`)).w(size).h(size).flex_none();

/** A thread's own kite, folded small, with its state as a seal on the corner. */
export function kite(t, row, size, on = t.chrome) {
  const own = kites()[row.id];
  if (!own) return h_flex().w(size).h(size).flex_none().items_center().justify_center().text_color(t.dim).child(icon("terminal", Math.min(15, size - 6)));
  const seal = { asks: "?", blocked: "!" }[row.state];
  const corner = () => div().absolute().right(-3).bottom(-3);
  return div().relative().w(size).h(size).flex_none()
    .child(image(art(`kite-${own.shape}-${pigment(spaceKey(row.space))}-${settings().dark ? "dark" : "light"}-a`)).w(size).h(size).opacity(row.state === "parked" ? 0.7 : 1))
    .when(Boolean(seal), (el) => el.child(corner().size(15).rounded_full().border(1.5).border_color(row.state === "asks" && !row.unseen ? t.blocked : on).flex().items_center().justify_center().text_size(9.5).font_bold()
      .bg(row.state === "asks" && !row.unseen ? on : t.blocked).text_color(row.state === "asks" && !row.unseen ? t.blocked : on).child(seal)))
    .when(row.state === "finished", (el) => el.child(corner().size(10).rounded_full().border(1.5).border_color(on).bg(t.done)))
    .when(row.state === "working", (el) => el.child(corner().size(14).rounded_full().bg(on).flex().items_center().justify_center().child(ring(t, 11))))
    .when(row.state === "background", (el) => el.child(corner().size(14).rounded_full().bg(on).flex().items_center().justify_center().child(icon("clock", 11).text_color(t.working))));
}

/** Files or Changes beside the terminal: the same button opens and closes it. */
export const panelShows = (id) => panelOf(layout()) === id;
export function togglePanel(id) {
  if (panelShows(id)) { run("layout.hide", { id: "panel" }); return; }
  run("layout.select", { stack: "panel-body", child: id });
  run("layout.show", { id: "panel" });
}

/** With the list put away, a margin keeps the terminal's card off the window's edge. */
export const sidebarShows = () => shown(layout(), "sidebar");
export function showSidebar(on) {
  run(on ? "layout.show" : "layout.hide", { id: "sidebar" });
  run(on ? "layout.hide" : "layout.show", { id: "sheet-left-margin" });
}
/** The same after cmd-b, which only knows the list. */
export function fitMargin() {
  const root = layout();
  if (find(root, "sheet-left-margin") && shown(root, "sheet-left-margin") === shown(root, "sidebar")) run(shown(root, "sidebar") ? "layout.hide" : "layout.show", { id: "sheet-left-margin" });
}

export const go = (row) => (row.id.startsWith("tab:") ? run("tab.select", { id: row.tab }) : run("pane.focus", { pane: row.pane }));
export const remember = (key, value) => setShared(own(key), value);
export const recall = (key, otherwise) => shared(own(key)) ?? otherwise;
