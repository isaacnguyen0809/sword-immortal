import { expect, test } from "bun:test";
import { homeOf, lastIn, nameFor, offer, rootOf } from "./folders.js";

const space = (id, tabs, more = {}) => ({ id, name: id, machine: null, active: false, tabs: tabs.map((id) => ({ id })), ...more });
const pane = (tab, cwd) => ({ tab, cwd });
const roots = new Set(["/dev/shop", "/dev/blog", "/dev/shop-old", "/dev/blog/themes/plain"]);
const at = (folder, panes, spaces) => homeOf(folder, panes, spaces, roots)?.id ?? null;

test("the agent used last in a folder, then in its checkout, then anywhere", () => {
  const worked = [["/dev/shop", 5, "claude"], ["/dev/shop/api", 9, "codex"], ["/dev/blog", 7, "antigravity"], ["/notes", 12, "claude"]].map(([path, at, agent]) => ({ path, at, agent }));
  expect(["/dev/shop", "/dev/shop/web", "/dev/blog/css", "/dev/elsewhere", null].map((f) => lastIn(f, worked, roots))).toEqual(["claude", "codex", "antigravity", null, "claude"]);
  expect(lastIn(null, [], roots)).toBe(null);
});

test("a folder belongs to the nearest checkout around it", () => {
  expect(["/dev/shop", "/dev/shop/api/src", "/dev/shopping", "/dev", "/", "", "/dev/blog/themes", "/dev/blog/themes/plain/css"].map((f) => rootOf(f, roots)))
    .toEqual(["/dev/shop", "/dev/shop", null, null, null, null, "/dev/blog", "/dev/blog/themes/plain"]);
});

test("a folder is open where a pane works in it, or elsewhere in its checkout", () => {
  const spaces = [space("shop", ["t1"]), space("blog", ["t2"])];
  const panes = [pane("t1", "/dev/shop/api"), pane("t2", "/dev/blog")];
  expect(at("/dev/blog", panes, spaces)).toBe("blog");
  expect(at("/dev/shop", panes, spaces)).toBe("shop"); // deeper in it
  expect(at("/dev/shop/web", panes, spaces)).toBe("shop"); // beside it
  expect(at("/dev/shop-old", panes, spaces)).toBe(null); // only begins alike
});

test("neither a folder of projects nor a project around another is open because one inside is", () => {
  const spaces = [space("shop", ["t1"]), space("plain", ["t2"])], panes = [pane("t1", "/dev/shop"), pane("t2", "/dev/blog/themes/plain")];
  expect(at("/dev", panes, spaces)).toBe(null);
  expect(at("/dev", [...panes, pane("t9", "/dev")], [...spaces, space("dev", ["t9"])])).toBe("dev");
  expect(at("/dev/blog", panes, spaces)).toBe(null);
  expect(at("/dev/blog/themes/plain/css", panes, spaces)).toBe("plain");
  // In a folder of projects each folder stands for itself.
  expect(at("/dev/notes", [pane("t9", "/dev")], [space("dev", ["t9"])])).toBe(null);
});

test("of several spaces it is the one with most work there, then the one of its name, then the shown one", () => {
  const work = (...tabs) => tabs.map((tab) => pane(tab, "/dev/shop"));
  const spaces = [space("dev", ["d1", "d2"], { active: true }), space("shop", ["s1", "s2"]), space("plan", ["p1"])];
  expect(at("/dev/shop", work("d1", "s1", "s2"), spaces)).toBe("shop"); // a shell in the shown one doesn't draw it in
  expect(at("/dev/shop", work("d1", "s1", "p1"), spaces)).toBe("shop");
  expect(at("/dev/shop", work("p1", "d2"), spaces)).toBe("dev");
  expect(at("/dev/shop", work("p1"), spaces)).toBe("plan");
  expect(at("/dev/shop", work("d1", "d2", "s1"), spaces)).toBe("dev");
});

test("the folder itself wins over its checkout, the shown space over the others, and another machine never counts", () => {
  const panes = [pane("t1", "/dev/shop"), pane("t2", "/dev/shop/api"), pane("t3", "/dev/shop"), pane("t4", null)];
  const spaces = [space("a", ["t1", "t4"]), space("b", ["t2"]), space("c", ["t3"], { active: true })];
  expect(at("/dev/shop/api", panes, spaces)).toBe("b");
  expect(at("/dev/shop", panes, spaces)).toBe("c");
  expect(at("/dev/shop", panes, [space("far", ["t1"], { machine: "vps" })])).toBe(null);
  expect(spaces.map((s) => s.id)).toEqual(["a", "b", "c"]); // Herdr's own list stays as it was
});

test("a new space is called as its project, then as its folder, then with the next number", () => {
  const called = (folder, ...names) => nameFor(folder, names.map((name) => ({ name })), roots);
  expect(called("/dev/shop")).toBe("shop");
  expect(called("/dev/shop/api")).toBe("shop");
  expect(called("/dev/shop/api", "shop")).toBe("api");
  expect(called("/dev/shop/api", "shop", "api")).toBe("api 2");
  expect(called("/dev/shop", "shop")).toBe("shop 2");
  expect(called("/dev/shop", "shop", "shop 2", "shop 4")).toBe("shop 3");
  expect(called("/dev/notes", "dev")).toBe("notes"); // outside any project
});

test("the launcher offers where you worked lately, and every project folder once you type", () => {
  const folder = (place) => ({ name: place.split("/").pop(), place });
  const lately = ["~/dev/shop", "~/dev"].map(folder);
  const others = ["~/dev/shopping/api", "~/dev/Đơn hàng", "~/dev/my-shop", "~/dev/shopping"].map(folder);
  const names = (typed) => offer(lately, others, typed).map((f) => f.name);
  expect(names("")).toEqual(["shop", "dev"]);
  expect(names("  ")).toEqual(["shop", "dev"]);
  expect(names("shop")).toEqual(["shop", "shopping", "my-shop", "api"]); // begins with it, holds it, lies in one that does
  expect(names("shopping api")).toEqual(["api"]);
  expect(names("don h")).toEqual(["Đơn hàng"]);
  expect(names("nope")).toEqual([]);
});
