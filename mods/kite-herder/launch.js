// The launcher: start Claude where you work most lately or in any other project, or pick a closed session up again.

import { div, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { home, layoutOptions, notify, panes, pickFolder, run, spaces, terminals } from "herdr";
import { homeOf, nameFor, offer } from "./folders.js";
import { Pick, box } from "./pick.js";
import { facts, peek } from "./store.js";
import { age, apart, matcher, whole } from "./threads.js";
import { MONO, TITLE, art, icon, recall, remember, spaceKite } from "./ui.js";

export const openLauncher = () => box("launch", 590);

const short = (path) => (path === home() ? "~" : path.startsWith(`${home()}/`) ? `~${path.slice(home().length)}` : path);

let last = { folders: [], others: [], sessions: [], roots: new Set() }; // shown at once while the list is read again; roots: every known checkout
/** Read the history. The header does this once at the start, so the first opening has something to show. */
export async function reread() {
  const { folders, others, sessions } = await peek({ launch: true }, 15000);
  const placed = (f) => ({ ...f, kind: "folder", id: f.path, place: short(f.path) });
  const roots = new Set([...folders, ...others, ...sessions].map((f) => f.top).filter(Boolean));
  last = { folders: folders.map(placed), others: others.map(placed), sessions: sessions.map((s) => ({ ...s, kind: "session" })), roots };
}

// New sessions start the way the running ones were started; plain `claude` until one has been seen.
const FLAG = "--dangerously-skip-permissions";
export function claude() {
  const running = terminals().filter((t) => t.state === "live" && t.report?.app === "claude-code" && Array.isArray(t.foreground?.argv) && t.foreground.name === "claude");
  if (layoutOptions().skips !== true) return ["claude"]; // only a person who switched it on in Settings gets more
  const skips = running.length ? running.filter((t) => t.foreground.argv.includes(FLAG)).length * 2 > running.length : recall("skips", false);
  if (running.length && skips !== recall("skips", false)) remember("skips", skips);
  return skips ? ["claude", FLAG] : ["claude"];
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
export async function newSpace(shell = false) {
  try {
    const folder = await pickFolder({ prompt: "New Workspace" });
    if (folder) open(folder, shell ? null : claude());
  } catch (e) {
    notify({ title: "The folder dialog didn't open", body: String(e?.message ?? e), level: "error" });
  }
}

const NEW = { kind: "new", id: "new" };

export class Launch extends Pick {
  constructor(cx) {
    super(cx, "launch", "A folder to start in, or a session to pick up");
    this.failed = null;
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
    const sessions = last.sessions.filter((s) => !running.has(s.id) && match(s.title, s.repo, s.prompt)).slice(0, typed ? 20 : 9);
    return typed ? [...folders, ...sessions, NEW] : [NEW, ...folders, ...sessions];
  }

  // Enter goes on starting where you worked most, not on the way out to other folders above it.
  first(items) { return items.length > 1 && items[0] === NEW ? 1 : 0; }

  sections(items) {
    const some = (kind, label) => ({ label, items: items.filter((i) => i.kind === kind) });
    const found = [some("folder", "Start Claude in"), some("session", "Pick up again")];
    return items[0] === NEW ? [some("new", null), ...found] : [...found, some("new", null)];
  }

  choose(item, { cmd, shift }) {
    this.leave();
    if (item === NEW) { newSpace(cmd); return; }
    const put = shift ? open : start;
    if (item.kind === "folder") put(item.path, cmd ? null : claude());
    else put(item.cwd, [...claude(), "--resume", item.id]);
  }

  row(t, item, lit, now) {
    const sign = (name, size) => h_flex().w(16).flex_none().justify_center().text_color(lit ? t.foreground : t.dim).child(icon(name, size));
    const title = (text, most) => div().flex_none().max_w(most).truncate().text_size(13).font_family(TITLE).text_color(t.foreground).child(text);
    const place = (text) => div().flex_1().min_w(0).truncate().text_size(12).text_color(t.dim).child(text);
    const since = div().w(28).flex_none().text_right().font_family(MONO).text_size(10.5).text_color(t.dim).child(item.at ? age(now - item.at) : "");
    if (item === NEW) return [sign("kite-new", 17), title("New workspace…", 220), place("Choose any folder on this Mac")];
    if (item.kind === "session") return [sign("clock", 14), title(item.title, 380), place(item.repo), since];
    // Where Enter takes it: into the space that has this folder open, or a new one.
    const space = spaceOf(item.path);
    return [
      sign(item.top === item.path ? "branch" : "folder", 14), title(item.name, 220), place(item.place),
      h_flex().w(140).flex_none().gap(6).items_center().text_size(12).text_color(space ? t.muted : t.dim)
        .child(space ? spaceKite(space.id, 17) : icon("kite-new", 17)).child(div().min_w(0).truncate().child(space ? whole(space.name, apart(spaces(), panes())[space.id]) : "new workspace")),
      since,
    ];
  }

  // A kite going up at the far end of the sky.
  view(_t, _items, look) { return [image(art(`kite-carp-${look === "dark" ? "ochre" : "vermilion"}-${look}-l`)).absolute().left(44).top(4).w(115).h(75)]; }

  hints() { return [["↵", "open"], ["⇧↵", "in a workspace of its own"], ["⌘↵", "a shell instead"], ["esc", "close"]]; }

  empty(items) {
    if (items.length > 1) return null;
    return this.failed ? `Couldn't read your history: ${this.failed}` : this.filter ? "Nothing matches that." : this.read ? "No folders or sessions in your Claude history yet." : "Reading your history…";
  }
}
