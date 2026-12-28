// What the sidebar lists, without drawing it: rows, their state, groups and order.
// No Herdr imports, so `bun test` can run it.

export const MIN = 60000;
export const HOUR = 60 * MIN;
export const DAY = 24 * HOUR;
export const PARK_AFTER = DAY; // idle this long folds away
const HEAVY = 300000; // tokens: about where you start compacting by hand
/** Whether a thread's context is long: that, or most of what fits when less does. */
export const heavy = (r) => r.context !== null && r.context >= Math.min(HEAVY, (r.window ?? Infinity) * 0.75);

export const GROUPS = [
  ["needs", "Needs you"],
  ["finished", "Finished"],
  ["working", "Working"],
  ["recent", "Recent"],
  ["parked", "Parked"],
];
const GROUP_OF = { blocked: "needs", asks: "needs", finished: "finished", working: "working", background: "working", idle: "recent", shell: "recent", parked: "parked" };
const FIRST = { blocked: 0, asks: 0, finished: 0, working: 0, background: 1 };

/** `f`, but each answer is worked out only once. For what takes long and comes back at every drawing. */
export function once(f, most = 500) {
  const known = new Map();
  return (key) => {
    let answer = known.get(key);
    if (answer === undefined) {
      answer = f(key);
      if (known.size >= most) known.clear();
      known.set(key, answer);
    }
    return answer;
  };
}

// A title without the status mark programs put in front of it (the shipped lists' rule).
export const clean = once((s) => (s ?? "").replace(/^(?:\[ [!.] \] |[✋⏳]\uFE0F?(?=\s)|(?!(?:\p{Emoji}\uFE0F|[#*]\u20E3))[^\p{L}\p{N}\p{Ps}\p{Pi}\p{Emoji_Presentation}])+/u, "").trim());
const looksLikeFolder = once((raw) => /^[~/]/.test((raw ?? "").replace(/^[^\p{L}\p{N}~/]+/u, "")));

// What a terminal's title says about the work. Codex writes the folder behind that, or alone while the work has no name.
function named(raw, program, folder) {
  const title = clean(raw);
  if (program?.key !== "codex") return title;
  return title === folder ? "" : title.endsWith(` | ${folder}`) ? title.slice(0, -folder.length - 3) : title;
}

// Whether a terminal title names the work, rather than the program, folder or host.
function telling(raw, program, address) {
  const title = clean(raw);
  if (!title || looksLikeFolder(raw) || title === address || /^t[0-9a-z]+$/.test(title) || /^\S+@\S+/.test(title)) return false;
  const t = title.toLowerCase();
  return t !== (program?.name ?? "").toLowerCase() && t !== (program?.key ?? "").toLowerCase() && t !== "claude";
}

const oneLine = (s) => (s ?? "").replace(/\s+/g, " ").trim();
/** The last part of a path. */
export const base = (path) => (path ?? "").replace(/\/+$/, "").split("/").pop() || "~";

// The key a cleared answer is remembered by: a new answer brings the thread back.
export const answerKey = (facts) => (facts?.session && facts.at ? `${facts.session}:${facts.at}` : null);

function stateOf(agent, facts, fresh, cleared, quietFor) {
  if (agent.status === "blocked" || agent.status === "working") return agent.status;
  // You closed the question by writing back, also when you stopped it before it said a word.
  const open = fresh && facts?.asks && !facts.unanswered && cleared !== answerKey(facts);
  if (open && quietFor < PARK_AFTER) return "asks";
  if (agent.status === "done") return "finished";
  // Its turn ended with a job still running: it carries on by itself.
  if (fresh && facts?.status === "shell") return "background";
  return quietFor >= PARK_AFTER ? "parked" : "idle";
}

const KINDS = { permission: "Waiting for your permission", question: "Has a question for you", auth: "Needs you to sign in" };

function textOf(state, facts, report) {
  if (state === "blocked") return oneLine(report?.msg) || KINDS[report?.kind] || "Waiting for you";
  if (state === "working") return oneLine(report?.msg) || facts?.doing || "Working";
  if (state === "background") return "Background job running";
  if (state === "asks") return facts.asks;
  return (!facts?.unanswered && facts?.said) || "";
}

/** What tells spaces of one name apart: `{ [id]: the folder it works in }`, for each where that isn't the name already. */
export function apart(spaces, panes) {
  const out = {};
  for (const s of spaces) {
    if (!spaces.some((x) => x !== s && x.name === s.name)) continue;
    const first = s.tabs.map((tab) => panes.find((p) => p.tab === tab.id && p.cwd)).find(Boolean);
    if (first && base(first.cwd) !== s.name) out[s.id] = base(first.cwd);
  }
  return out;
}
export const whole = (name, more) => (more ? `${name} · ${more}` : name);

/** One row per agent, and one per tab that has none. */
export function rowsFrom({ agents, terminals, panes, spaces, facts, cleared, now }) {
  const terminal = new Map(terminals.map((t) => [t.address, t]));
  const listed = new Set(agents.map((a) => a.address));
  const tabs = new Map(spaces.flatMap((s) => s.tabs.map((tab) => [tab.id, { tab, space: s }])));
  const agentsIn = new Map();
  for (const a of agents) agentsIn.set(a.tab, (agentsIn.get(a.tab) ?? 0) + 1);
  const cwd = new Map(panes.filter((p) => p.terminal).map((p) => [p.terminal, p]));
  const more = apart(spaces, panes);
  const helpers = new Map();
  for (const t of terminals) {
    if (!t.parent || t.state !== "live") continue;
    helpers.set(t.parent, [...(helpers.get(t.parent) ?? []), t]);
  }
  const under = (address, seen = new Set()) => (helpers.get(address) ?? []).flatMap((t) => {
    if (seen.has(t.address)) return [];
    seen.add(t.address);
    return [{ id: t.address, name: t.name || clean(t.title) || t.program?.name || t.address, status: t.status ?? null, msg: oneLine(t.report?.msg) }, ...under(t.address, seen)];
  });

  const rows = [];
  for (const a of agents) {
    const t = terminal.get(a.address);
    // A helper shows under the agent that started it.
    if (t?.parent && listed.has(t.parent)) continue;
    const known = facts[a.address];
    // Facts read before the last change of state describe the turn before this one.
    const fresh = Boolean(known) && known.mark === a.since;
    const at = a.status === "working" ? a.since : (fresh && known.at) || a.since;
    const since = at ?? now;
    const state = stateOf(a, known, fresh, cleared[a.address], now - since);
    const place = tabs.get(a.tab);
    const own = place?.tab.named && agentsIn.get(a.tab) === 1 ? place.tab.name : null;
    const pane = cwd.get(a.address);
    const said = clean(known?.title || t?.report?.title) || (telling(a.title, a.program, a.address) ? named(a.title, a.program, base(pane?.cwd ?? t?.cwd)) : "");
    const title = a.pane_name || own || said || oneLine(known?.prompt) || "New session";
    rows.push({
      id: a.address, pane: a.pane, tab: a.tab, space: a.space, spaceName: whole(a.space_name, more[a.space]),
      title, state, since, focused: a.focused, unseen: a.status === "done",
      text: textOf(state, fresh || state === "idle" || state === "parked" ? known : null, t?.report),
      repo: known?.repo?.name ?? base(pane?.cwd ?? t?.cwd), path: known?.repo?.path ?? pane?.cwd ?? t?.cwd ?? null,
      cwd: pane?.cwd ?? t?.cwd ?? null, branch: pane?.branch ?? null,
      links: known?.links ?? [], context: known?.context ?? null, window: known?.window ?? null, model: known?.model ?? null,
      prompt: known?.prompt ?? null, answer: known?.answer ?? null, unanswered: Boolean(known?.unanswered), key: answerKey(known), fresh,
      program: a.program, helpers: under(a.address), crew: known?.crew ?? [],
    });
  }
  // With the keyboard in a shell beside its agent, the tab is still that thread's.
  const shown = panes.find((p) => p.focused)?.tab;
  if (shown && !rows.some((r) => r.focused)) {
    const mine = rows.find((r) => r.tab === shown);
    if (mine) mine.focused = true;
  }
  for (const { tab, space } of tabs.values()) {
    if (agentsIn.has(tab.id)) continue;
    const inside = panes.filter((p) => p.tab === tab.id);
    const lead = inside.find((p) => p.focused) ?? inside[0];
    if (!lead) continue;
    const program = lead.program?.name;
    rows.push({
      id: `tab:${tab.id}`, pane: lead.pane, tab: tab.id, space: space.id, spaceName: whole(space.name, more[space.id]),
      title: tab.named ? tab.name : lead.program?.shell || !telling(lead.title, lead.program, lead.terminal) ? `${program ?? "Terminal"} in ${base(lead.cwd)}` : clean(lead.title),
      state: "shell", since: tab.changed_at ?? null, focused: inside.some((p) => p.focused), unseen: false,
      text: "", repo: base(lead.cwd), path: lead.cwd, cwd: lead.cwd, branch: lead.branch, links: [], context: null, window: null, model: null,
      prompt: null, answer: null, key: null, program: lead.program, helpers: [], crew: [],
    });
  }
  return rows;
}

const byAge = (dir) => (a, b) => dir * ((a.since ?? 0) - (b.since ?? 0)) || (a.id < b.id ? -1 : 1);

/**
 * Rows in groups. What waits or runs keeps its place, oldest first, so new rows only join at the
 * end; what is over lists newest first. `held` (from `hold`) keeps every known row where it was.
 */
export function arrange(rows, held = null) {
  const groups = new Map();
  const put = (id, label, row) => {
    if (!groups.has(id)) groups.set(id, { id, label, rows: [] });
    groups.get(id).rows.push(row);
  };
  const labels = Object.fromEntries(GROUPS);
  for (const [id] of GROUPS) {
    const mine = rows.filter((r) => (held?.get(r.id)?.group ?? GROUP_OF[r.state]) === id);
    const over = id === "recent" || id === "parked";
    mine.sort((a, b) => (FIRST[a.state] ?? 0) - (FIRST[b.state] ?? 0) || byAge(over ? -1 : 1)(a, b));
    if (held) {
      const place = new Map(mine.map((r, i) => [r.id, held.get(r.id)?.index ?? 1e6 + i]));
      mine.sort((a, b) => place.get(a.id) - place.get(b.id));
    }
    for (const r of mine) put(id, labels[id], r);
  }
  return [...groups.values()];
}

/**
 * Threads under the space they run in, both in Herdr's own order, so a row keeps its place and
 * ctrl-1..9 counts the spaces as the list does. Parked ones come last; cmd-1..9 still counts them where they are.
 */
export function bySpace(rows, spaces) {
  const place = new Map(spaces.flatMap((s) => s.tabs).map((tab, i) => [tab.id, i]));
  // A thread always shows, even when its space isn't in Herdr's list.
  const strays = new Map(rows.filter((r) => !spaces.some((s) => s.id === r.space)).map((r) => [r.space, { id: r.space, name: r.spaceName ?? "Elsewhere", tabs: [] }]));
  return [...spaces, ...strays.values()].map((space) => {
    const mine = rows.filter((r) => r.space === space.id).sort((a, b) => (place.get(a.tab) ?? 0) - (place.get(b.tab) ?? 0));
    return { id: space.id, space, rows: mine.filter((r) => r.state !== "parked"), parked: mine.filter((r) => r.state === "parked") };
  });
}

export function hold(groups) {
  const held = new Map();
  for (const g of groups) g.rows.forEach((r, index) => held.set(r.id, { group: g.id, index }));
  return held;
}

export function tally(rows) {
  const n = (...states) => rows.filter((r) => states.includes(r.state)).length;
  return { needs: n("asks", "blocked"), finished: n("finished"), working: n("working"), background: n("background") };
}

/** What the Dock counts: what came up since you last looked. A question you have read stays in the list only. */
export const news = (rows) => rows.filter((r) => r.state === "blocked" || (r.unseen && (r.state === "asks" || r.state === "finished"))).length;

/** Text as it is compared: small letters, no accents. */
export const fold = (s) => s.normalize("NFD").replace(/\p{M}/gu, "").replace(/[đĐ]/g, "d").toLowerCase();
/** A test for text holding every word typed, in any order. "doi" finds "đổi" too. */
export function matcher(filter) {
  const words = fold(filter).split(/\s+/).filter(Boolean);
  return (...parts) => { const text = fold(parts.filter(Boolean).join(" ")); return words.every((w) => text.includes(w)); };
}

/** The visits with this thread's at the front. */
export const visited = (visits, id) => [id, ...visits.filter((v) => v !== id)].slice(0, 60);

/** Threads by your last visit, the one you are on first; those you never opened follow, latest news first. */
export function recents(rows, visits) {
  const at = new Map(visits.map((id, i) => [id, i]));
  const rank = (r) => (r.focused ? -1 : at.get(r.id) ?? visits.length);
  return [...rows].sort((a, b) => rank(a) - rank(b) || byAge(-1)(a, b));
}

/** The thread to go to next: what needs you, then what finished, after the one shown. */
export function nextUp(rows) {
  const line = arrange(rows).filter((g) => g.id === "needs" || g.id === "finished").flatMap((g) => g.rows);
  const here = line.findIndex((r) => r.focused);
  return line[(here + 1) % line.length] && line.length > (here >= 0 ? 1 : 0) ? line[(here + 1) % line.length] : null;
}

export function age(ms) {
  if (!(ms >= MIN)) return "now";
  if (ms < HOUR) return `${Math.floor(ms / MIN)}m`;
  return ms < DAY ? `${Math.floor(ms / HOUR)}h` : `${Math.floor(ms / DAY)}d`;
}

export const tokens = (n) => (n >= 999500 ? `${(n / 1e6).toFixed(1)}M` : `${Math.round(n / 1000)}k`);

/** Text cut at a word to about `max` characters. */
export function fit(text, max) {
  if (text.length <= max) return text;
  const cut = text.slice(0, max - 1);
  const word = cut.lastIndexOf(" ");
  return `${(word > max * 0.6 ? cut.slice(0, word) : cut).replace(/[\s,.;:–-]+$/, "")}…`;
}

/** How much of a quota window has passed (0..1): what even use would have spent by now. */
export function pace(meter, now) {
  if (!meter.resets) return null;
  const length = meter.length ?? (/^(5h|session|se)/i.test(meter.label) ? 5 * HOUR : 7 * DAY);
  return Math.max(0, Math.min(1, 1 - (meter.resets - now) / length));
}

const EFFORT = /-(?:minimal|low|medium|high|xhigh|max)$/;
/** "claude-opus-5-6[1m]" -> "Opus 5.6", "gpt-6.3-astra" -> "GPT-6.3 Astra", "gemini-4-neon-high" -> "Gemini 4 Neon". */
export function modelName(id) {
  const m = /claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?!\d)/.exec(id ?? "");
  if (m) return `${m[1][0].toUpperCase()}${m[1].slice(1)} ${m[2]}${m[3] ? `.${m[3]}` : ""}`;
  return (id ?? "").replace(EFFORT, "").split("-").filter(Boolean).map((w) => w[0].toUpperCase() + w.slice(1)).join(" ").replace(/^Gpt /, "GPT-") || null;
}
