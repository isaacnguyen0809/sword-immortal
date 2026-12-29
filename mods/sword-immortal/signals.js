// What happened to the threads between two looks at them. No Herdr imports, so `bun test` can run it.

/**
 * `before` maps each thread that was there to its state, and is null at the first look, which reports nothing.
 * sent: it began to work, so you (or its own job) gave it something. answered: its turn ended.
 * parked: left alone for a day. closed: it is gone.
 */
export function happened(before, rows) {
  if (!before) return [];
  const now = new Set(rows.map((r) => r.id));
  const out = [];
  for (const r of rows) {
    const was = before.get(r.id);
    if (was === undefined || was === r.state) continue;
    if (r.state === "working") { if (was !== "background") out.push({ id: r.id, what: "sent" }); }
    else if (was === "working") out.push({ id: r.id, what: "answered" });
    else if (r.state === "parked" && was !== "shell") out.push({ id: r.id, what: "parked" });
  }
  for (const [id, was] of before) if (!now.has(id) && was !== "parked" && was !== "shell") out.push({ id, what: "closed" });
  return out;
}

export const states = (rows) => new Map(rows.map((r) => [r.id, r.state]));

/** The color of an answer: green when it is done, vermilion when it wants something, gold when you were there and saw it. */
export const toneOf = (state) => (state === "asks" || state === "blocked" ? "amber" : state === "finished" ? "jade" : "gold");

/**
 * Who began to need you since the last look. `heard` is what was calling then, null at the first look, which calls nobody.
 * A thread that is on screen in front of you needs no call. No threads at all is Herdr still connecting.
 */
export function listen(heard, rows, active) {
  if (heard && !rows.some((r) => r.state !== "shell")) return { heard, calling: [] };
  const now = rows.filter((r) => r.state === "blocked" || (r.state === "asks" && r.unseen));
  const key = (r) => `${r.id}:${r.since}`;
  return { heard: new Set(now.map(key)), calling: heard ? now.filter((r) => !heard.has(key(r)) && !(active && r.focused)) : [] };
}
