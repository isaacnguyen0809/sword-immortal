// bun test agents.test.js
import { expect, test } from "bun:test";
import { another, command, first, mixed, round, skipping, whose } from "./agents.js";

const claude = { key: "claude", run: ["claude"] }, codex = { key: "codex", run: ["codex", "--no-daemon"] }, agy = { key: "antigravity", run: ["agy"] }, pi = { key: "pi", run: ["pi"] };
const here = [claude, codex, agy, pi];

test("each agent is started, told not to ask and picked up again in its own way", () => {
  expect(here.map((a) => command(a).join(" "))).toEqual(["claude", "codex --no-daemon", "agy", "pi"]);
  expect(here.map((a) => command(a, { skips: true, session: "x1" }).join(" "))).toEqual([
    "claude --dangerously-skip-permissions --resume x1", "codex --no-daemon --dangerously-bypass-approvals-and-sandbox resume x1", "agy --dangerously-skip-permissions --conversation x1", "pi",
  ]);
  expect(claude.run).toEqual(["claude"]);
});

test("an agent stops asking only when most of its own sessions do", () => {
  const t = (key, name, ...flags) => ({ state: "live", report: {}, program: { key }, foreground: { name, argv: [name, ...flags] } });
  const free = "--dangerously-skip-permissions";
  const all = [t("claude", "claude", free), t("claude", "claude", free), t("claude", "claude"), t("codex", "codex", "--no-daemon"), t("claude", "git"), { ...t("codex", "codex", free), state: "finished" }, { state: "live" }];
  expect([claude, codex, agy, pi].map((a) => skipping(a, all))).toEqual([true, false, null, null]);
  expect(skipping(claude, all.slice(1))).toBe(false); // half of them isn't most
});

test("who starts: the one you chose, else the one used last, always one that is here", () => {
  expect([first(here, "codex", "claude"), first(here, null, undefined, "antigravity"), first(here, "gone"), first([], "claude")].map((a) => a?.key ?? null)).toEqual(["codex", "antigravity", "claude", null]);
  expect([another(here, "claude"), another(here, "pi"), another(here, "claude", -1), another([claude], "claude"), another(here, "gone")].map((a) => a.key)).toEqual(["codex", "claude", "pi", "claude", "claude"]);
});

test("Tab goes from the one that would start to those you used last, and to the rest after them", () => {
  const listed = [claude, pi, codex, agy], used = [{ agent: "antigravity", at: 4 }, { agent: "claude", at: 9 }, { agent: "codex", at: 5 }, { agent: "antigravity", at: 2 }, { agent: "gone", at: 11 }, { agent: "codex" }];
  const keys = (key, seen = used) => round(listed, key, seen).map((a) => a.key);
  expect(keys("claude")).toEqual(["claude", "codex", "antigravity", "pi"]);
  expect(keys("antigravity")).toEqual(["antigravity", "claude", "codex", "pi"]);
  expect([keys("codex", []), keys("gone", [])]).toEqual([["codex", "claude", "pi", "antigravity"], ["claude", "pi", "codex", "antigravity"]]); // nothing was used yet: as Herdr lists them
  expect(listed.map((a) => a.key)).toEqual(["claude", "pi", "codex", "antigravity"]);
});

test("a sign only where there is more than one agent to tell apart", () => {
  const row = (id, key) => ({ id, program: { key } });
  expect([mixed([]), mixed([row("t1", "claude"), row("t2", "claude"), row("tab:3", "shell")]), mixed([row("t1", "claude"), row("t2", "codex")])]).toEqual([false, false, true]);
});

test("the quota is that of the thread in front, and stays where there is none to show", () => {
  const both = { codex: {}, claude: {} };
  expect([whose(both, "codex", "claude"), whose(both, "antigravity", "codex"), whose(both, null, null), whose({ codex: {} }, "claude", null), whose({}, "claude", "claude"), whose(undefined, "claude", null)]).toEqual(["codex", "codex", "claude", "codex", null, null]);
});
