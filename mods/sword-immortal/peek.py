"""Read-only facts about the agents' sessions on this Mac, for the Sword Immortal layout of Herdr.

    peek.py '{"threads": {"t9r": {"agent": "claude", "pid": 1234, "title": "...", "cwd": "...", "status": "working"}}, "known": {"t9r": "<sig>"}}'
    peek.py '{"launch": true}'

Prints one JSON object. How each agent keeps its sessions is known to its file in readers/.
Never writes, never uses the network. Transcripts are read from the end, only as far as needed.
Standard library only; anything missing or malformed is left out instead of raising.
What a reader stumbled over is listed under "trouble", for whoever runs this by hand.
"""

import importlib
import json
import os
import sys
import time

sys.dont_write_bytecode = True  # Herdr watches this folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from readers.folders import around, repo, top  # noqa: E402

AGENTS = ("claude", "codex", "antigravity")
DAY = 86400e3
trouble = {}


def ask(agent, what, *given, otherwise=None):
    """One reader's answer. Whatever goes wrong in it stays its own: the other agents still get their words."""
    if agent not in AGENTS:
        return otherwise
    try:
        found = getattr(importlib.import_module(f"readers.{agent}"), what)(*given)
        return list(found) if what == "prompts" else found
    except Exception as e:  # noqa: BLE001
        trouble[agent] = f"{what}: {type(e).__name__}: {e}"
        return otherwise


def launch(now=None):
    """Where work happens lately, recent sessions that can be picked up again (none that is open now), and the other project folders."""
    now = now or time.time() * 1000
    folders, sessions = {}, {}
    for agent in AGENTS:
        live = ask(agent, "running", otherwise=set())
        for p in ask(agent, "prompts", now - 60 * DAY, otherwise=[]):
            cwd, at, sid, words = p["folder"], p["at"], p["id"], p["words"]
            seen = folders.setdefault(cwd, {"path": cwd, "score": 0.0, "at": 0, "agent": agent})
            seen["score"] += 0.5 ** ((now - at) / (10 * DAY))
            if at > seen["at"]:
                seen["at"], seen["agent"] = at, agent
            if sid and sid not in live and now - at < 14 * DAY:
                entry = sessions.setdefault(sid, {"id": sid, "agent": agent, "cwd": cwd, "at": 0, "prompt": ""})
                entry["at"] = max(entry["at"], at)
                if words and not words.startswith("/"):
                    entry["prompt"] = words[:160]
    there = [p for p in sorted(folders.values(), key=lambda p: -p["score"]) if os.path.isdir(p["path"])]
    places = there[:24]
    for p in places:
        p["name"], p["score"], p["top"] = "~" if p["path"] == os.path.expanduser("~") else os.path.basename(p["path"]), round(p["score"], 2), top(p["path"])
    shown = {p["path"] for p in places}
    others = [{"path": p, "name": os.path.basename(p), "top": p if git else None}
              for p, git in sorted(around([p["path"] for p in there]).items(), key=lambda f: (os.path.basename(f[0]).lower(), f[0])) if p not in shown]
    recent = []
    for s in sorted(sessions.values(), key=lambda s: -s["at"]):
        name = ask(s["agent"], "closed", s)
        if name is None or not os.path.isdir(s["cwd"]):
            continue
        s["title"] = name or s["prompt"]
        s["repo"], s["top"] = repo(s["cwd"])["name"], top(s["cwd"])
        if s["title"]:
            recent.append(s)
        if len(recent) >= 40:
            break
    return {"folders": places, "sessions": recent, "others": others}


def main(request):
    trouble.clear()
    if request.get("launch"):
        out = launch()
    else:
        known, threads = request.get("known") or {}, {}
        for address, terminal in (request.get("threads") or {}).items():
            found = ask(terminal.get("agent"), "thread", terminal, known.get(address)) if isinstance(terminal, dict) else None
            if found:
                threads[address] = found
        quota = {agent: ask(agent, "quota") for agent in AGENTS}
        out = {"threads": threads, "quota": {agent: q for agent, q in quota.items() if q}}
    return {**out, "trouble": trouble} if trouble else out


if __name__ == "__main__":
    json.dump(main(json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}), sys.stdout, ensure_ascii=False)
