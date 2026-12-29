// Back to where you were: every open thread, the last visited first, as JetBrains does for files.
// The one before this is picked already, so cmd-e and Enter go back and forth between two.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { mixed } from "./agents.js";
import { own } from "./id.js";
import { pigment } from "./kites.js";
import { Pick, box } from "./pick.js";
import { kites, rows, visits } from "./store.js";
import { age, matcher, recents } from "./threads.js";
import { TITLE, art, badge, go, keyFor, kite, picture, spaceKey } from "./ui.js";

export const openRecent = () => box("recent", Math.min(590, 184 + 34 * Math.max(3, rows().length)));

const IN_VIEW = 7;
const GLIDE = { duration: 320, easing: "ease-out" };

export class Recent extends Pick {
  constructor(cx) {
    super(cx, "recent", "Go back to a thread");
    this.at = this.first(this.items());
  }

  items() {
    const match = matcher(this.filter), all = rows();
    this.mixed = mixed(all);
    return recents(all, visits()).filter((r) => match(r.title, r.spaceName, r.repo, r.branch, r.prompt, r.text, this.mixed ? r.program?.name : ""));
  }

  first(items) { return items.length > 1 && items[0].focused ? 1 : 0; }
  again() { this.step(1); }
  sections(items) { return [{ label: null, items }]; }
  choose(r) { this.leave(); go(r); }

  row(t, r, lit, now) {
    return [
      h_flex().w(26).flex_none().items_center().justify_center().child(kite(t, r, 25, lit ?? t.popover)),
      div().flex_none().max_w(330).truncate().text_size(13).font_family(TITLE).text_color(t.foreground).child(r.title),
      div().flex_1().min_w(0).truncate().text_size(12).text_color(t.dim).child(r.text ?? ""),
      div().flex_none().max_w(130).truncate().text_size(12).text_color(t.muted).child(r.spaceName),
      ...(this.mixed ? [h_flex().w(13).flex_none().justify_center().when(r.state !== "shell", (el) => el.child(badge(t, r.program, 13)))] : []),
      div().w(30).flex_none().text_right().text_size(11).text_color(t.dim).child(r.focused ? "here" : r.since ? age(now - r.since) : ""),
    ];
  }

  // The threads themselves in the sky over the list, the picked one nearest.
  view(_t, items, look) {
    const flying = items.filter((r) => kites()[r.id]);
    const on = flying.indexOf(items[this.at]);
    const from = Math.max(0, Math.min((on < 0 ? 0 : on) - 3, flying.length - IN_VIEW));
    return flying.map((r, i) => {
      const near = i === on;
      const k = near ? 0.47 : 0.29;
      const x = 58 + (i - from) * 88, y = near ? 39 : 41 + (i % 2 ? 5 : -7);
      return div().id(`flock-${r.id}`).absolute().left(x - 115 * k).top(y - 115 * k).w(230 * k).h(230 * k).opacity(i < from || i >= from + IN_VIEW ? 0 : near ? 1 : 0.7)
        .transition("left", GLIDE).transition("top", GLIDE).transition("width", GLIDE).transition("height", GLIDE).transition("opacity", 240)
        .when(near, (el) => el.child(picture(`glow-${look}`, 112, 112).absolute().left(115 * k - 56).top(115 * k - 56)))
        .child(image(art(`kite-${kites()[r.id].shape}-${pigment(spaceKey(r.space))}-${look}-l`)).absolute().left(0).top(0).size_full());
    });
  }

  hints() { return [["↵", "go there"], [keyFor(own("recent")) || "↓", "next one"], ["esc", "close"]]; }
  empty(items) { return items.length ? null : this.filter ? "No open thread matches that." : "No threads yet."; }
}
