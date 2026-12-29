// A box you type into to go somewhere: the launcher (cmd-k) and the recent threads (cmd-e).

import { div, image } from "gpui-kit";
import { Input, InputState, ScrollHandle, h_flex, v_flex } from "gpui-base";
import { checking, closeOverlay, layoutOptions, openOverlay, props, settings, theme } from "herdr";
import { asInHanoi, skyAt } from "./hours.js";
import { ID } from "./id.js";
import { most, still } from "./land.js";
import { announce } from "./store.js";
import { MONO, TITLE, art, icon } from "./ui.js";

let shown = null; // the box on screen: one at a time

/** Open a box. Asked for while it shows, it decides itself: the launcher closes, the recent threads step on. */
export function box(part, height) {
  if (shown?.part === part) { shown.again(); announce(); return; }
  shown?.leave();
  openOverlay({ mod: ID, kind: "dialog", frame: "none", width: 640, height, props: { part } });
}

let bound = false; // the keymap is the app's, so once is enough
// Tab is the app's too: it moves the keyboard on before a key handler sees it. A binding of our own, deeper in, comes first.
function bind(cx) {
  if (bound) return;
  bound = true;
  try {
    cx.bind_keys([{ keystroke: "tab", action: "sword_turn", context: "SwordPick" }, { keystroke: "shift-tab", action: "sword_turn_back", context: "SwordPick" }]);
  } catch { /* the box works without it */ }
}

/** What each box brings: items(), sections(items), row(t, item, lit, now), choose(item, { cmd, shift }), view(t, items, look), hints(), and empty(items) with what to say over the list, or null. */
export class Pick {
  constructor(cx, part, placeholder) {
    this.part = part;
    this.overlay = props().overlay; // kept: a key press reaches this from the header, whose props() are its own
    this.at = 0;
    this.filter = "";
    this.scroll = ScrollHandle.new();
    this.focus = cx.focus_handle();
    this.input = InputState.new({ placeholder });
    this.input.on("change", (_e, cx) => { this.filter = this.input.value(); this.at = this.first(this.items()); cx.notify(); });
    this.input.on("submit", (e) => { const item = this.items()[this.at]; if (item) this.choose(item, { cmd: Boolean(e.secondary), shift: Boolean(e.shift) }); });
    this.input.focus();
    if (checking()) return;
    bind(cx);
    shown = this;
    cx.timer.after(600, () => { if (shown === this) this.input.focus(); }); // what closed to open this can take the keyboard back
  }

  close() { if (shown === this) shown = null; }
  leave() { closeOverlay(this.overlay); }
  again() { this.leave(); }
  first() { return 0; }
  /** Tab, or back with shift: the next row, where a box has no better use for it. */
  turn(by) { this.step(by); }
  step(by) {
    const n = this.items().length;
    if (n) this.at = (this.at + by + n) % n;
  }

  render() {
    const t = theme();
    const now = Date.now();
    const night = settings().dark === true, look = night ? "dark" : "light";
    const hour = skyAt(asInHanoi(now)), light = most(layoutOptions().hours === false ? still(look, hour) : hour); // over it hangs the same sky as over the window
    const lit = night ? t.input : t.hover; // under the picked row
    const items = this.items();
    this.at = Math.max(0, Math.min(this.at, items.length - 1));
    const children = [];
    let i = 0, picked = 0;
    for (const { label, items: mine } of this.sections(items)) {
      if (label && mine.length) children.push(h_flex().h(26).px(10).flex_none().items_center().text_size(11.5).font_family(TITLE).text_color(t.dim).child(label));
      for (const item of mine) {
        const on = i === this.at;
        if (on) picked = children.length;
        i += 1;
        children.push(h_flex().id(`pick-${item.id}`).h(34).px(10).gap(10).rounded(8).flex_none().items_center().cursor_pointer()
          .when(on, (el) => el.bg(lit)).when(!on, (el) => el.hover((s) => s.bg(night ? t.hover : t.selected)))
          .on_click((e) => this.choose(item, { cmd: Boolean(e?.modifiers?.platform), shift: Boolean(e?.modifiers?.shift) }))
          .children(this.row(t, item, on ? lit : null, now)));
      }
    }
    const note = this.empty(items);
    const moved = `${this.at}|${this.filter}`;
    if (moved !== this.moved) { this.moved = moved; this.scroll.scroll_to_item(this.at === 0 ? 0 : picked); }
    return v_flex().id(this.part).key_context("SwordPick").track_focus(this.focus).size_full().rounded(12).border(1).border_color(t.input).bg(t.popover).shadow_lg()
      .on_action("sword_turn", (_e, cx) => { this.turn(1); cx.notify(); })
      .on_action("sword_turn_back", (_e, cx) => { this.turn(-1); cx.notify(); })
      .on_key_down((e, cx) => {
        if (e.key === "down" || e.key === "up") { this.step(e.key === "down" ? 1 : -1); cx.stop_propagation(); cx.notify(); }
        else if (e.key === "escape") { cx.stop_propagation(); this.leave(); }
      })
      .child(div().relative().w_full().h(78).flex_none().overflow_hidden()
        .child(image(art(`launch-${light}-${look}`)).absolute().left(0).top(0).w(638).h(78))
        .children(this.view(t, items, look)))
      .child(h_flex().h(52).px(18).gap(11).flex_none().items_center().border_b(1).border_color(t.border)
        .child(icon("search", 16).text_color(t.dim))
        .child(Input.new(this.input).flex_1().h_full().text_size(15).text_color(t.foreground)))
      .child(v_flex().id(`${this.part}-list`).flex_1().min_h(0).p(8).overflow_y_scrollbar().mode("hover").track_scroll(this.scroll)
        .when(Boolean(note), (el) => el.child(div().px(10).py(10).flex_none().text_size(12.5).text_color(t.muted).child(note)))
        .children(children))
      .child(h_flex().h(34).px(18).gap(16).flex_none().items_center().border_t(1).border_color(t.border).text_size(11.5).text_color(t.dim)
        .children(this.hints().map(([key, text]) => h_flex().gap(5).items_center().child(div().font_family(MONO).text_size(10.5).text_color(t.muted).child(key)).child(text))));
  }
}
