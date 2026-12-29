// bun test window.test.js - the parts that need Herdr, against a stand-in for it: what they show and what they run.
import { beforeEach, expect, mock, setSystemTime, test } from "bun:test";
import { readFileSync } from "node:fs";

const world = { shared: {}, ran: [], typed: "", known: [], options: {}, agents: [], terminals: [], panes: [], spaces: [], peek: {}, closed: [], ticks: [], dark: true, turned: [] };

// An element that takes any call and remembers what is in it.
const element = () => {
  const self = { kids: [], on: {}, does: {}, at: {}, file: null, tip: null, name: null, color: null };
  const me = new Proxy(self, { get: (t, key) => key in t ? t[key] : (...given) => {
    if (key === "child") t.kids.push(given[0]);
    else if (key === "children") t.kids.push(...given[0]);
    else if (key === "when") { if (given[0]) given[1](me); }
    else if (key === "tooltip") t.tip = given[0];
    else if (key === "id") t.name = given[0];
    else if (key === "text_color") t.color = given[0];
    else if (key === "on_action") t.does[given[0]] = given[1];
    else if (["left", "top", "w", "h", "size_full"].includes(key)) t.at[key] = given[0] ?? true;
    else if (key === "loop" && given[0] === "left") t.at.sways = given[1];
    else if (String(key).startsWith("on_")) t.on[key] = given.at(-1);
    return me;
  } });
  return me;
};
const drawn = (path) => { const e = element(); e.file = path.split("/").pop(); e.kids.push(`<${e.file}>`); return e; };
const all = (e) => (e && typeof e === "object" ? [e, ...e.kids.flatMap(all)] : []);
const texts = (e) => (typeof e === "string" ? [e] : e && typeof e === "object" ? e.kids.flatMap(texts) : []);
const find = (e, name) => all(e).find((x) => x.name === name);
// Every picture in it with its place across the window; one that drifts, where it is farthest to the left.
const pictures = (e, x = 0, y = 0, w = null, h = null) => {
  if (!e || typeof e !== "object") return [];
  const { left = 0, top = 0, sways, size_full } = e.at, box = [x + (sways ? sways.from : left), y + top, e.at.w ?? (size_full ? w : null), e.at.h ?? (size_full ? h : null)];
  return [...(e.file ? [{ file: e.file, x: box[0], y: box[1], w: box[2], h: box[3] }] : []), ...e.kids.flatMap((kid) => pictures(kid, ...box))];
};
const ZOOMS = Array.from({ length: 26 }, (_, i) => (i + 5) / 10).flatMap((z) => [z, z * 2]); // on a plain screen and on a Retina one
// How much of a picture's width is left empty on a screen: Herdr rounds its box to whole px and fits the picture into that as a whole.
const empty = ({ y, w, h }, shape, px) => w * px - Math.min(w * px, (Math.round((y + h) * px) - Math.round(y * px)) * shape);

const path = () => ({ move_to() {}, arc_to() {}, build() {}, add_polygon() { return this; } });
mock.module("gpui-kit", () => ({ div: element, image: drawn, svg: drawn, View: class {}, PathBuilder: { stroke: path, fill: path }, Background: { linear_gradient() {} } }));
mock.module("gpui-base", () => ({ h_flex: element, v_flex: element, Input: { new: element }, TextView: { markdown: () => element().id("answer") }, ScrollHandle: { new: () => ({ scroll_to_item() {} }) }, InputState: { new: () => ({ on() {}, focus() {}, value: () => world.typed }) } }));
mock.module("herdr", () => ({
  agents: () => world.agents, terminals: () => world.terminals, panes: () => world.panes, spaces: () => world.spaces,
  shared: (key) => world.shared[key], setShared: (key, value) => { world.shared[key] = value; }, layoutOptions: () => world.options, settings: () => ({ dark: world.dark }),
  run: (...call) => { world.ran.push(call); }, home: () => "/me", appHome: () => "/me/herdr", checking: () => false, props: () => ({ overlay: 1 }), theme: () => new Proxy({}, { get: (_t, key) => (key === "muted" ? "#888888" : "#000000") }),
  exec: async (_shell, argv) => {
    if (argv[3].endsWith("/appearance.py")) { world.turned.push(argv.at(-1)); world.dark = argv.at(-1) === "dark"; }
    return { code: 0, stdout: JSON.stringify(world.peek), stderr: "" };
  },
  knownAgents: async () => world.known, pickFolder: async () => "/me/new", window: () => ({ visible: true, active: true }),
  keys: () => [], layout: () => ({}), openOverlay() {}, closeOverlay: (id) => { world.closed.push(id); }, notify() {}, setAgentOrder() {}, playSound() {}, setBadge() {}, nextCommand() {},
}));
globalThis.window = { paint_path: element };

const { Launch, reread } = await import("./launch.js");
const { List } = await import("./side.js");
const { Recent } = await import("./recent.js");
const { Foot } = await import("./foot.js");
const { Card } = await import("./card.js");
const { AIR, WIDE, across } = await import("./look.js");
const { says } = await import("./land.js");
const { Sky } = await import("./sky.js");
const store = await import("./store.js");
const bindings = [];
const cx = { focus_handle() {}, notify() {}, stop_propagation() {}, bind_keys: (list) => bindings.push(...list), spawn: (f) => f(cx), timer: { every: (_ms, f) => { world.ticks.push(f); }, after() {} } };
const settle = () => new Promise((done) => setTimeout(done, 5));

const ONE = { key: "claude", name: "Claude Code", icon: "icons/claude.svg", tint: false, run: ["claude"], installed: true };
const TWO = { key: "codex", name: "Codex", icon: "icons/codex.svg", tint: false, run: ["codex", "--no-daemon"], installed: true };
const THREE = { key: "antigravity", name: "Antigravity", icon: "icons/antigravity.svg", tint: false, run: ["agy"], installed: true };
const lately = {
  folders: [["/code/shop", 5, "codex"], ["/code/blog", 9, "claude"], ["/code/map", 3, "gone"]].map(([path, at, agent]) => ({ path, name: path.split("/").pop(), at, agent, top: path })), others: [],
  sessions: [{ id: "s1", agent: "codex", cwd: "/code/shop", title: "Fix the queue", repo: "shop", at: 5 }, { id: "s2", agent: "antigravity", cwd: "/code/blog", title: "Draw the map", repo: "blog", at: 4 }, { id: "s3", agent: "claude", cwd: "/code/blog", title: "Write the notes", repo: "blog", at: 3 }],
};

const thread = (id, program, more = {}) => {
  const { space = "sp1", focused = false, facts, ...a } = more;
  world.agents.push({ address: id, pane: `p${id}`, tab: `tab-${id}`, space, space_name: space, status: "idle", since: Date.now() - 60000, title: "", pane_name: null, program, focused, ...a });
  world.terminals.push({ address: id, state: "live", cwd: "/code/shop", title: "", program, report: { app: program.key }, foreground: { pid: 7, name: program.run[0], argv: program.run, cwd: "/code/shop" } });
  world.panes.push({ pane: `p${id}`, terminal: id, tab: `tab-${id}`, cwd: "/code/shop", branch: "main", focused, program });
  if (!world.spaces.some((s) => s.id === space)) world.spaces.push({ id: space, name: space, machine: null, folder: "/code/shop", index: 1, tabs: [] });
  world.spaces.find((s) => s.id === space).tabs.push({ id: `tab-${id}`, name: "1" });
};

beforeEach(() => Object.assign(world, { shared: {}, ran: [], typed: "", known: [ONE, TWO, THREE, { ...ONE, key: "amp", installed: false }], options: { sky: "off" }, agents: [], terminals: [], panes: [], spaces: [], peek: lately }));

async function launcher() { await reread(); await settle(); const box = new Launch(cx); await settle(); box.render(); return box; }
const shown = (box, id) => texts(find(box.render(), `pick-${id}`));
const started = (box, id, how = {}) => { world.ran = []; box.choose(box.items().find((i) => i.id === id), how); return world.ran[0]?.[1].argv?.join(" "); };

test("a folder starts the agent used there last, and Tab changes it for all", async () => {
  const box = await launcher();
  expect(["/code/shop", "/code/blog", "/code/map"].map((id) => started(box, id))).toEqual(["codex --no-daemon", "claude", "claude"]); // the last one is gone from this Mac: the one used last anywhere
  expect(shown(box, "/code/shop")).toContain("<codex.svg>");
  expect(texts(box.render())).toContain("Start in");
  box.at = box.items().findIndex((i) => i.id === "/code/shop");
  box.turn(1);
  expect(["/code/shop", "/code/blog"].map((id) => started(box, id))).toEqual(["claude", "claude"]);
  expect(texts(box.render())).toContain("Start Claude Code in");
  box.turn(1);
  expect(started(box, "/code/shop")).toBe("agy");
  box.turn(-1); box.turn(-1);
  expect(started(box, "/code/shop")).toBe("codex --no-daemon");
  expect(started(box, "/code/shop", { cmd: true })).toBeUndefined(); // a shell
  started(box, "new"); await settle();
  expect([world.ran[0][0], world.ran[0][1].argv.join(" ")]).toEqual(["space.new", "codex --no-daemon"]);
});

test("Tab is bound once, and only inside a box", async () => {
  const box = await launcher();
  await launcher();
  expect(bindings.map((b) => [b.keystroke, b.context])).toEqual([["tab", "SwordPick"], ["shift-tab", "SwordPick"]]);
  const press = (box, keystroke) => box.render().does[bindings.find((b) => b.keystroke === keystroke).action]({}, cx);
  box.at = box.items().findIndex((i) => i.id === "/code/shop");
  press(box, "tab");
  expect(box.agent).toBe("claude");
  press(box, "shift-tab");
  expect(box.agent).toBe("codex");
  thread("t1", ONE); thread("t2", TWO);
  const recent = new Recent(cx);
  press(recent, "tab");
  expect(recent.at).toBe(1); // where there is nothing to choose, the next row
});

test("a click on a folder's icon changes that one's agent, also when another row is picked", async () => {
  world.known = [ONE, { ...ONE, key: "pi", name: "Pi", run: ["pi"] }, TWO, THREE];
  const box = await launcher();
  box.at = box.items().findIndex((i) => i.id === "/code/blog"); // Claude's
  const click = (id) => find(box.render(), `who-${id}`).on.on_click({}, cx);
  click("/code/shop"); // Codex's
  expect(started(box, "/code/shop")).toBe("claude");
  const went = [1, 2, 3, 4].map(() => { click("/code/blog"); return box.agent; });
  expect(went).toEqual(["codex", "antigravity", "pi", "claude"]); // those used last come before the one never used
});

test("a session is picked up by the agent it was made with, whatever Tab says", async () => {
  const box = await launcher();
  box.turn(1);
  expect(["s1", "s2", "s3"].map((id) => started(box, id))).toEqual(["codex --no-daemon resume s1", "agy --conversation s2", "claude --resume s3"]);
  expect(["s1", "s2"].map((id) => shown(box, id)[0])).toEqual(["<codex.svg>", "<antigravity.svg>"]);
});

test("with one agent the box is as plain as before", async () => {
  world.known = [ONE, { ...TWO, installed: false }];
  const box = await launcher();
  expect(texts(box.render())).toContain("Start Claude Code in");
  expect(texts(box.render()).join(" ")).not.toMatch(/another agent|codex|<claude/);
  expect(box.items().filter((i) => i.kind === "session").map((s) => s.id)).toEqual(["s3"]); // the others can't be picked up here
});

test("asking is skipped only when that is switched on, and by each agent for itself", async () => {
  thread("t1", TWO); thread("t2", ONE);
  world.terminals[0].foreground.argv = ["codex", "--dangerously-bypass-approvals-and-sandbox"];
  const box = await launcher();
  expect(["/code/shop", "/code/blog"].map((id) => started(box, id))).toEqual(["codex --no-daemon", "claude"]);
  world.options = { skips: true };
  expect(["/code/shop", "/code/blog"].map((id) => started(box, id))).toEqual(["codex --no-daemon --dangerously-bypass-approvals-and-sandbox", "claude"]);
  world.terminals = [];
  expect(started(box, "s1")).toBe("codex --no-daemon --dangerously-bypass-approvals-and-sandbox resume s1"); // remembered
});

test("the list tells the agents apart once there are two, and a card's plus goes on with the last", async () => {
  await reread(); await settle();
  thread("t1", ONE, { title: "Write the notes", since: Date.now() - 9000 });
  const list = new List(cx);
  expect(texts(find(list.render(cx), "row-t1"))).not.toContain("<claude.svg>");
  thread("t2", TWO, { title: "⠙ Fix the queue | shop", since: Date.now() - 4000 });
  thread("t3", THREE, { space: "sp2" });
  const page = list.render(cx);
  expect(["t1", "t2", "t3"].map((id) => texts(find(page, `row-${id}`)).filter((x) => /claude|codex|anti/.test(x)))).toEqual([["<claude.svg>"], ["<codex.svg>"], ["<antigravity.svg>"]]);
  expect(texts(find(page, "row-t2"))).toContain("Fix the queue");
  expect(["sp1", "sp2"].map((id) => find(page, `space-new-${id}`).tip)).toEqual(["New Codex session in sp1", "New Antigravity session in sp2"]);
  find(page, "space-new-sp1").on.on_click({}, { stop_propagation() {} });
  expect(world.ran.at(-1)).toEqual(["tab.new", { space: "sp1", folder: "/code/shop", argv: ["codex", "--no-daemon"] }]);
});

test("under the pointer buttons take the place of the time, and of the sign where there are two", async () => {
  await reread(); await settle();
  thread("t1", ONE); thread("t2", TWO);
  world.peek = { threads: { t2: { sig: "s", session: "s2", crew: [], repo: { name: "shop", path: "/code/shop" }, asks: "Which one?", answer: "There are two. Which one?" } }, quota: {} };
  await store.refresh();
  const list = new List(cx), over = (id, at = id) => { store.pointer.row = at; const row = find(list.render(cx), `row-${id}`); return ["agent", "clear", "close"].filter((name) => find(row, `${name}-${id}`)); };
  expect([over("t1"), over("t2"), over("t2", null)]).toEqual([["agent", "close"], ["clear", "close"], ["agent"]]);
});

test("the rings follow the thread in front", async () => {
  await reread(); await settle();
  thread("t1", ONE); thread("t2", TWO); thread("t3", THREE);
  const wk = (percent) => ({ at: Date.now(), meters: [{ label: "wk", percent, resets: Date.now() + 9e7 }] });
  world.peek = { threads: {}, quota: { claude: wk(11), codex: wk(22) } };
  await store.refresh();
  const foot = new Foot(cx), rows = store.rows(), ring = () => { const g = find(foot.render(cx), "gauge-quota-wk"); return [...texts(g), g.tip.split(" · ")[0]]; };
  const visit = (id) => { store.visit(rows.find((r) => r.id === id)); return ring(); };
  expect(visit("t2")).toEqual(["22", "<codex.svg>", "Week", "Codex"]);
  expect(visit("t3")).toEqual(["22", "<codex.svg>", "Week", "Codex"]); // agy tells none: whose it is stands beside it
  expect(visit("t1")).toEqual(["11", "<claude.svg>", "Week", "Claude Code"]);
  store.visit({ id: "tab:x", program: { key: "shell" } });
  expect(ring()[0]).toBe("11");
});

test("the card doesn't pass off an old answer as one to the new question", async () => {
  await reread(); await settle();
  thread("t1", TWO, { since: Date.now() - 5000 });
  const card = async (more) => {
    world.peek = { threads: { t1: { sig: "s", session: "s1", crew: [], repo: { name: "shop", path: "/code/shop" }, prompt: "Fix it", answer: "All read.", model: "gpt-6.3-astra", context: 31000, ...more } }, quota: {} };
    await store.refresh();
    store.look("t1");
    const drawn = new Card(cx).render();
    return [...texts(drawn), find(drawn, "answer").color === "#888888" ? "in grey" : "in full"];
  };
  expect(await card({ unanswered: false })).toEqual(expect.arrayContaining(["GPT-6.3 Astra", "31k context", "just now", "You asked: Fix it"]));
  expect((await card({ unanswered: false })).slice(-1)).toEqual(["in full"]);
  expect(await card({ unanswered: false })).not.toContain("No answer yet. Before that it said:");
  expect((await card({ unanswered: true })).slice(-2)).toEqual(["No answer yet. Before that it said:", "in grey"]);
  store.look(null);
});

test("the quick look of a kite is centered on it, and all of it stays in the window", () => {
  expect(across(700, 1400) + WIDE / 2).toBe(700);
  for (const width of [1400, 900]) for (const kite of [0, 40, width - 40, width]) {
    const left = across(kite, width);
    expect(left - AIR).toBeGreaterThanOrEqual(0); // the clear room that its shadow needs, too
    expect(left + WIDE + AIR).toBeLessThanOrEqual(width);
  }
  expect(across(300, 500)).toBe(AIR); // a window narrower than the card: its beginning shows
});

test("the theme turns with the sun, once each time, and what you choose in between holds", async () => {
  Object.assign(world, { dark: true, turned: [] });
  const at = async (day, hour, minute = 0) => { setSystemTime(new Date(2026, 11, day, hour, minute)); store.tick(cx); await settle(); return world.turned.splice(0).join(); };
  try {
    expect(await at(29, 10)).toBe(""); // switched off
    world.options = { daylight: true };
    expect(await at(29, 10, 1)).toBe("light"); // switched on: at once
    expect(await at(29, 10, 2)).toBe("");
    world.dark = true; // chosen by hand
    expect(await at(29, 17)).toBe("");
    expect(await at(29, 17, 40)).toBe(""); // sunset, and it is dark already
    world.dark = false;
    expect([await at(29, 23, 59), await at(30, 0, 1), await at(30, 6)]).toEqual(["", "", ""]); // midnight is no turn of the sun
    expect(await at(30, 7)).toBe("");
    expect(await at(30, 18)).toBe("dark");
    expect(await at(31, 12)).toBe("light"); // this Mac slept through the sunrise
    world.options = {}; world.dark = true;
    expect(await at(31, 13)).toBe("");
    world.options = { daylight: true };
    expect(await at(31, 14)).toBe("light"); // off and on again
  } finally { setSystemTime(); world.dark = true; }
});

test("a wide window shows more of the land, not a larger one", () => {
  const pixels = (file) => { const png = readFileSync(`${import.meta.dir}/art/${file}`); return png.readUInt32BE(16) / png.readUInt32BE(20); };
  world.options = {};
  setSystemTime(new Date(2026, 11, 29, 8)); // the light of the dawn is giving way to the day's
  try {
    for (const width of [1100, 1636, 2400, 2560, 3127, 5120, 7000]) for (const dark of [true, false]) {
      world.dark = dark;
      const look = dark ? "dark" : "light", sky = new Sky(cx);
      Object.assign(sky, { width, clouds: true });
      const calm = pictures(sky.render(cx));
      Object.assign(sky, { level: 2, clouds: true });
      sky.rain.items = [{ key: "shower", going: false }];
      const seen = [...calm, ...pictures(sky.storm(look, true)), ...sky.falling(look).flatMap((e) => pictures(e))];
      for (const p of seen.filter((p) => p.w)) expect([p.file, Math.abs(p.w / p.h / pixels(p.file) - 1) < 0.03]).toEqual([p.file, true]); // neither stretched nor cut
      for (const p of seen.filter((p) => /^(back|front|mist)-/.test(p.file))) for (const px of ZOOMS) expect([p.file, px, empty(p, pixels(p.file), px) < 0.5]).toEqual([p.file, px, true]); // no gap where two meet
      for (const kind of ["back-dawn", "back-day", "front-dawn", "front-day", "mist", "storm-back", "storm-front", "rain"]) {
        const row = seen.filter((p) => p.file.startsWith(`${kind}-${look}`)).sort((a, b) => a.x - b.x);
        let end = kind.startsWith("storm") ? 340 : 0; // no clouds over the herder
        for (const p of row) { expect(p.x).toBeLessThan(end + 0.01); end = Math.max(end, p.x + p.w); }
        expect([kind, width, end >= width]).toEqual([kind, width, true]);
      }
      expect(seen.some((p) => p.file.endsWith("-on.png"))).toBe(width > 2400); // others don't load what they never show
      for (const p of seen.filter((p) => /^(back|front)-/.test(p.file))) expect([p.file, p.file.endsWith("-on.png")]).toEqual([p.file, p.x > 0]); // one herder is enough
    }
  } finally { setSystemTime(); world.dark = true; }
});

test("the sun says how long a click on it holds", () => {
  const day = { body: { kind: "sun" }, rise: Date.parse("2026-12-29T06:32:00+07:00"), set: Date.parse("2026-12-29T17:23:00+07:00") };
  expect(says("light", day, 21, false)).toBe("Sunrise 6:32, sunset 17:23. Click for the dark theme");
  expect(says("light", day, 21, true)).toBe("Sunrise 6:32, sunset 17:23. Click for the dark theme until sunset");
  expect(says("dark", { ...day, body: { kind: "moon" } }, 21, true)).toEndWith("Click for the light theme until sunrise");
});

test("a quick look without a thread closes itself, instead of lying over the window unseen", () => {
  Object.assign(world, { closed: [], ticks: [] });
  thread("k1", ONE, { title: "Paint the kite" });
  store.look("k1");
  new Card(cx); const tick = world.ticks.at(-1);
  tick(); expect(world.closed).toEqual([]);
  world.agents = []; // its session ended while the pointer rested on it
  tick(); expect(world.closed).toEqual([1]);
  expect(store.looked()).toBe(null);
});
