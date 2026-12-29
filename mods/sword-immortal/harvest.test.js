import { expect, test } from "bun:test";
import { afloat, dayOf, reap } from "./harvest.js";

const at = (h, m = 0, day = 25) => new Date(2026, 11, day, h, m).getTime();
const row = (id, when, more = {}) => ({ id: `t-${id}`, title: `Thread ${id}`, space: "s1", spaceName: "dev", state: "idle", fresh: true, key: when && `${id}:${when}`, ...more });
const blue = () => "ansi6";

test("a day of work goes on past midnight", () => {
  expect(dayOf(at(2, 0, 26))).toBe(dayOf(at(23)));
  expect(dayOf(at(5, 1, 26))).not.toBe(dayOf(at(23)));
});

test("one lantern for each thread that finished something today", () => {
  const got = reap(null, [row("a", at(9)), row("b", at(23, 0, 24)), row("c", null), row("d", at(10), { state: "asks" }), row("e", at(10), { state: "working" }), row("f", at(10), { fresh: false })], blue, at(11));
  expect(Object.keys(got.items)).toEqual(["a"]);
  expect(got.items.a).toEqual({ title: "Thread a", space: "dev", color: "ansi6", first: at(9), at: at(9), count: 1 });
});

test("the same answer counts once, a new one counts again", () => {
  const first = reap(null, [row("a", at(9))], blue, at(9, 1));
  expect(reap(first, [row("a", at(9))], blue, at(9, 2))).toBe(first);
  const more = reap(first, [row("a", at(10))], blue, at(10, 1));
  expect(more.items.a).toMatchObject({ first: at(9), at: at(10), count: 2 });
  expect(reap(more, [row("a", at(10), { title: "New name" })], blue, at(10, 2)).items.a).toMatchObject({ title: "New name", count: 2 });
});

test("a closed thread keeps its lantern, and morning clears the pond", () => {
  const night = reap(null, [row("a", at(22))], blue, at(22, 1));
  expect(reap(night, [], blue, at(23))).toBe(night);
  expect(reap(night, [row("a", at(22))], blue, at(6, 0, 26))).toEqual({ day: dayOf(at(6, 0, 26)), items: {} });
  expect(afloat(night, at(6, 0, 26))).toEqual([]);
});

test("the newest floats nearest, and old candles burn low", () => {
  const kept = reap(null, Array.from({ length: 40 }, (_, i) => row(`x${i}`, at(8, i))), blue, at(9));
  const list = afloat(kept, at(20));
  expect(list.length).toBe(26); expect(list.at(-1).id).toBe("x39"); expect(list.at(-1).k).toBe(0.94);
  for (let i = 1; i < list.length; i += 1) expect(list[i].y).toBeGreaterThan(list[i - 1].y); // so near ones cover far ones
  expect(list[0]).toMatchObject({ id: "x14", light: 0.42 });
  expect(afloat(reap(null, [row("a", at(9))], blue, at(9)), at(9))[0]).toMatchObject({ light: 1, tip: "Thread a · finished at 09:00" });
});
