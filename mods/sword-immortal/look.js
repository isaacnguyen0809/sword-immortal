// Quick look: rest on a thread, in the list or in the sky, and its last answer opens beside it.

import { closeOverlay, layoutOptions, openOverlay } from "herdr";
import { ID } from "./id.js";
import { announce, look, looked, pointer } from "./store.js";
import { zoom } from "./ui.js";

const AFTER = 850; // long enough to cross the list without opening one
export const WIDE = 580;
export const AIR = 12; // clear room beside and under the card: a shadow is cut off where its overlay ends
let card = null;

/** Where the card of something at `x` begins: centered on it, as far as the window and the clear room allow. */
export const across = (x, width) => Math.max(AIR, Math.min(width - WIDE - AIR, x - WIDE / 2));

/** The pointer came onto a thread or left it. `at` says where its card goes, in window px. */
export function rest(cx, row, over, at, grace = 220) {
  if (over) pointer.row = row.id;
  else if (pointer.row === row.id) pointer.row = null;
  announce();
  if (layoutOptions().quick_look === false) return;
  if (!over) { cx.timer.after(grace, () => { if (pointer.row === null && !pointer.card) unrest(); }); return; }
  if (looked()) { if (row.answer) look(row.id); return; }
  cx.timer.after(AFTER, () => {
    if (pointer.row !== row.id || !row.answer || looked()) return;
    look(row.id);
    const { x, y } = at();
    card = openOverlay({ mod: ID, kind: "window", frame: "none", width: WIDE + 2 * AIR, height: 620 + AIR, at: { x: Math.round(x - AIR * zoom()), y: Math.round(y) }, props: { part: "card" } });
  });
}

/** Put the card away. */
export function unrest() {
  if (card && looked()) closeOverlay(card);
  card = null;
  pointer.row = null;
  if (looked()) look(null);
  else announce();
}
