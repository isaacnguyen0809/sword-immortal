// bun test order.test.js
import { describe, expect, test } from "bun:test";
import { folding, gapAt, landing, nudge } from "./order.js";

const list = (names, machine = null) => [...names].map((id) => ({ id, machine }));
// What Herdr's space.move does: take it out, put it back so that it ends up number `index`.
const move = (spaces, id, index) => {
  const rest = spaces.filter((s) => s.id !== id);
  rest.splice(index - 1, 0, spaces.find((s) => s.id === id));
  return rest.map((s) => s.id).join("");
};

describe("landing", () => {
  test("every gap puts the space where the line was drawn", () => {
    const spaces = list("abcd");
    for (const { id } of spaces) {
      for (let gap = 0; gap <= 4; gap++) {
        const want = [...spaces.slice(0, gap).map((s) => s.id).filter((x) => x !== id), id, ...spaces.slice(gap).map((s) => s.id).filter((x) => x !== id)].join("");
        const found = landing(spaces, id, gap);
        expect(found ? move(spaces, id, found.index) : "abcd").toBe(want);
      }
    }
  });
  test("the two gaps beside a space, no gap and an unknown space change nothing", () => {
    expect([landing(list("abcd"), "b", 1), landing(list("abcd"), "b", 2), landing(list("abcd"), "b", null), landing(list("abcd"), "x", 0)]).toEqual([null, null, null, null]);
  });
  test("a space stays among those of its machine", () => {
    const spaces = [...list("ab"), ...list("xyz", "box")];
    expect(landing(spaces, "a", 5)).toEqual({ gap: 2, index: 2 });
    expect(landing(spaces, "z", 0)).toEqual({ gap: 2, index: 3 });
  });
});

test("a step up or down moves by one and stops at the ends", () => {
  const spaces = list("abc");
  expect(move(spaces, "b", nudge(spaces, "b", -1).index)).toBe("bac");
  expect(move(spaces, "b", nudge(spaces, "b", 1).index)).toBe("acb");
  expect([nudge(spaces, "a", -1), nudge(spaces, "c", 1), nudge(spaces, "x", 1)]).toEqual([null, null, null]);
});

describe("the gap under the pointer", () => {
  const over = (index, slice, part, slices = 8) => gapAt(2, { index, slice, slices, part });
  test("its own card is no move", () => expect([over(2, 0, 0), over(2, 7, 1)]).toEqual([2, 2]));
  test("going down, half a header passes the whole card", () => expect([over(3, 0, 0.2), over(3, 0, 0.6), over(3, 5, 0.1)]).toEqual([3, 4, 4]));
  test("going up, half the last row does", () => expect([over(1, 7, 0.9), over(1, 7, 0.4), over(1, 2, 0.9), over(1, 0, 0.9)]).toEqual([2, 1, 1, 1]));
  test("a folded one turns at its middle", () => expect([over(3, 0, 0.4, 1), over(3, 0, 0.6, 1), over(1, 0, 0.6, 1), over(1, 0, 0.4, 1)]).toEqual([3, 4, 2, 1]));
});

describe("folds", () => {
  test("one space opens or shuts and leaves the others as they are", () => {
    expect(folding(list("abcd"), ["b"], "d", true)).toEqual(["b", "d"]);
    expect(folding(list("abcd"), ["b", "d"], "b", false)).toEqual(["d"]);
  });
  test("with Option all of them follow", () => {
    expect(folding(list("abc"), ["b"], "a", true, true)).toEqual(["a", "b", "c"]);
    expect(folding(list("abc"), ["b", "c"], "b", false, true)).toEqual([]);
  });
  test("spaces that are gone are forgotten", () => expect(folding(list("ab"), ["x", "b"], "a", true)).toEqual(["a", "b"]));
});
