import { expect, test } from "bun:test";
import { asInHanoi, clock, follows, skyAt, sunTimes, themeAt } from "./hours.js";

const hanoi = (day, time) => Date.parse(`${day}T${time}:00+07:00`);
const near = (ms, time) => { const [h, m] = clock(ms).split(":").map(Number), [a, b] = time.split(":").map(Number); return Math.abs(h * 60 + m - a * 60 - b); };

test("sunrise and sunset in Hanoi", () => {
  for (const [day, rise, set] of [["2026-12-25", "6:31", "17:21"], ["2026-06-21", "5:15", "18:41"], ["2026-03-20", "6:02", "18:09"], ["2026-09-23", "5:46", "17:52"]]) {
    for (const time of ["00:01", "12:00", "23:59"]) {
      const t = sunTimes(hanoi(day, time));
      expect(near(t.rise, rise)).toBeLessThanOrEqual(3);
      expect(near(t.set, set)).toBeLessThanOrEqual(3);
    }
  }
});

test("the light follows the clock", () => {
  const at = (time) => skyAt(hanoi("2026-12-25", time));
  expect(at("02:00")).toMatchObject({ light: "night", next: null, night: 1, body: { kind: "moon" } });
  expect(at("05:50")).toMatchObject({ light: "night", next: "dawn" });
  expect(at("06:45")).toMatchObject({ light: "dawn", next: null, body: { kind: "sun" } });
  expect(at("12:00")).toMatchObject({ light: "day", next: null, night: 0, body: { kind: "sun" } });
  expect(at("16:55")).toMatchObject({ light: "dusk", next: null });
  expect(at("17:55")).toMatchObject({ light: "dusk", next: "night", body: { kind: "moon" } });
  expect(at("20:00")).toMatchObject({ light: "night", next: null });
  expect(Math.abs(at("11:56").body.x - 246)).toBeLessThan(2);
});

test("the sun comes up from behind the hill and goes down behind it", () => {
  const { rise, set } = sunTimes(hanoi("2026-12-25", "12:00"));
  expect(skyAt(rise - 13 * 60000).body.y - 51).toBeGreaterThan(107);
  expect(skyAt(rise + 42 * 60000).body.y).toBeLessThan(75);
  expect(skyAt(set - 42 * 60000).body.y).toBeLessThan(75);
  expect(skyAt(set + 13 * 60000).body.y - 51).toBeGreaterThan(107);
  expect(skyAt(rise).body.x).toBeLessThan(205);
  expect(skyAt(set).body.x).toBeGreaterThan(287);
});

test("nothing jumps from one minute to the next, all year round", () => {
  for (const day of ["2026-12-25", "2026-06-21", "2027-02-10"]) {
    let was = null;
    for (let m = 0; m < 2880; m += 1) {
      const now = skyAt(hanoi(day, "00:00") + m * 60000);
      const share = (s, name) => (s.light === name ? 1 - s.mix : 0) + (s.next === name ? s.mix : 0);
      if (was) {
        for (const name of ["dawn", "day", "dusk", "night"]) expect(Math.abs(share(now, name) - share(was, name))).toBeLessThan(0.04);
        if (now.body.kind === was.body.kind) expect(Math.hypot(now.body.x - was.body.x, now.body.y - was.body.y)).toBeLessThan(4);
        else expect(Math.min(now.body.y, was.body.y) - 51).toBeGreaterThan(107); // they change places out of sight
      }
      was = now;
    }
  }
});

test("a minute later the light follows, hours later it does not", () => {
  const at = (time) => skyAt(hanoi("2026-12-25", time));
  for (let m = 0; m < 1440; m += 1) {
    const now = hanoi("2026-12-25", "00:00") + m * 60000;
    expect(follows(skyAt(now), skyAt(now + 60000))).toBe(true);
  }
  expect(follows(at("15:40"), at("17:40"))).toBe(false);
  expect(follows(at("08:00"), { ...at("08:00"), light: "dawn", next: null, mix: 0 })).toBe(false);
  expect(follows(at("23:00"), at("05:45"))).toBe(false);
  expect(follows(at("23:00"), at("03:00"))).toBe(true);
});

test("noon on your clock is noon under this sky, wherever you are", () => {
  const noon = hanoi("2026-12-25", "12:00");
  // minutes behind UTC, as getTimezoneOffset() counts them: Hanoi, Berlin, New York, Auckland in summer
  for (const [at, behind] of [["+07:00", -420], ["+01:00", -60], ["-05:00", 300], ["+13:00", -780]]) expect(asInHanoi(Date.parse(`2026-12-25T12:00:00${at}`), behind)).toBe(noon);
  expect(skyAt(asInHanoi(Date.parse("2026-12-25T12:00:00-05:00"), 300)).light).toBe("day");
});

test("the theme is light from sunrise to sunset, and each turn has a number of its own", () => {
  const at = (day, time) => themeAt(hanoi(day, time));
  expect(["00:01", "06:20", "06:45", "12:00", "17:10", "17:40", "23:59"].map((time) => at("2026-12-25", time).look)).toEqual(["dark", "dark", "light", "light", "light", "dark", "dark"]);
  expect(at("2026-12-25", "17:40").turn).toBe(at("2026-12-26", "06:20").turn); // one night
  const turns = [["2026-12-25", "06:20"], ["2026-12-25", "12:00"], ["2026-12-25", "23:59"], ["2026-12-26", "12:00"]].map(([day, time]) => at(day, time).turn);
  expect(new Set(turns).size).toBe(4);
  expect(turns.every(Number.isInteger)).toBe(true); // they are kept in a file, and compared
});
