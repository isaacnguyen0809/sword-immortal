// Folders and spaces: which space a folder is open in, what a new one is called, and which folders the launcher offers.

import { base, fold, matcher } from "./threads.js";

/** The checkout a folder is in, among the known ones (a set of paths), or null: the nearest, as projects lie inside others. */
export function rootOf(folder, roots) {
  for (let at = folder; at; at = at.slice(0, Math.max(0, at.lastIndexOf("/")))) if (roots.has(at)) return at;
  return null;
}

/** The space on this Mac where a folder is open, or null. Work elsewhere in its checkout counts too. A folder around
 *  several projects isn't open because one of them is. Of several spaces it is the one with most of the work there,
 *  so a shell beside other work doesn't draw it in; then the one of that name, then the shown one. */
export function homeOf(folder, panes, spaces, roots) {
  const holder = new Map(spaces.filter((s) => !s.machine).flatMap((s) => s.tabs.map((tab) => [tab.id, s])));
  const most = (fits) => {
    const count = new Map();
    for (const p of panes) if (p.cwd && holder.has(p.tab) && fits(p.cwd)) count.set(holder.get(p.tab), (count.get(holder.get(p.tab)) ?? 0) + 1);
    const named = (s) => s.name === base(folder);
    return spaces.filter((s) => count.has(s)).sort((a, b) => count.get(b) - count.get(a) || named(b) - named(a) || b.active - a.active)[0] ?? null;
  };
  const root = rootOf(folder, roots);
  return most((cwd) => cwd === folder) ?? (root && most((cwd) => rootOf(cwd, roots) === root));
}

/** What a new space in a folder is called: as its project, as the folder when another space has that name, else with a number. */
export function nameFor(folder, spaces, roots) {
  const taken = new Set(spaces.map((s) => s.name)), own = base(folder);
  const free = [base(rootOf(folder, roots) ?? folder), own].find((name) => !taken.has(name));
  if (free) return free;
  let n = 2;
  while (taken.has(`${own} ${n}`)) n += 1;
  return `${own} ${n}`;
}

/** The agent used last in a folder, else in the checkout it is in. Without a folder: the one used last at all. */
export function lastIn(folder, worked, roots) {
  const latest = (list) => list.reduce((a, b) => (a && a.at >= b.at ? a : b), null)?.agent ?? null;
  if (folder === null) return latest(worked);
  const root = rootOf(folder, roots);
  return latest(worked.filter((f) => f.path === folder)) ?? (root && latest(worked.filter((f) => rootOf(f.path, roots) === root)));
}

/** Where you worked lately. For a typed name every other project folder too, and those it begins come first. */
export function offer(lately, others, filter) {
  const typed = fold(filter.trim());
  if (!typed) return lately;
  const match = matcher(filter);
  const rank = (f) => { const name = fold(f.name); return name.startsWith(typed) ? 0 : name.includes(typed) ? 1 : 2; };
  return [...lately, ...others].filter((f) => match(f.name, f.place)).map((f) => [rank(f), f]).sort((a, b) => a[0] - b[0]).map(([, f]) => f);
}
