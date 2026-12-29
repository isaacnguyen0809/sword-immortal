// How hard this Mac labors, told as weather: clouds gather, and it thunders when it is out of breath.
// No Herdr imports, so `bun test` can run it.

const GATHER = 3, CLEAR = 4; // readings in a row, five seconds apart: a busy moment is no storm
const LONG = 12; // a minute flat out

/** The sky after one more reading of the gauges: `{ level, up, down, hot }`, level 0 calm, 1 cloudy, 2 thunder. */
export function brew(sky, gauges) {
  const was = sky ?? { level: 0, up: 0, down: 0, hot: 0 };
  const cpu = gauges.find((g) => g.id === "cpu")?.percent ?? 0;
  const memory = gauges.find((g) => g.id === "memory")?.level ?? 0;
  const hot = cpu >= 95 ? was.hot + 1 : 0;
  // Once it storms, it takes a real breath to clear.
  const busy = cpu >= (was.level ? 78 : 90);
  const want = memory === 2 || hot >= LONG ? 2 : memory === 1 || busy ? 1 : 0;
  const up = want > was.level ? was.up + 1 : 0, down = want < was.level ? was.down + 1 : 0;
  if (memory === 2 || up >= GATHER) return { level: want, up: 0, down: 0, hot };
  if (down >= CLEAR) return { level: want, up: 0, down: 0, hot };
  return { level: was.level, up, down, hot };
}

const GB = 2 ** 30;
/** "node 340%, Docker 120%" and "Chrome 9.2 GB, node 6 GB", from the reading's `top`. */
export const users = (top) => ({
  cpu: (top?.cpu ?? []).map((p) => `${p.name} ${Math.round(p.percent)}%`).join(", "),
  memory: (top?.memory ?? []).map((p) => `${p.name} ${(p.bytes / GB).toFixed(1).replace(/\.0$/, "")} GB`).join(", "),
});

/** What the clouds say when you point at them. */
export function forecast(level, gauges, top) {
  const by = users(top);
  const cpu = gauges.find((g) => g.id === "cpu"), memory = gauges.find((g) => g.id === "memory");
  const lines = [level === 2 ? "This Mac is out of breath" : "This Mac is working hard"];
  if (cpu) lines.push(`CPU ${cpu.percent}%${by.cpu ? `: ${by.cpu}` : ""}`);
  if (memory) lines.push(`Memory ${memory.percent}%${by.memory ? `: ${by.memory}` : ""}`);
  return lines.join(" · ");
}
