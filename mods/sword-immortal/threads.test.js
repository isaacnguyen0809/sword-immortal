// bun test threads.test.js
import { describe, expect, test } from "bun:test";
import { DAY, HOUR, MIN, age, apart, arrange, bySpace, clean, fit, heavy, hold, matcher, modelName, news, nextUp, once, pace, recents, rowsFrom, tally, tokens, visited, whole } from "./threads.js";

const now = 1_800_000_000_000;
const claude = { key: "claude", name: "Claude Code", agent: true };
const world = (list, extra = {}) => {
  const agents = [], terminals = [], panes = [], tabs = [], facts = {};
  list.forEach((x, i) => {
    const id = x.id ?? `t${i + 1}`, tab = x.tab ?? `tab${i + 1}`, pane = `p${id}`;
    if (!tabs.some((t) => t.id === tab)) tabs.push({ id: tab, index: tabs.length + 1, name: x.tabName ?? String(tabs.length + 1), named: Boolean(x.tabName), changed_at: null });
    terminals.push({ address: id, state: "live", parent: x.parent ?? null, title: x.title ?? id, cwd: "/code/shop", report: x.report, status: x.status, program: x.program ?? claude });
    panes.push({ pane, terminal: id, tab, title: x.title ?? id, cwd: "/code/shop", branch: "main", focused: Boolean(x.focused), program: x.program ?? claude });
    if (x.status) agents.push({ address: id, pane, tab, space: "s1", space_name: "shop", status: x.status, since: now - (x.ago ?? MIN), seq: 5, title: x.title ?? id, pane_name: null, program: x.program ?? claude, focused: Boolean(x.focused) });
    if (x.facts) facts[id] = { mark: now - (x.ago ?? MIN), session: `s-${id}`, at: now - (x.ago ?? MIN), repo: { name: "shop", path: "/code/shop" }, ...x.facts };
  });
  return { agents, terminals, panes, spaces: [{ id: "s1", name: "shop", tabs }], facts, cleared: {}, now, ...extra };
};
test("a shell beside an agent keeps that thread selected", () => {
  const w = world([{ status: "idle", tab: "a" }, { tab: "a", focused: true, program: { name: "zsh", shell: true } }, { status: "idle", tab: "b" }]);
  expect(rowsFrom(w).map((r) => [r.id, r.focused])).toEqual([["t1", true], ["t3", false]]);
});
const states = (w) => rowsFrom(w).map((r) => r.state);

test("the Dock counts what is new, not a question already read", () => {
  const asks = { asks: "Merge?" };
  expect(news(rowsFrom(world([{ status: "done", facts: asks }, { status: "idle", facts: asks }, { status: "done" }, { status: "blocked" }, { status: "working" }])))).toBe(3);
});

describe("state", () => {
  test("each status maps to what it means for the person", () => {
    expect(states(world([
      { status: "blocked" }, { status: "working" }, { status: "done" }, { status: "done", facts: { asks: "Merge?" } }, { status: "idle", facts: { asks: "Merge?" } },
      { status: "idle", facts: { status: "shell" } }, { status: "idle" }, { status: "idle", ago: 2 * DAY, facts: { asks: "Merge?" } }, { program: { name: "zsh", shell: true } },
    ]))).toEqual(["blocked", "working", "finished", "asks", "asks", "background", "idle", "parked", "shell"]);
  });
  test("a question stays until answered or cleared, and a new answer brings it back", () => {
    const w = world([{ status: "idle", facts: { asks: "Merge?" } }]);
    expect(states({ ...w, cleared: { t1: `s-t1:${now - MIN}` } })).toEqual(["idle"]);
    expect(states({ ...w, cleared: { t1: `s-t1:${now - HOUR}` } })).toEqual(["asks"]);
  });
  test("writing back closes a question, also when you stop the thread before it says a word", () => {
    const stopped = { asks: "Merge?", said: "Ready to merge.", unanswered: true };
    expect(rowsFrom(world([{ status: "idle", facts: stopped }, { status: "done", facts: stopped }])).map((r) => [r.state, r.text])).toEqual([["idle", ""], ["finished", ""]]);
  });
  test("facts from the turn before are not shown as this turn's", () => {
    const w = world([{ status: "done", ago: MIN, facts: { asks: "Old question?", said: "Old.", at: now - 3 * DAY } }]);
    w.facts.t1.mark = now - 3 * DAY;
    const [r] = rowsFrom(w);
    expect([r.state, r.text, r.since]).toEqual(["finished", "", now - MIN]);
  });
  test("a restarted session keeps the age of its last answer", () => {
    expect(rowsFrom(world([{ status: "idle", ago: MIN, facts: { said: "Done.", at: now - 9 * DAY } }]))[0]).toMatchObject({ state: "parked", since: now - 9 * DAY });
  });
});

describe("titles", () => {
  test("the work's name, not the program's, folder's or address", () => {
    const title = (x) => rowsFrom(world([{ status: "idle", ...x }]))[0].title;
    expect(title({ title: "✳ Sửa hàng đợi" })).toBe("Sửa hàng đợi");
    expect(title({ title: "Claude Code", facts: { prompt: "fix the\n retry queue" } })).toBe("fix the retry queue");
    expect(title({ title: "~/code/shop" })).toBe("New session");
    expect(title({ title: "x", tabName: "Release" })).toBe("Release");
    expect(clean("⠂ [WIP] Vẽ lại bản đồ")).toBe("[WIP] Vẽ lại bản đồ");
    // Codex writes the folder behind the name, or alone while there is none. Antigravity leaves its title empty and reports the name.
    const codex = { key: "codex", name: "Codex", agent: true };
    expect(title({ program: codex, title: "⠙ Fix the queue | shop" })).toBe("Fix the queue");
    expect(title({ program: codex, title: "⠙ Fix a | b... | shop", facts: { title: "Fix a | b and more" } })).toBe("Fix a | b and more");
    expect([title({ program: codex, title: "⠸ shop" }), title({ program: codex, title: "shop", facts: { prompt: "read the notes" } })]).toEqual(["New session", "read the notes"]);
    expect(title({ title: "✳ shop" })).toBe("shop"); // Claude writes only what you called it
    expect(title({ title: "", report: { app: "antigravity", title: "Draw the map" }, facts: { prompt: "draw" } })).toBe("Draw the map");
  });
  test("a thread at work says what it does, if its agent tells", () => {
    const text = (x) => rowsFrom(world([{ status: "working", ...x }]))[0].text;
    expect([text({ report: { msg: "Running 24 tests" }, facts: { doing: "x" } }), text({ facts: { doing: "I'll look at the queue first." } }), text({})]).toEqual(["Running 24 tests", "I'll look at the queue first.", "Working"]);
    const w = world([{ status: "working", facts: { doing: "The turn before" } }]);
    w.facts.t1.mark = 1;
    expect(rowsFrom(w)[0].text).toBe("Working");
  });
  test("a tab without agents gets one row", () => {
    const rows = rowsFrom(world([{ program: { name: "zsh", shell: true }, title: "me@mac:~" }, { status: "idle", tab: "tab9" }, { tab: "tab9", program: { name: "zsh", shell: true } }]));
    expect(rows.map((r) => [r.id, r.title])).toEqual([["t2", "t2"].map((x, i) => (i ? "New session" : x)), ["tab:tab1", "zsh in shop"]]);
  });
  test("helpers sit under the agent that started them", () => {
    const rows = rowsFrom(world([{ status: "working" }, { id: "h1", parent: "t1", status: "working", title: "review", report: { msg: "Reading" } }, { id: "h2", parent: "h1", title: "deep" }]));
    expect(rows.find((r) => r.id === "t1").helpers.map((h) => h.name)).toEqual(["review", "deep"]);
    expect(rows.some((r) => r.id === "h1")).toBe(false);
  });
});

describe("order", () => {
  const list = [{ status: "done", ago: 5 * MIN }, { status: "done", ago: 50 * MIN }, { status: "working", ago: MIN }, { status: "idle", ago: 3 * HOUR }, { status: "idle", ago: HOUR }, { status: "blocked", ago: MIN }];
  const ids = (groups) => Object.fromEntries(groups.map((g) => [g.id, g.rows.map((r) => r.id)]));
  test("waiting oldest first, over newest first", () => {
    expect(ids(arrange(rowsFrom(world(list))))).toEqual({ needs: ["t6"], finished: ["t2", "t1"], working: ["t3"], recent: ["t5", "t4"] });
  });
  test("held rows stay put when their state changes, new ones join the end", () => {
    const held = hold(arrange(rowsFrom(world(list))));
    const later = list.map((x, i) => (i === 1 ? { ...x, status: "idle" } : i === 2 ? { ...x, status: "done", ago: 0 } : x)).concat({ status: "done", ago: 9 * HOUR });
    expect(ids(arrange(rowsFrom(world(later)), held))).toEqual({ needs: ["t6"], finished: ["t2", "t1", "t7"], working: ["t3"], recent: ["t5", "t4"] });
    expect(ids(arrange(rowsFrom(world(later))))).toEqual({ needs: ["t6"], finished: ["t7", "t1", "t3"], recent: ["t2", "t5", "t4"] });
  });
  test("next goes through what waits, then wraps; nothing else to do is null", () => {
    const at = (id) => nextUp(rowsFrom(world(list)).map((r) => ({ ...r, focused: r.id === id })))?.id ?? null;
    expect([at("t3"), at("t6"), at("t2"), at("t1")]).toEqual(["t6", "t2", "t1", "t6"]);
    expect(nextUp(rowsFrom(world([{ status: "working" }])))).toBeNull();
    expect(nextUp(rowsFrom(world([{ status: "blocked", focused: true }])))).toBeNull();
  });
  test("by space: Herdr's order for spaces and tabs, whatever the state, with parked ones apart", () => {
    const spaces = [
      { id: "s2", name: "web", tabs: [{ id: "c" }, { id: "a" }] },
      { id: "s0", name: "only a board", tabs: [{ id: "mod" }] },
      { id: "s1", name: "shop", tabs: [{ id: "b" }, { id: "e" }, { id: "d" }] },
    ];
    const row = (id, tab, space, state) => ({ id, tab, space, state });
    const groups = bySpace([row("t8", "z", "s9", "asks"), row("t1", "a", "s2", "blocked"), row("t2", "b", "s1", "parked"), row("t3", "c", "s2", "idle"), row("t4", "d", "s1", "working"), row("tab:e", "e", "s1", "shell")], spaces);
    expect(groups.map((g) => [g.space.name, g.rows.map((r) => r.id), g.parked.map((r) => r.id)])).toEqual([
      ["web", ["t3", "t1"], []], ["only a board", [], []], ["shop", ["tab:e", "t4"], ["t2"]],
      ["Elsewhere", ["t8"], []], // no thread is ever left out
    ]);
  });
  test("spaces of one name are told apart by the folder they work in, the others are left alone", () => {
    const spaces = [["s1", "shop", ["a"]], ["s2", "shop", ["none", "b"]], ["s3", "blog", ["c"]], ["s4", "shop", ["d"]], ["s5", "shop", []]].map(([id, name, tabs]) => ({ id, name, tabs: tabs.map((id) => ({ id })) }));
    const panes = [["a", "/dev/shop"], ["b", null], ["b", "/dev/shop/api/"], ["c", "/dev/blog/css"], ["d", "/dev/shop"]].map(([tab, cwd]) => ({ tab, cwd }));
    expect(apart(spaces, panes)).toEqual({ s2: "api" });
    expect([whole("shop", "api"), whole("shop", undefined)]).toEqual(["shop · api", "shop"]);
    const { spaces: [mine], panes: at, ...rest } = world([{ status: "working" }]);
    const names = (...others) => rowsFrom({ ...rest, panes: [...at.map((p) => ({ ...p, cwd: "/dev/shop/api" })), { tab: "x", cwd: "/dev/shop" }], spaces: [mine, ...others] }).map((r) => r.spaceName);
    expect(names()).toEqual(["shop"]);
    expect(names({ id: "s9", name: "shop", tabs: [{ id: "x", name: "1" }] })).toEqual(["shop · api", "shop"]);
  });
  test("recent threads go by your last visit, so the one before this comes second", () => {
    const row = (id, since, focused = false) => ({ id, since, focused });
    let visits = [];
    for (const id of ["t1", "t2", "t3", "t1", "gone"]) visits = visited(visits, id);
    expect(visits).toEqual(["gone", "t1", "t3", "t2"]);
    const open = [row("t5", 5), row("t1", 1), row("t2", 2), row("t3", 3), row("t9", 9)];
    expect(recents(open, visits).map((r) => r.id)).toEqual(["t1", "t3", "t2", "t9", "t5"]);
    // Going back to t3 swaps the two, so the same keys lead to t1 again.
    expect(recents(open.map((r) => ({ ...r, focused: r.id === "t3" })), visited(visits, "t3")).map((r) => r.id).slice(0, 2)).toEqual(["t3", "t1"]);
    expect(recents(open, []).map((r) => r.id)).toEqual(["t9", "t5", "t3", "t2", "t1"]);
    expect(Array.from({ length: 80 }, (_, i) => `t${i}`).reduce(visited, []).length).toBe(60);
  });
  test("typing finds by any words, with or without accents", () => {
    const found = (typed) => matcher(typed)("Vẽ lại bản đồ của khu vườn mới", "web", null, undefined, "Running 24 tests");
    expect(["", "  ", "ve lai", "WEB vườn", "khu vuon 24"].map(found)).toEqual([true, true, true, true, true]);
    expect(["billing", "web null", "vuon x"].map(found)).toEqual([false, false, false]);
  });
  test("counts", () => {
    expect(tally(rowsFrom(world([...list, { status: "idle", facts: { status: "shell" } }])))).toEqual({ needs: 1, finished: 2, working: 1, background: 1 });
  });
});

test("short forms", () => {
  expect([0, 59999, MIN, 90 * MIN, 25 * HOUR, 9 * DAY].map(age)).toEqual(["now", "now", "1m", "1h", "1d", "9d"]);
  expect([31_400, 309_812, 999_600, 1_020_000].map(tokens)).toEqual(["31k", "310k", "1.0M", "1.0M"]);
  expect(fit("Anh có muốn tôi trồng hai cây ở luống 4 và 5 không?", 30)).toBe("Anh có muốn tôi trồng hai…");
  expect(fit("short", 30)).toBe("short");
  expect(pace({ label: "wk", resets: now + 7 * DAY * 0.25 }, now)).toBeCloseTo(0.75);
  expect(pace({ label: "5h", resets: now + HOUR }, now)).toBeCloseTo(0.8);
  expect(pace({ label: "30d", resets: now + 15 * DAY, length: 30 * DAY }, now)).toBeCloseTo(0.5);
  expect(["claude-opus-5-6", "claude-opus-5-6[1m]", "claude-haiku-4-5-20251001", "claude-fable-5"].map(modelName)).toEqual(["Opus 5.6", "Opus 5.6", "Haiku 4.5", "Fable 5"]);
  expect(["gpt-5", "gpt-6.3-astra", "gemini-4-neon-high", "claude-sonnet-5-5-medium", "o9", "", undefined].map(modelName)).toEqual(["GPT-5", "GPT-6.3 Astra", "Gemini 4 Neon", "Sonnet 5.5", "O9", null, null]);
  expect([[299_999, null], [300_000, null], [180_000, 258_400], [200_000, 258_400], [null, 258_400]].map(([context, window]) => heavy({ context, window }))).toEqual([false, true, false, true, false]);
});

test("what takes long is worked out only once, and never piles up", () => {
  let asked = 0;
  const twice = once((n) => { asked += 1; return n * 2; }, 3);
  expect([twice(4), twice(4), twice(0), twice(0)]).toEqual([8, 8, 0, 0]);
  expect(asked).toBe(2);
  [5, 6, 7, 8].forEach(twice);
  expect(twice(4)).toBe(8);
  expect(asked).toBe(7);
  expect(clean("✳ Fix it")).toBe("Fix it");
  expect(clean(undefined)).toBe("");
  expect(clean(undefined)).toBe("");
});
