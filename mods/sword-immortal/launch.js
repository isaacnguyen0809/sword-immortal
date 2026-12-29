// The launcher: start an agent where you work most lately or in any other project, or pick a closed session up again.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { home, knownAgents, layoutOptions, notify, panes, pickFolder, run, spaces, terminals } from "herdr";
import { another, command, first, round, skipping } from "./agents.js";
import { homeOf, lastIn, nameFor, offer } from "./folders.js";
import { Pick, box } from "./pick.js";
import { announce, facts, peek } from "./store.js";
import { age, apart, matcher, whole } from "./threads.js";
import { MONO, TITLE, art, badge, icon, recall, remember, spaceKite } from "./ui.js";

export const openLauncher = () => box("launch", 590);

const short = (path) => (path === home() ? "~" : path.startsWith(`${home()}/`) ? `~${path.slice(home().length)}` : path);

let last = { folders: [], others: [], sessions: [], roots: new Set() }; // shown at once while the list is read again; roots: every known checkout
/** Read the histories, and which agents are here. The header does this once at the start, so the first opening has something to show. */
export async function reread() {
  meet(); // not awaited: it asks a login shell, which can take a second
  const { folders, others, sessions } = await peek({ launch: true }, 15000);
  const placed = (f) => ({ ...f, kind: "folder", id: f.path, place: short(f.path) });
  const roots = new Set([...folders, ...others, ...sessions].map((f) => f.top).filter(Boolean));
  last = { folders: folders.map(placed), others: others.map(placed), sessions: sessions.map((s) => ({ ...s, kind: "session" })), roots };
}

const CLAUDE = { key: "claude", name: "Claude Code", icon: "icons/claude.svg", tint: false, run: ["claude"] };
/** The agents on this Mac that Herdr can start, those you pick most first. Until it has said which: the ones it told of last time. */
export const installed = () => recall("agents", [CLAUDE]);
async function meet() {
  try {
    const here = (await knownAgents()).filter((a) => a.installed).map(({ key, name, icon, tint, run }) => ({ key, name, icon, tint, run }));
    if (here.length && JSON.stringify(here) !== JSON.stringify(installed())) { remember("agents", here); announce(); }
  } catch { /* the shell didn't answer: those of last time have to do */ }
}

// New sessions start the way the agent's running ones were started; as they come until one has been seen.
function argv(agent, session = null) {
  let skips = false;
  if (layoutOptions().skips === true) { // only a person who switched it on in Settings gets more
    const now = skipping(agent, terminals()), kept = recall(`skips.${agent.key}`, false);
    if (now !== null && now !== kept) remember(`skips.${agent.key}`, now);
    skips = now ?? kept;
  }
  return command(agent, { skips, session });
}

/** Who starts in a folder: the agent you chose, else the one you used there last, else the one you used last anywhere. */
const starter = (folder, chosen = null) => first(installed(), chosen, folder && lastIn(folder, last.folders, last.roots), lastIn(null, last.folders, last.roots));

/** A new session in a space, where its first terminal works: the agent of the thread there that changed last. `rows`: those of the space. */
export function beginner(space, rows) {
  const near = panes().find((p) => p.cwd && space.tabs.some((tab) => tab.id === p.tab));
  const folder = near?.cwd ?? space.folder;
  const latest = rows.filter((r) => !r.id.startsWith("tab:")).reduce((a, b) => (a && a.since >= b.since ? a : b), null);
  const agent = starter(folder, latest?.program.key);
  return { name: agent.name, begin: () => run("tab.new", { space: space.id, folder, argv: argv(agent) }) };
}

const spaceOf = (folder) => homeOf(folder, panes(), spaces(), last.roots);

// A space of its own. The folder is on this Mac, also while a space of another machine shows. Herdr knows how to call the home folder.
const open = (folder, argv) => run("space.new", { machine: "", folder, ...(folder === home() ? {} : { name: nameFor(folder, spaces(), last.roots) }), ...(argv ? { argv } : {}) });

function start(folder, argv) {
  const space = spaceOf(folder);
  if (space) run("tab.new", { space: space.id, folder, ...(argv ? { argv } : {}) });
  else open(folder, argv);
}

/** A new space for a folder you choose in macOS's own dialog, also when that folder is open in another one. */
export async function newSpace(shell = false, chosen = null) {
  try {
    const folder = await pickFolder({ prompt: "New Workspace" });
    if (folder) open(folder, shell ? null : argv(starter(folder, chosen)));
  } catch (e) {
    notify({ title: "The folder dialog didn't open", body: String(e?.message ?? e), level: "error" });
  }
}

const NEW = { kind: "new", id: "new" };

export class Launch extends Pick {
  constructor(cx) {
    super(cx, "launch", "A folder to start in, or a session to pick up");
    this.failed = null;
    this.agent = null; // the one chosen with Tab, for every folder
    this.at = this.first(this.items());
    cx.spawn(async (cx) => {
      const early = this.items().length === 1; // nothing was read yet, so nothing but NEW could be picked
      try { await reread(); } catch (e) { this.failed = String(e?.message ?? e); }
      this.read = true;
      if (early) this.at = this.first(this.items());
      cx.notify();
    });
  }

  items() {
    const match = matcher(this.filter), typed = Boolean(this.filter.trim());
    const folders = offer(last.folders, last.others, this.filter).slice(0, typed ? 10 : 7);
    const running = new Set(Object.values(facts()).map((f) => f.session)); // some may have opened since that read
    const sessions = last.sessions.filter((s) => !running.has(s.id) && this.known(s.agent) && match(s.title, s.repo, s.prompt)).slice(0, typed ? 20 : 9);
    return typed ? [...folders, ...sessions, NEW] : [NEW, ...folders, ...sessions];
  }

  known(key) { return installed().find((a) => a.key === key); }

  /** Another agent for the folders, counted from this one or the picked one. A session stays with the one it was made with. */
  turn(by, folder = this.picked()) {
    const start = starter(folder).key;
    this.agent = another(round(installed(), start, [...last.folders, ...last.sessions]), this.agent ?? start, by).key;
  }

  picked() { const on = this.items()[this.at]; return on?.kind === "folder" ? on.path : null; }

  // Enter goes on starting where you worked most, not on the way out to other folders above it.
  first(items) { return items.length > 1 && items[0] === NEW ? 1 : 0; }

  sections(items) {
    const some = (kind, label) => ({ label, items: items.filter((i) => i.kind === kind) });
    const who = new Set(items.filter((i) => i.kind === "folder").map((i) => starter(i.path, this.agent).name));
    const found = [some("folder", who.size === 1 ? `Start ${[...who][0]} in` : "Start in"), some("session", "Pick up again")];
    return items[0] === NEW ? [some("new", null), ...found] : [...found, some("new", null)];
  }

  choose(item, { cmd, shift }) {
    this.leave();
    if (item === NEW) { newSpace(cmd, this.agent); return; }
    const put = shift ? open : start;
    if (item.kind === "folder") put(item.path, cmd ? null : argv(starter(item.path, this.agent)));
    else put(item.cwd, argv(this.known(item.agent), item.id));
  }

  row(t, item, lit, now) {
    const sign = (name, size) => h_flex().w(16).flex_none().justify_center().text_color(lit ? t.foreground : t.dim).child(icon(name, size));
    const title = (text, most) => div().flex_none().max_w(most).truncate().text_size(13).font_family(TITLE).text_color(t.foreground).child(text);
    const place = (text) => div().flex_1().min_w(0).truncate().text_size(12).text_color(t.dim).child(text);
    const since = div().w(28).flex_none().text_right().font_family(MONO).text_size(10.5).text_color(t.dim).child(item.at ? age(now - item.at) : "");
    // With one agent there is nothing to tell apart.
    const several = installed().length > 1;
    const who = (folder) => { const agent = starter(folder, this.agent); return h_flex().id(`who-${item.id}`).w(16).flex_none().justify_center().tooltip(`${agent.name} starts. Click for another.`).on_mouse_down("left", (_e, cx) => cx.stop_propagation()).on_click((_e, cx) => { cx.stop_propagation(); this.turn(1, folder); cx.notify(); }).child(badge(t, agent, 14)); };
    if (item === NEW) return [sign("kite-new", 17), title("New workspace…", 220), place("Choose any folder on this Mac"), ...(several ? [who(null), div().w(162).flex_none()] : [])];
    if (item.kind === "session") return [several ? h_flex().w(16).flex_none().justify_center().child(badge(t, this.known(item.agent), 14)) : sign("clock", 14), title(item.title, 380), place(item.repo), since];
    // What Enter starts, and where: in the space that has this folder open, or a new one.
    const space = spaceOf(item.path);
    return [
      sign(item.top === item.path ? "branch" : "folder", 14), title(item.name, 220), place(item.place), ...(several ? [who(item.path)] : []),
      h_flex().w(several ? 124 : 140).flex_none().gap(6).items_center().text_size(12).text_color(space ? t.muted : t.dim)
        .child(space ? spaceKite(space.id, 17) : icon("kite-new", 17)).child(div().min_w(0).truncate().child(space ? whole(space.name, apart(spaces(), panes())[space.id]) : "new workspace")),
      since,
    ];
  }

  // A kite going up at the far end of the sky.
  view(_t, _items, look) { return [image(art(`kite-diamond-${look === "dark" ? "ochre" : "vermilion"}-${look}-l`)).absolute().left(30).top(-28).w(132).h(132)]; }

  hints() { return [["↵", "open"], ...(installed().length > 1 ? [["tab", "another agent"]] : []), ["⇧↵", "in a workspace of its own"], ["⌘↵", "a shell instead"], ["esc", "close"]]; }

  empty(items) {
    if (items.length > 1) return null;
    return this.failed ? `Couldn't read your history: ${this.failed}` : this.filter ? "Nothing matches that." : this.read ? "No folders or sessions in your history yet." : "Reading your history…";
  }
}
