import { expect, test } from "bun:test";
import { brew, forecast, users } from "./weather.js";

const read = (percent, level = 0) => [{ id: "cpu", percent, level: 0 }, { id: "memory", percent: 80, level }];
const after = (list, sky = null) => list.reduce((s, g) => brew(s, g), sky);
const times = (n, g) => Array.from({ length: n }, () => g);

test("a busy moment is no storm, a busy quarter of a minute is", () => {
  expect(after(times(2, read(99))).level).toBe(0);
  expect(after([...times(2, read(99)), read(40), ...times(2, read(99))]).level).toBe(0);
  expect(after(times(3, read(92))).level).toBe(1);
});

test("clouds stay until it really calms down", () => {
  const storm = after(times(3, read(92)));
  expect(after(times(10, read(82)), storm).level).toBe(1);
  expect(after(times(3, read(30)), storm).level).toBe(1);
  expect(after(times(4, read(30)), storm).level).toBe(0);
});

test("it thunders at once when memory is critical, and after a minute flat out", () => {
  expect(brew(null, read(20, 2)).level).toBe(2);
  expect(after(times(3, read(20, 1))).level).toBe(1);
  expect(after(times(11, read(99))).level).toBe(1);
  expect(after(times(16, read(99))).level).toBe(2);
  expect(after(times(4, read(20, 0)), brew(null, read(20, 2))).level).toBe(0);
});

test("it says who is at it", () => {
  const top = { cpu: [{ name: "node", percent: 340.4 }, { name: "Docker", percent: 120 }], memory: [{ name: "Google Chrome", bytes: 9.2 * 2 ** 30 }] };
  expect(users(top)).toEqual({ cpu: "node 340%, Docker 120%", memory: "Google Chrome 9.2 GB" });
  expect(users(undefined)).toEqual({ cpu: "", memory: "" });
  expect(forecast(1, read(96), top)).toBe("This Mac is working hard · CPU 96%: node 340%, Docker 120% · Memory 80%: Google Chrome 9.2 GB");
});
