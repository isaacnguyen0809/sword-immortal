// This Mac's numbers, from two readings of vitals.py. No Herdr imports, so `bun test` can run it.

import { users } from "./weather.js";

const GB = 2 ** 30;
const TICKS = 2 ** 32; // the kernel's counters are 32 bits wide and start over
// Free disk space that is getting short, and that is nearly gone.
const LOW = [25e9, 10e9];

const clamp = (n) => Math.max(0, Math.min(100, Math.round(n)));

/** How much of every core together was busy between two readings, in percent. */
function busy(before, now) {
  if (!before?.cpu || !now?.cpu) return null;
  const [user, system, idle, nice] = now.cpu.map((n, i) => (n - before.cpu[i] + TICKS) % TICKS);
  const all = user + system + idle + nice;
  return all > 0 ? clamp((100 * (all - idle)) / all) : null;
}

/** Bytes a second each way between two readings. */
export function traffic(before, now) {
  const seconds = (now?.at - before?.at) / 1000;
  if (!before?.network || !now?.network || !(seconds > 0)) return null;
  // A port that went away takes its bytes along.
  const each = (way) => Math.max(0, now.network[way] - before.network[way]) / seconds;
  return { down: each("down"), up: each("up") };
}

export function rate(bytes) {
  if (bytes >= 999500) return `${(bytes / 1e6).toFixed(bytes < 9.95e6 ? 1 : 0)} MB/s`;
  return `${bytes > 0 ? Math.max(1, Math.round(bytes / 1000)) : 0} KB/s`;
}

const disk = (bytes) => (bytes >= 1e12 ? `${(bytes / 1e12).toFixed(1)} TB` : `${Math.round(bytes / 1e9)} GB`);
const ram = (bytes) => `${(bytes / GB).toFixed(1).replace(/\.0$/, "")}`;

/**
 * The gauges: `level` is 0 when all is well, 1 when it is getting short, 2 when it needs you.
 * Memory goes by the pressure macOS reports, because a Mac fills its memory on purpose.
 */
export function gauges(before, now, top) {
  const list = [], by = users(top);
  const who = (names) => (names ? ` · ${names}` : "");
  const cpu = busy(before, now);
  if (cpu !== null) list.push({ id: "cpu", name: "CPU", percent: cpu, level: cpu >= 90 ? 1 : 0, tip: `CPU: ${cpu}% busy${who(by.cpu)}` });
  if (now?.memory) {
    const { used, total, swap, pressure } = now.memory;
    const level = pressure >= 4 ? 2 : pressure >= 2 ? 1 : 0;
    list.push({ id: "memory", name: "Memory", percent: clamp((100 * used) / total), level, tip: `Memory: ${ram(used)} of ${ram(total)} GB used · ${ram(swap)} GB swapped · ${["no pressure", "under pressure", "critical pressure"][level]}${who(by.memory)}` });
  }
  if (now?.disk) {
    const { free, total } = now.disk;
    list.push({ id: "disk", name: "Disk", percent: clamp(100 - (100 * free) / total), level: free < LOW[1] ? 2 : free < LOW[0] ? 1 : 0, tip: `Disk: ${disk(free)} free of ${disk(total)}` });
  }
  return list;
}
