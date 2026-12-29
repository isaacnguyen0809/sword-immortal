"""Codex: $CODEX_HOME or ~/.codex. Its program keeps the files of its sessions open, which tells the one in a terminal.

A session is a "rollout" of JSON lines, under the day it began. Only its first line says whose it is:
a sub-agent's file goes on with a copy of its parent's lines, the first line of the parent among them.
"""

import glob
import json
import os
import re
import time
from functools import lru_cache

from .files import TAILS, lines, opened, programs, stamp, tail, within
from .folders import repo
from .words import headline, told

ROOT = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
ID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
QUIET = 20 * 60  # s without a word: a sub-agent that was cut off never says it finished
MOST = 1500  # session files to look into for the launcher, the newest first
TURNS = ("task_started", "task_complete", "turn_aborted")
TELLING = re.compile(rb'"(?:task_started|task_complete|turn_aborted|token_count|UserMessage|AgentMessage|turn_context|compacted)"')

read = set()  # the files that were read in this run


def held(pid):
    """The sessions a process has open, sub-agents' too: {id: path}. The path is None while nobody has said a word in one."""
    found = {}
    for path in opened(pid):
        rollout = re.search(rf"/rollout-[^/]*-({ID})\.jsonl$", path)
        lock = re.search(rf"/thread-writer-locks/({ID})\.lock$", path)
        if rollout:
            found[rollout[1]] = path
        elif lock:
            found.setdefault(lock[1], None)
    return found


def about(path):
    """What a session's file says about itself."""
    try:
        with open(path, "rb") as f:
            said = json.loads(f.readline(1 << 20)).get("payload")
    except (OSError, ValueError, AttributeError):
        return {}
    return said if isinstance(said, dict) else {}


def own(meta):
    """Is it a person's session? Sub-agents and reviewers have a source of several parts, and `codex exec` belongs to a program."""
    return isinstance(meta.get("source"), str) and meta["source"] not in ("exec", "mcp") and meta.get("thread_source") in (None, "user")


def names():
    """What the sessions are called. A new name is added at the end."""
    return named(os.path.join(ROOT, "session_index.jsonl"))


@lru_cache(maxsize=2)
def named(path):
    return {row["id"]: " ".join(str(row["thread_name"]).split()) for row in lines(path) if row.get("id") and row.get("thread_name")}


def shows(title, name, folder):
    """Does a terminal's title show this name? Codex writes "⠙ name | folder" and cuts a long name."""
    bare = lambda s: re.sub(r"^\W+", "", " ".join(s.split()))
    name, title, place = bare(name or ""), bare(title), os.path.basename(folder)
    if title == place:
        return False  # a session without a name yet
    if title.endswith(f" | {place}"):
        title = title[: -len(f" | {place}")]
    for part in {title, *map(bare, title.split(" | "))}:
        cut = re.sub(r"(?:\.\.\.|…)$", "", part)
        if name and (part == name or (cut != part and len(cut) >= 8 and name.startswith(cut.rstrip()))):
            return True
    return False


def which(terminal):
    """The session in a terminal and all that its program has open: (id, {id: path}), or (None, {}) when that isn't certain."""
    pid, title, cwd = int(terminal["pid"]), terminal.get("title") or "", terminal.get("cwd") or ""
    here = within(pid)
    mine = next((h for h in map(held, here) if h), None)
    if mine:
        able = [i for i, path in mine.items() if path is None or own(about(path))]
        if len(able) > 1:
            # It also keeps open what you left with /new or /resume. The title names the one on screen, or none if that one has no name yet.
            shown = [i for i in able if shows(title, names().get(i), cwd)]
            able = shown or [i for i in able if i not in names()]
        return (able[0], mine) if len(able) == 1 else (None, {})
    # Typed by hand, `codex` works through a server that all terminals share: only name and folder together tell its sessions apart.
    found = []
    for server in programs("codex"):
        if server not in here:
            theirs = held(server)
            found += [(i, theirs) for i, path in theirs.items() if path and shows(title, names().get(i), cwd) and own(about(path)) and same(about(path).get("cwd"), cwd)]
    return found[0] if len(found) == 1 else (None, {})


def same(a, b):
    return bool(a and b) and os.path.realpath(a) == os.path.realpath(b)


def crew(root, sessions):
    """The sub-agents at work for a session, oldest first. A finished one's file stays open, so its last turn decides."""
    out = []
    for i, path in sorted(sessions.items()):
        try:
            info = os.stat(path) if path and i != root else None
        except OSError:
            info = None
        if not info or time.time() - info.st_mtime > QUIET:
            continue
        meta = about(path)
        if meta.get("thread_source") != "subagent" or meta.get("session_id") != root:
            continue
        turn = next((t for t in map(turned, reversed(tail(path, info.st_size, TAILS[0]))) if t), "task_started")
        if turn == "task_started":
            task = (meta.get("agent_path") or "").rsplit("/", 1)[-1].replace("_", " ").strip()
            out.append({"id": i, "name": (task[:1].upper() + task[1:] or meta.get("agent_nickname") or "Sub-agent")[:80]})
    return out


def turned(raw):
    """Which step of a turn a line tells of, or None."""
    if not any(t.encode() in raw for t in TURNS):
        return None
    try:
        record = json.loads(raw)
    except ValueError:
        return None
    what = (record.get("payload") or {}).get("type") if isinstance(record, dict) and record.get("type") == "event_msg" else None
    return what if what in TURNS else None


def text_of(item):
    return "\n".join(c.get("text") or "" for c in item.get("content") or [] if isinstance(c, dict)).strip()


def transcript(path, size):
    """The newest answer (in the middle of a turn, its newest words), prompt and context size, and what a turn that still runs is doing."""
    out = {}
    for limit in TAILS:
        out, turn = {}, None
        for raw in reversed(tail(path, size, limit)):
            if not TELLING.search(raw):
                continue
            try:
                record = json.loads(raw)
            except ValueError:
                continue
            said = record.get("payload") if isinstance(record, dict) else None
            if not isinstance(said, dict):
                continue
            kind = said.get("type") if record.get("type") == "event_msg" else record.get("type")
            if kind in TURNS:
                turn = turn or kind
                if kind == "task_complete" and said.get("last_agent_message") and "answer" not in out:
                    out["answer"], out["at"] = said["last_agent_message"].strip(), stamp(record.get("timestamp"))
            elif kind == "token_count" and said.get("info"):
                used = (said["info"].get("last_token_usage") or {}).get("total_tokens")
                if used:
                    out.setdefault("context", used)
                    out.setdefault("window", said["info"].get("model_context_window"))
            elif kind == "compacted":
                out.setdefault("context", None)
            elif kind == "turn_context" and said.get("model"):
                out.setdefault("model", said["model"])
            elif kind == "item_completed":
                item = said.get("item") or {}
                words = text_of(item)
                if item.get("type") == "UserMessage" and "prompt" not in out and words:
                    out["prompt"], out["unanswered"] = words[:400], "answer" not in out
                elif item.get("type") == "AgentMessage" and words:
                    if "answer" not in out:
                        out["answer"], out["at"] = words, stamp(record.get("timestamp"))
                    if not turn:
                        out.setdefault("doing", headline(words))
        if turn in ("task_complete", "turn_aborted"):
            out.pop("doing", None)
        # The prompt of a long turn can be far back: worth one step further, not a third.
        need = {"answer", "context", "prompt"} if limit == TAILS[0] else {"answer", "context"}
        if size <= limit or need <= out.keys():
            break
    return out


def thread(terminal, known):
    session, sessions = which(terminal)
    if not session:
        return None
    path, helpers = sessions[session], crew(session, sessions)
    info = os.stat(path) if path else None
    name = names().get(session)
    sig = f"{session}:{info.st_size if info else 0}:{info.st_mtime_ns if info else 0}:{name}:{','.join(h['id'][-6:] for h in helpers)}"
    if path:
        read.add(path)
    if sig == known:
        return {"same": True}
    out = {"sig": sig, "session": session, "repo": repo((about(path).get("cwd") if path else None) or terminal.get("cwd") or ""), "crew": helpers}
    if name:
        out["title"] = name
    if info:
        out.update(transcript(path, info.st_size))
        out.update(told(out.get("answer")))
    return out


def quota():
    """The limits as Codex noted them after its last answer (no request is made)."""
    days = sorted(glob.glob(os.path.join(ROOT, "sessions", "*", "*", "*")))[-3:]
    files = {*read, *(p for day in days for p in glob.glob(os.path.join(day, "rollout-*.jsonl")))}
    dated = []
    for path in files:
        try:
            info = os.stat(path)
        except OSError:
            continue
        dated.append((info.st_mtime, info.st_size, path))
    for _, size, path in sorted(dated, reverse=True)[:4]:
        for raw in reversed(tail(path, size, TAILS[0])):
            if b'"rate_limits"' not in raw:
                continue
            try:
                record = json.loads(raw)
                limits = record["payload"]["rate_limits"]
                meters = [meter(limits[part]) for part in ("primary", "secondary") if limits.get(part)]
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if meters:
                return {"at": stamp(record.get("timestamp")), "meters": meters}
    return None


def meter(limit):
    minutes, resets = limit.get("window_minutes") or 0, limit.get("resets_at")
    label = {300: "5h", 10080: "wk"}.get(minutes) or (f"{round(minutes / 1440)}d" if minutes >= 1440 else f"{round(minutes / 60)}h")
    over = bool(resets) and resets < time.time()  # nothing was used since, as far as this Mac knows
    return {"label": label, "percent": 0 if over else round(limit["used_percent"]), "resets": None if over or not resets else int(resets * 1000), "length": minutes * 60000 or None}


found = {}  # where the sessions are that prompts() told of


def prompts(since):
    typed = {}
    for row in lines(os.path.join(ROOT, "history.jsonl")):
        if row.get("session_id") and isinstance(row.get("ts"), (int, float)):
            typed.setdefault(row["session_id"], []).append((row["ts"] * 1000, str(row.get("text") or "").strip()))
    dated = []
    for path in glob.glob(os.path.join(ROOT, "sessions", "*", "*", "*", "rollout-*.jsonl")):
        try:
            dated.append((os.stat(path).st_mtime * 1000, path))
        except OSError:
            continue
    for at, path in sorted(dated, reverse=True)[:MOST]:
        if at < since:
            break
        meta = about(path)
        if not own(meta) or not meta.get("id") or not meta.get("cwd"):
            continue
        found[meta["id"]] = path
        # What is typed in Codex's own app isn't in the history: such a session counts once.
        for when, words in typed.get(meta["id"]) or [(at, "")]:
            if when >= since:
                yield {"id": meta["id"], "folder": meta["cwd"], "at": when, "words": words}


def closed(session):
    path = found.get(session["id"])
    if not path:
        return None
    return names().get(session["id"]) or ("" if session.get("prompt") else first(path))


def first(path):
    """The first thing that was asked in a session."""
    with open(path, "rb") as f:
        for raw in f.read(TAILS[1]).split(b"\n"):
            if b'"UserMessage"' in raw:
                try:
                    return text_of(json.loads(raw)["payload"]["item"])[:160]
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    return ""


def running():
    return {i for pid in programs("codex") for i in held(pid)}
