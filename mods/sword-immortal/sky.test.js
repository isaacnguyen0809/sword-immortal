import { expect, test } from "bun:test";
import { lunarDay, newMoon, sayLunar } from "./moon.js";
import { HAND, SHAPES, assign, flock, pigment, string, track } from "./kites.js";

const vn = (s) => Date.parse(`${s}T12:00:00+07:00`);

test("new moons fall where the almanac has them", () => {
  // 2026-02-17 12:01 UTC and 2026-08-12 17:37 UTC
  const near = (t) => Math.min(...Array.from({ length: 30 }, (_, i) => Math.abs(newMoon(318 + i) - t)));
  expect(near(Date.parse("2026-02-17T12:01:00Z"))).toBeLessThan(10 * 60000);
  expect(near(Date.parse("2026-08-12T17:37:00Z"))).toBeLessThan(10 * 60000);
});

test("lunar days follow the Vietnamese calendar", () => {
  expect(lunarDay(vn("2026-02-17"))).toBe(1); // Tết Bính Ngọ
  expect(lunarDay(vn("2027-02-06"))).toBe(1); // Tết Đinh Mùi
  expect(lunarDay(vn("2025-01-29"))).toBe(1); // Tết Ất Tỵ
  expect(lunarDay(vn("2026-09-25"))).toBe(15); // Trung Thu
  expect(lunarDay(vn("2025-10-06"))).toBe(15); // Trung Thu
  expect(lunarDay(vn("2026-04-26"))).toBe(10); // Giỗ Tổ, 10 tháng 3
  for (let d = 0; d < 800; d += 1) { const n = lunarDay(vn("2026-01-01") + d * 86400000); expect(n >= 1 && n <= 30).toBe(true); }
  expect([1, 3, 15].map(sayLunar)).toEqual(["New moon", "Day 3 of the lunar month", "Full moon"]);
});

const row = (id, state = "idle", space = "s1") => ({ id, state, space });

test("a thread keeps its kite and its place while others come and go", () => {
  const first = assign({}, [row("t1"), row("t2"), row("t3", "working", "s2")]);
  expect([first.t1.slot, first.t2.slot, first.t3.slot]).toEqual([0, 1, 2]);
  expect(first.t1.shape).not.toBe(first.t2.shape);
  expect(assign(first, [row("t1"), row("t2", "asks"), row("t3", "idle", "s2")])).toBe(first);
  const next = assign(first, [row("t2"), row("t3", "idle", "s2"), row("t4")]);
  expect(next.t2).toEqual(first.t2); expect(next.t3).toEqual(first.t3);
  expect(next.t1).toBeUndefined(); expect(next.t4.slot).toBe(0);
});

test("a parked thread leaves the sky and comes back with the same kite", () => {
  const up = assign({}, [row("t1"), row("t2")]);
  const down = assign(up, [row("t1", "parked"), row("t2")]);
  expect(down.t1).toEqual({ shape: up.t1.shape, slot: null });
  expect(flock([row("t1", "parked"), row("t2")], down, 1636).map((k) => k.row.id)).toEqual(["t2"]);
  const back = assign(down, [row("t1", "working"), row("t2")]);
  expect(back.t1).toEqual(up.t1);
});

test("one space wears every shape before repeating one", () => {
  const rows = Array.from({ length: 6 }, (_, i) => row(`t${i}`));
  expect(new Set(Object.values(assign({}, rows)).map((k) => k.shape)).size).toBe(SHAPES.length);
});

test("kites stay inside the band and what needs you is largest and in front", () => {
  const states = ["asks", "idle", "working", "finished", "blocked", "background"];
  for (const [n, width] of [[1, 900], [14, 1636], [30, 1636], [40, 1100]]) {
    const rows = Array.from({ length: n }, (_, i) => row(`t${i}`, states[i % 6], `s${i % 4}`));
    const kites = flock(rows, assign({}, rows), width);
    expect(kites.length).toBe(n);
    for (const k of kites) { expect(k.x).toBeGreaterThan(HAND.x + 100); expect(k.x).toBeLessThan(width); expect(k.y).toBeGreaterThan(10); expect(k.y).toBeLessThan(80); }
    if (n >= 5) expect(["asks", "blocked"]).toContain(kites.at(-1).row.state);
  }
});

test("a string leaves the hand, reaches the kite, and shows all the way when taut", () => {
  for (const taut of [false, true]) {
    const s = string(900, 30, 0.5, taut);
    expect(s.near[0]).toEqual([HAND.x, HAND.y]);
    expect(s.far[3].map((n) => Math.round(n))).toEqual([900, 30]);
    expect(s.near[3][0] > s.far[0][0]).toBe(taut);
  }
});

test("space colors become pigments", () => {
  expect(["ansi1", "ansi4", "ansi6", "#C9432E", "#3a56a6", "#888888", undefined].map(pigment)).toEqual(["vermilion", "violet", "azure", "vermilion", "indigo", "indigo", "indigo"]);
});

test("what runs along a string stays on it", () => {
  const points = track(900, 40, 0.6, 12);
  expect(points[0]).toEqual([HAND.x, HAND.y]); expect(points[12]).toEqual([900, 40]); expect(points.length).toBe(13);
  for (let i = 1; i < 13; i += 1) expect(points[i][0] - points[i - 1][0]).toBeCloseTo((900 - HAND.x) / 12, 3);
  // The middle of the cubic, worked out by hand from its four points.
  const P = string(900, 40, 0.6).whole;
  const mid = [0, 1].map((i) => (P[0][i] + 3 * P[1][i] + 3 * P[2][i] + P[3][i]) / 8);
  const near = points.reduce((a, b) => (Math.abs(b[0] - mid[0]) < Math.abs(a[0] - mid[0]) ? b : a));
  expect(Math.abs(near[1] - mid[1])).toBeLessThan(2.5);
});
