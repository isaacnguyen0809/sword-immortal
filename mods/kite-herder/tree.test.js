// bun test tree.test.js
import { expect, test } from "bun:test";
import { find, panelOf, shown } from "./tree.js";

// As Herdr hands it over: a shown node has no `hidden` at all.
const layout = (panel, active) => ({ id: "root", type: "column", children: [
  { id: "sidebar", type: "column", children: [] },
  { id: "sheet", type: "row", children: [
    { id: "main", type: "block" },
    { id: "panel", type: "column", size: { px: 368 }, ...panel, children: [{ id: "panel-body", type: "stack", active, children: [{ id: "files" }, { id: "changes" }] }] },
  ] },
] });

test("a panel that shows is seen as shown, so its button can close it", () => {
  expect(panelOf(layout({}, "files"))).toBe("files");
  expect(panelOf(layout({}, "changes"))).toBe("changes");
  expect(panelOf(layout({ hidden: false }, "files"))).toBe("files");
});
test("a hidden panel shows nothing, whatever was open in it last", () => {
  expect(panelOf(layout({ hidden: true }, "files"))).toBe(null);
});
test("nodes are found at any depth, and a missing one doesn't show", () => {
  expect(find(layout({}, "files"), "panel-body").active).toBe("files");
  expect(shown(layout({}, "files"), "sidebar")).toBe(true);
  expect([find(null, "x"), shown(layout({}, "files"), "gone")]).toEqual([null, false]);
});
