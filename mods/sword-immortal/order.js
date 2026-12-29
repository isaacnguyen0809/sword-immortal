// The list's order and folds: where a space goes when it is dragged or moved by a key, and which ones are shut.
// No Herdr imports, so `bun test` can run it.

/**
 * The gap in the list that the pointer means, 0 before the first space and n after the last. It is over `slice` of the
 * `slices` that make up space number `index`, `part` of the way down it (0..1); the dragged one is number `from`.
 * Past the first half slice a whole card counts as passed, so a tall one is no longer way than a folded one.
 */
export function gapAt(from, { index, slice, slices, part }) {
  if (index === from) return from;
  if (index > from) return slice === 0 && part < 0.5 ? index : index + 1;
  return slice === slices - 1 && part >= 0.5 ? index + 1 : index;
}

/**
 * What dropping space `id` in `gap` does: the gap it really lands in and its new place, counted from 1 as `space.move`
 * wants it. Null when it stays where it is. Herdr keeps the spaces of one machine together, so it stops at their ends.
 */
export function landing(spaces, id, gap) {
  const from = spaces.findIndex((s) => s.id === id);
  if (from < 0 || typeof gap !== "number") return null;
  const near = spaces.flatMap((s, i) => ((s.machine ?? null) === (spaces[from].machine ?? null) ? [i] : []));
  const at = Math.max(near[0], Math.min(near[near.length - 1] + 1, gap));
  const to = at > from ? at - 1 : at;
  return to === from ? null : { gap: at, index: to + 1 };
}

/** The same for one step up (-1) or down (1). */
export function nudge(spaces, id, by) {
  const from = spaces.findIndex((s) => s.id === id);
  return from < 0 ? null : landing(spaces, id, by < 0 ? from - 1 : from + 2);
}

/** The folded spaces after a press on the name of `id`, which is `open` now. With Option (`all`) every space follows it. Closed spaces drop off by the way. */
export function folding(spaces, kept, id, open, all = false) {
  return spaces.map((s) => s.id).filter((x) => (all || x === id ? open : kept.includes(x)));
}
