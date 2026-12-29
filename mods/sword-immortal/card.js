// Quick look: a thread's last answer beside the list, without going there.

import { div } from "gpui-kit";
import { TextView, h_flex, v_flex } from "gpui-base";
import { props, closeOverlay, theme } from "herdr";
import { age, fit, modelName, tokens } from "./threads.js";
import { AIR } from "./look.js";
import { look, looked, pointer, rows } from "./store.js";
import { MONO, TITLE, button, go, kite, spaceColor } from "./ui.js";

export class Card {
  constructor(cx) {
    // Its thread may end while it shows, and a mod that was loaded anew knows of no card: empty, it would lie over the window unseen and take the clicks.
    cx.timer.every(500, () => { if (!rows().some((r) => r.id === looked())) this.close(); });
  }

  close() {
    pointer.card = false;
    look(null);
    closeOverlay(props().overlay);
  }

  render() {
    const t = theme();
    const r = rows().find((r) => r.id === looked());
    if (!r) return div();
    const since = r.since ? age(Date.now() - r.since) : null;
    const facts = [r.branch, modelName(r.model), r.context !== null ? `${tokens(r.context)} context` : null, since && (since === "now" ? "just now" : `${since} ago`)].filter(Boolean);
    const small = (text) => div().w_full().text_size(12).line_height("18px").text_color(t.muted).whitespace_normal().child(text);
    // As tall as the answer: the overlay around it is clear.
    return div().size_full().px(AIR).pb(AIR).child(v_flex().id("card").w_full().max_h(620).rounded(12).bg(t.popover).border(1).border_color(t.input).shadow_md().overflow_hidden()
      .on_hover((over, cx) => {
        pointer.card = over;
        if (!over) cx.timer.after(260, () => { if (!pointer.card && pointer.row === null && looked()) this.close(); });
      })
      .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
      .child(v_flex().px(18).pt(14).pb(12).gap(5).flex_none().border_b(1).border_color(t.border)
        .child(h_flex().gap(12).items_center()
          .child(kite(t, r, 34, t.popover))
          .child(div().flex_1().min_w(0).truncate().text_size(14.5).font_family(TITLE).text_color(t.foreground).child(r.title))
          .child(button(t, "card-open", "chevron-right", "Go to this thread", () => { this.close(); go(r); }, { size: 14 })))
        .child(h_flex().pl(46).mt(-9).gap(8).items_center().text_size(11.5).text_color(t.dim)
          .child(h_flex().gap(5).items_center().child(div().size(6).rounded(2).bg(spaceColor(r.space))).child(r.repo))
          .children(facts.map((f) => div().font_family(MONO).text_size(10.5).child(f)))
          .children(r.links.map((l) => div().id(`card-${l.label}`).font_family(MONO).text_size(10.5).text_color(t.accent).cursor_pointer().tooltip(l.url).on_click((_e, cx) => cx.open_url(l.url)).child(l.label)))))
      .child(v_flex().id("card-body").max_h(544).px(18).pt(12).pb(18).gap(12).overflow_y_scrollbar().mode("hover")
        .when(Boolean(r.prompt), (el) => el.child(small(`You asked: ${fit(r.prompt.replace(/\s+/g, " "), 220)}`)))
        .when(r.unanswered && Boolean(r.answer), (el) => el.child(small("No answer yet. Before that it said:")))
        .child(div().w_full().text_size(13).line_height("20px").text_color(t.foreground)
          .child(TextView.markdown(`answer-${r.id}-${r.key}`, r.answer ?? "").raw_html(false).selectable(true).when(r.unanswered, (el) => el.text_color(t.muted))))));
  }
}
