import { expect, test } from "bun:test";
import { happened, listen, states, toneOf } from "./signals.js";

const row = (id, state) => ({ id, state });
const from = (...rows) => states(rows);

test("the first look is no news", () => { expect(happened(null, [row("a", "working")])).toEqual([]); });

test("work given and work answered", () => {
  expect(happened(from(row("a", "idle"), row("b", "working")), [row("a", "working"), row("b", "asks")])).toEqual([{ id: "a", what: "sent" }, { id: "b", what: "answered" }]);
  expect(happened(from(row("a", "blocked")), [row("a", "working")])).toEqual([{ id: "a", what: "sent" }]);
  expect(happened(from(row("a", "working")), [row("a", "background")])).toEqual([{ id: "a", what: "answered" }]);
});

test("a job that wakes its thread, a look and a cleared question are no news", () => {
  expect(happened(from(row("a", "background"), row("b", "finished"), row("c", "asks")), [row("a", "working"), row("b", "idle"), row("c", "idle")])).toEqual([]);
});

test("a kite is let go when its thread ends, and joins the egrets when it was left alone", () => {
  expect(happened(from(row("a", "idle"), row("b", "idle"), row("c", "parked"), row("tab:1", "shell")), [row("b", "parked")])).toEqual([{ id: "b", what: "parked" }, { id: "a", what: "closed" }]);
  expect(happened(from(row("b", "parked")), [row("b", "idle")])).toEqual([]);
});

test("a new thread is no news: its kite climbs from the hand", () => { expect(happened(from(row("a", "idle")), [row("a", "idle"), row("b", "working")])).toEqual([]); });

test("an answer has a color", () => { expect(["asks", "blocked", "finished", "idle", "background", undefined].map(toneOf)).toEqual(["amber", "amber", "jade", "gold", "gold", "gold"]); });

test("a flute calls once for each thread that begins to need you", () => {
  const need = (id, more = {}) => ({ id, state: "asks", unseen: true, since: 1, ...more });
  const first = listen(null, [need("a")], true);
  expect(first.calling).toEqual([]);
  const next = listen(first.heard, [need("a"), need("b"), need("c", { state: "blocked", unseen: false }), need("d", { unseen: false }), need("e", { state: "finished" })], true);
  expect(next.calling.map((r) => r.id)).toEqual(["b", "c"]);
  expect(listen(next.heard, [need("a"), need("b"), need("c", { state: "blocked" })], true).calling).toEqual([]);
  expect(listen(next.heard, [need("a", { since: 2 })], true).calling.map((r) => r.id)).toEqual(["a"]); // asked again
});

test("no flute for the thread in front of you, nor when the list comes back", () => {
  const row = { id: "a", state: "blocked", since: 1, focused: true };
  expect(listen(new Set(), [row], true).calling).toEqual([]);
  expect(listen(new Set(), [row], false).calling).toEqual([row]); // the window is behind another
  const heard = new Set(["a:1"]);
  expect(listen(heard, [], true).heard).toBe(heard);
});
