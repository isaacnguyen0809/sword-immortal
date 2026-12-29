// bun test vitals.test.js
import { describe, expect, test } from "bun:test";
import { gauges, rate, traffic } from "./vitals.js";

const GB = 2 ** 30;
const reading = (x = {}) => ({
  at: 0, cpu: [100, 50, 850, 0], memory: { used: 27.5 * GB, total: 36 * GB, swap: 0, pressure: 1 }, disk: { free: 81e9, total: 995e9 }, network: { down: 0, up: 0, online: true, vpn: true }, ...x,
});
const gauge = (id, before, now) => gauges(before, now).find((g) => g.id === id);

describe("CPU", () => {
  test("is the busy share of the time since the last reading", () => expect(gauge("cpu", reading(), reading({ cpu: [130, 60, 910, 0] })).percent).toBe(40));
  test("survives the counters starting over", () => expect(gauge("cpu", reading({ cpu: [2 ** 32 - 10, 0, 0, 0] }), reading({ cpu: [20, 0, 70, 0] })).percent).toBe(30));
  test("needs two readings", () => expect([gauges(null, reading()), gauges(reading(), reading())].map((all) => all.map((g) => g.id))).toEqual([["memory", "disk"], ["memory", "disk"]]));
});

test("memory warns by pressure, not by how full it is", () => {
  const at = (used, pressure) => gauge("memory", null, reading({ memory: { used: used * GB, total: 36 * GB, swap: 2 * GB, pressure } }));
  expect([at(35.8, 1), at(27.5, 2), at(20, 4)].map((g) => [g.percent, g.level])).toEqual([[99, 0], [76, 1], [56, 2]]);
  expect(at(27.5, 1).tip).toBe("Memory: 27.5 of 36 GB used · 2 GB swapped · no pressure");
});

test("the disk warns by the space left", () => {
  const at = (free) => gauge("disk", null, reading({ disk: { free, total: 245e9 } }));
  expect([at(40e9), at(24e9), at(9e9)].map((g) => [g.percent, g.level])).toEqual([[84, 0], [90, 1], [96, 2]]);
  expect(at(40e9).tip).toBe("Disk: 40 GB free of 245 GB");
});

test("traffic is bytes a second, and never negative", () => {
  const after = (network) => reading({ at: 5000, network });
  expect(traffic(reading(), after({ down: 5e6, up: 25000 }))).toEqual({ down: 1e6, up: 5000 });
  expect(traffic(reading({ network: { down: 9e9, up: 9e9 } }), after({ down: 1, up: 1 }))).toEqual({ down: 0, up: 0 });
  expect([traffic(null, reading()), traffic(reading(), reading())]).toEqual([null, null]);
});

test("speeds read like the system's own", () => expect([0, 120, 46000, 949000, 999600, 1.24e6, 12.4e6].map(rate)).toEqual(["0 KB/s", "1 KB/s", "46 KB/s", "949 KB/s", "1.0 MB/s", "1.2 MB/s", "12 MB/s"]));

test("what can't be read is left out", () => expect(gauges(reading(), { at: 5000, cpu: null, memory: null, disk: null, network: null })).toEqual([]));
