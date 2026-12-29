// Reading the layout's tree. No Herdr imports, so `bun test` can run it.

export function find(at, id) {
  if (at?.id === id) return at;
  for (const child of at?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

/** Whether a node shows. Herdr writes `hidden` only on hidden nodes, so never compare it with false. */
export function shown(root, id) {
  const n = find(root, id);
  return Boolean(n) && !n.hidden;
}

/** What the panel beside the terminal shows: "files", "changes" or null. */
export const panelOf = (root) => (shown(root, "panel") ? find(root, "panel-body")?.active ?? null : null);
