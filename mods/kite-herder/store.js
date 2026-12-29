// What every part of the mod shares: facts about the sessions, read by peek.py.
// One module, several copies (sidebar, header, card): the header drives it with tick().

import { agents, appHome, exec, layoutOptions, notify, panes, setShared, settings, shared, spaces, terminals, window } from "herdr";
import { reap } from "./harvest.js";
import { asInHanoi, themeAt } from "./hours.js";
import { ID, own } from "./id.js";
import { assign, colored, spaceColorOf } from "./kites.js";
import { rowsFrom, visited } from "./threads.js";
import { brew, forecast } from "./weather.js";

const PYTHON = 'for p in /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do [ -x "$p" ] && exec "$p" -I -S "$@"; done; exit 127';
const EVERY = 20000; // while the window shows; a change of state is read at once
const BUSY = 8000; // while threads work: sub-agents come and go without a change of state
const SETTLE = 2500; // a turn's last lines can reach the file after its status does
const CLEARED = own("cleared");
const KITES = own("kites");
const VISITS = own("visits");
const HARVEST = own("harvest");
const TURNED = own("turned"); // the last turn of the sun the theme went along with
const COLORS = "space.colors"; // Herdr's own, so a space has one color in every layout

const WEATHER = 30000; // ms a reading of the gauges holds: with the sidebar hidden nobody reads them

const store = { sky: null, gauged: 0, said: "", facts: {}, quota: undefined, front: null, error: null, look: null, read: 0, marks: "", visible: false, recheck: 0, busy: false, again: false, waiting: [] };

/** Where the pointer is: a row, its card, or a space's name. The sky answers to it too. */
export const pointer = { row: null, card: false, space: null };

export const facts = () => store.facts;
export const quota = () => store.quota; // by agent, those that have one; undefined until the first reading
export const front = () => store.front; // the agent of the thread on screen, null for a shell
export const failure = () => store.error;
/** Whether the first reading is in. Before that every thread looks quiet, and what it brings is no news. */
export const informed = () => store.read > 0;
export const looked = () => store.look;
/** Whether the window was already on screen a moment ago: what changed before that is no news to anyone. */
export const awake = () => store.visible && window()?.visible === true;

/** The weather: 0 calm, 1 cloudy, 2 thunder, and what the clouds say. */
export const weather = () => (Date.now() - store.gauged < WEATHER ? store.sky.level : 0);
export const cloudsSay = () => store.said;
/** One more reading of this Mac's gauges. */
export function gauged(list, top) {
  const was = weather();
  store.sky = brew(store.sky, list);
  store.gauged = Date.now();
  store.said = forecast(store.sky.level, list, top);
  if (store.sky.level !== was) announce();
}

/** Resolves at the next change; each copy waits in a loop and redraws itself. */
export const changed = () => new Promise((resolve) => store.waiting.push(resolve));
export function announce() {
  const waiting = store.waiting;
  store.waiting = [];
  for (const resolve of waiting) resolve();
}
export function follow(cx) {
  cx.spawn(async (cx) => {
    for (;;) {
      await changed();
      cx.notify();
    }
  });
}

/** The thread the quick look shows, or null. */
export function look(id) {
  if (store.look === id) return;
  store.look = id;
  announce();
}

/** Run one of the mod's own scripts and answer what it prints. */
export async function python(script, args, timeout = 8000) {
  const r = await exec("/bin/sh", ["-c", PYTHON, "sh", `${appHome()}/mods/${ID}/${script}`, ...args], { timeout });
  if (r.code !== 0) throw new Error(r.stderr.trim().split("\n").pop() || `${script} exited with ${r.code}`);
  return r.stdout;
}
export const peek = async (request, timeout) => JSON.parse(await python("peek.py", [JSON.stringify(request)], timeout));

/** Herdr's own light or dark setting, the one in Settings > Look. */
export function turn(look, cx) {
  cx.spawn(async () => {
    try { await python("appearance.py", [`${appHome()}/settings.json`, look]); } catch (e) { notify({ title: "The sky wouldn't turn", body: String(e?.message ?? e), timeout: 5000 }); }
  });
}

// Light by day, dark by night: each sunrise and each sunset turns the theme once. What you choose in between holds until the next of them.
function followSun(cx) {
  if (layoutOptions().daylight !== true) { if (shared(TURNED)) setShared(TURNED, null); return; }
  const now = themeAt(asInHanoi(Date.now()));
  if (shared(TURNED) === now.turn) return;
  setShared(TURNED, now.turn);
  if ((settings().dark === true) !== (now.look === "dark")) turn(now.look, cx);
}

async function read() {
  const listed = new Map(agents().map((a) => [a.address, a]));
  const threads = {}, known = {}, marks = {};
  for (const t of terminals()) {
    const a = listed.get(t.address);
    // Another machine's sessions keep their files there.
    if (t.state !== "live" || !t.foreground?.pid || !a || t.address.includes("/")) continue;
    threads[t.address] = { agent: a.program.key, pid: t.foreground.pid, title: a.title, cwd: t.foreground.cwd ?? t.cwd, status: a.status };
    marks[t.address] = a.since;
    if (store.facts[t.address]) known[t.address] = store.facts[t.address].sig;
  }
  const got = await peek({ threads, known });
  const facts = {};
  for (const address of Object.keys(threads)) {
    const found = got.threads[address];
    if (found) facts[address] = { ...(found.same ? store.facts[address] : found), mark: marks[address] };
  }
  store.facts = facts;
  store.quota = got.quota;
}

export async function refresh() {
  if (store.busy) { store.again = true; return; }
  store.busy = true;
  try {
    do {
      store.again = false;
      await read();
    } while (store.again);
    store.error = null;
    const kept = harvest(), next = reap(kept, rows(), (space) => spaceColorOf(shared(COLORS) ?? {}, space), Date.now());
    if (next !== kept) setShared(HARVEST, next);
  } catch (e) {
    store.error = String(e?.message ?? e);
  } finally {
    store.busy = false;
    store.read = Date.now();
    announce();
  }
}

/** Once a second: read again when something changed state, the window came back, or it's time. */
export function tick(cx) {
  followSun(cx);
  const now = Date.now();
  const marks = agents().map((a) => `${a.address}:${a.since}`).join();
  const visible = Boolean(window()?.visible);
  const moved = marks !== store.marks;
  const back = visible && !store.visible;
  const settled = store.recheck > 0 && now >= store.recheck;
  store.marks = marks;
  store.visible = visible;
  if (moved) store.recheck = now + SETTLE;
  else if (settled) store.recheck = 0;
  // Every thread gets a kite the moment it is listed. An empty list is Herdr still connecting.
  if (agents().length) {
    const kept = kites(), next = assign(kept, rows());
    if (next !== kept) setShared(KITES, next);
    const worn = shared(COLORS) ?? {}, all = colored(worn, spaces());
    if (all !== worn) setShared(COLORS, all);
  }
  const every = agents().some((a) => a.status === "working") ? BUSY : EVERY;
  if (moved || back || settled || (visible && now - store.read > every)) cx.spawn(refresh);
}

/** What was finished today: `{ day, items }`, or null. */
export const harvest = () => shared(HARVEST) ?? null;

/** Which kite each thread flies: `{ [id]: { shape, slot } }`. */
export const kites = () => shared(KITES) ?? {};

export function rows() {
  return rowsFrom({ agents: agents(), terminals: terminals(), panes: panes(), spaces: spaces(), facts: store.facts, cleared: shared(CLEARED) ?? {}, now: Date.now() });
}

/** Threads by your last visit, latest first. */
export const visits = () => shared(VISITS) ?? [];
export function visit(row) {
  if (visits()[0] !== row.id) setShared(VISITS, visited(visits(), row.id));
  const agent = row.id.startsWith("tab:") ? null : row.program.key;
  if (store.front !== agent) { store.front = agent; announce(); }
}

/** Take a question off the list until the thread answers again. */
export function clear(row) {
  const live = new Set(agents().map((a) => a.address));
  const kept = Object.entries(shared(CLEARED) ?? {}).filter(([address]) => live.has(address));
  setShared(CLEARED, { ...Object.fromEntries(kept), [row.id]: row.key });
}
