// What differs from one agent to the next once it runs here: how to pick a session up again, and how to tell it not to ask.
// No Herdr imports, so `bun test` can run it. How each keeps its sessions is known to its file in readers/.

// By the keys of Herdr's programs.json. An agent that isn't here can be started all the same.
const HOW = {
  claude: { again: (id) => ["--resume", id], skip: "--dangerously-skip-permissions" },
  codex: { again: (id) => ["resume", id], skip: "--dangerously-bypass-approvals-and-sandbox" },
  antigravity: { again: (id) => ["--conversation", id], skip: "--dangerously-skip-permissions" },
};

/** The command that starts an agent, or picks up one of its sessions. */
export function command(agent, { skips = false, session = null } = {}) {
  const how = HOW[agent.key];
  return [...agent.run, ...(skips && how ? [how.skip] : []), ...(session && how ? how.again(session) : [])];
}

/** Do most of an agent's running sessions skip its questions? Null while none runs. Each agent for itself: what one may do says nothing about another. */
export function skipping(agent, terminals) {
  const flag = HOW[agent.key]?.skip;
  const running = terminals.filter((t) => t.state === "live" && t.report && t.program?.key === agent.key && t.foreground?.name === agent.run[0] && Array.isArray(t.foreground.argv));
  return flag && running.length ? running.filter((t) => t.foreground.argv.includes(flag)).length * 2 > running.length : null;
}

/** The first of these agents that is installed, else any that is, else null. */
export const first = (installed, ...keys) => keys.map((key) => installed.find((a) => a.key === key)).find(Boolean) ?? installed[0] ?? null;

/** The round Tab goes through: who would start, then those you used last, then the rest as Herdr lists them. `used`: folders and sessions of the histories, with their `agent` and `at`. */
export function round(installed, start, used) {
  const last = (key) => Math.max(0, ...used.filter((u) => u.agent === key).map((u) => u.at ?? 0));
  return [...installed].sort((a, b) => (b.key === start) - (a.key === start) || last(b.key) - last(a.key));
}

/** The agent after this one, or before it. */
export function another(installed, key, by = 1) {
  const at = installed.findIndex((a) => a.key === key);
  return installed[(at + by + installed.length) % installed.length] ?? null;
}

/** Whether these threads are of more than one agent. Only then does each say whose it is. */
export const mixed = (rows) => new Set(rows.filter((r) => !r.id.startsWith("tab:")).map((r) => r.program?.key)).size > 1;

/** Whose quota to show: that of the agent in front, else what was shown before, among those that have numbers. */
export const whose = (quotas, front, before) => [front, before, "claude", ...Object.keys(quotas ?? {})].find((key) => quotas?.[key]) ?? null;
