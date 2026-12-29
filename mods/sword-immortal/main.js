// One mod, drawn in parts: the layout (layouts/sword-immortal.json) and the overlays say which.

import { View, div } from "gpui-kit";
import { checking, props } from "herdr";
import { Card } from "./card.js";
import { Foot } from "./foot.js";
import { Head, PaneHead } from "./head.js";
import { Launch } from "./launch.js";
import { Recent } from "./recent.js";
import { List, Top } from "./side.js";
import { Sky } from "./sky.js";
import { follow } from "./store.js";

const PARTS = { sky: Sky, top: Top, list: List, foot: Foot, head: Head, pane: PaneHead, card: Card, launch: Launch, recent: Recent };

export default class SwordImmortal extends View {
  init(_props, cx) {
    const Part = PARTS[props()?.part ?? (props()?.pane ? "pane" : "list")];
    this.part = Part ? new Part(cx) : null;
    follow(cx);
    // Herdr cuts a drawing off after about 50 ms and says so across the part. That can happen while this Mac is busy: draw it again.
    this.cut = false;
    if (!checking()) cx.timer.every(1000, (cx) => { if (this.cut) cx.notify(); });
  }

  async close() { this.part?.close?.(); }

  render(cx) {
    this.cut = true;
    const drawn = this.part ? this.part.render(cx) : div();
    this.cut = false;
    return drawn;
  }
}
