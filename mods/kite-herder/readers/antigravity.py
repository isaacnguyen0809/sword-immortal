"""Antigravity's command line, agy: ~/.gemini/antigravity-cli. While a conversation is open, agy holds a lock that is named after it."""

import json
import os
import re
import time

from .files import TAILS, lines, opened, programs, stamp, tail, within
from .folders import repo
from .words import headline, told

ROOT = os.path.expanduser("~/.gemini/antigravity-cli")
ID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
QUIET = 20 * 60  # s without a word: a sub-agent that was cut off never says it finished


def held(pid):
    """The conversations a process has open."""
    return {m[1] for m in (re.search(rf"/presence/({ID})\.lock$", path) for path in opened(pid)) if m}


def written(conversation):
    # transcript.jsonl beside it cuts long answers.
    return os.path.join(ROOT, "brain", conversation, ".system_generated", "logs", "transcript_full.jsonl")


def steps(path, size, limit):
    """The steps of a conversation, the newest first."""
    for raw in reversed(tail(path, size, limit)):
        try:
            step = json.loads(raw)
        except ValueError:
            continue
        if isinstance(step, dict):
            yield step


def typed(step):
    """The words of a prompt the person typed, without what agy adds around them."""
    if step.get("type") != "USER_INPUT" or step.get("source") != "USER_EXPLICIT":
        return None
    text = step.get("content") or ""
    asked = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", text, re.S)
    return (asked[1] if asked else re.sub(r"<([A-Z_]+)>.*?</\1>", "", text, flags=re.S)).strip() or None


def transcript(path, size):
    """The newest answer, prompt and context size, what it is doing, and the sub-agents it started: {id: {name, begun, heard}}."""
    out, crew = {}, {}
    for limit in TAILS:
        out, crew, heard, begun, newest = {}, {}, {}, [], None
        for step in steps(path, size, limit):
            newest = newest or step
            text, calls = (step.get("content") or "").strip(), step.get("tool_calls") or []
            if step.get("type") == "PLANNER_RESPONSE":
                # The last request as it was sent. What it answered counts its thoughts too, and those aren't kept.
                sent = (step.get("input_tokens") or 0) + (step.get("cache_read_tokens") or 0)
                if sent:
                    out.setdefault("context", sent)
                if step.get("model"):
                    out.setdefault("model", step["model"])
                if text and "answer" not in out:
                    out["answer"], out["at"] = text, stamp(step.get("created_at"))
                if "prompt" not in out and "doing" not in out:
                    about = next((c["args"]["toolSummary"] for c in reversed(calls) if isinstance(c, dict) and isinstance(c.get("args"), dict) and c["args"].get("toolSummary")), None)
                    if about or text:
                        out["doing"] = str(about) if about else headline(text)
                roles = [(c.get("args") or {}).get("Role") for c in calls if isinstance(c, dict) and c.get("name") == "invoke_subagent"]
                if roles:
                    # The answers to the calls follow in their order, and this goes backwards.
                    for (child, at), role in zip(reversed(begun), roles if len(roles) == len(begun) else [None] * len(begun)):
                        crew[child] = {"name": str(role or "Sub-agent")[:80], "begun": at, "heard": heard.get(child)}
                    begun = []
            elif step.get("type") == "SYSTEM_MESSAGE":
                for sender in re.findall(rf"\bsender=({ID})(?!/)", text):
                    heard.setdefault(sender, stamp(step.get("created_at")))
            elif step.get("type") == "GENERIC" and "subagent" in text:
                begun += [(child, stamp(step.get("created_at")) or 0) for child in reversed(re.findall(rf'"conversationId":\s*"({ID})"', text))]
            elif "prompt" not in out and typed(step):
                out["prompt"], out["unanswered"] = typed(step)[:400], "answer" not in out
        # Words with nothing to follow are the answer, unless it waits for someone.
        out["over"] = bool(newest and newest.get("content") and newest.get("type") == "PLANNER_RESPONSE" and not newest.get("tool_calls"))
        need = {"answer", "context", "prompt"} if limit == TAILS[0] else {"answer", "context"}
        if size <= limit or need <= out.keys():
            break
    return out, crew


def at_work(crew, idle):
    """Those of the sub-agents that still work, oldest first. One is done when it has reported and written nothing since."""
    out = []
    for child, c in sorted(crew.items(), key=lambda x: x[1]["begun"]):
        try:
            wrote = os.stat(written(child)).st_mtime
        except OSError:
            wrote = c["begun"] / 1000  # its first line can come a moment later
        silent = time.time() - wrote
        if silent < (180 if idle else QUIET) and (c["heard"] is None or wrote > c["heard"] / 1000 + 5):
            out.append({"id": child, "name": c["name"]})
    return out


def thread(terminal, known):
    open_ = next((h for h in map(held, within(int(terminal["pid"]))) if h), set())
    if len(open_) != 1:
        return None
    session = open_.pop()
    path = written(session)
    try:
        info = os.stat(path)
    except OSError:
        info = None  # nobody has said a word in it
    said, crew = transcript(path, info.st_size) if info else ({}, {})
    helpers = at_work(crew, terminal.get("status") != "working")
    sig = f"{session}:{info.st_size if info else 0}:{info.st_mtime_ns if info else 0}:{','.join(h['id'][-6:] for h in helpers)}"
    if sig == known:
        return {"same": True}
    if said.pop("over", True) and not helpers:
        said.pop("doing", None)
    return {"sig": sig, "session": session, "repo": repo(terminal.get("cwd") or ""), "crew": helpers, **said, **told(said.get("answer"))}


def quota():
    return None  # agy asks for it over the network and keeps none of it


def prompts(since):
    for row in lines(os.path.join(ROOT, "history.jsonl")):
        at = row.get("timestamp")
        # The first prompt is noted twice, once before the conversation has an id.
        if row.get("conversationId") and row.get("workspace") and isinstance(at, (int, float)) and at >= since and row.get("type") != "slash_command":
            yield {"id": row["conversationId"], "folder": row["workspace"], "at": at, "words": str(row.get("display") or "").strip()}


called = None


def closed(session):
    global called
    # What agy deletes leaves its words behind in brain/, so only the conversation's own file tells.
    if not any(os.path.exists(os.path.join(ROOT, "conversations", session["id"] + kind)) for kind in (".db", ".pb")):
        return None
    called = titles() if called is None else called
    return called.get(session["id"]) or ""


def titles():
    """What agy calls its conversations. Only its database says that; without it their last prompt has to do."""
    import sqlite3
    path = os.path.join(ROOT, "conversation_summaries.db")
    # Nobody has it open when there is no log beside it. Then it is read as it lies, or SQLite would leave files there.
    how = "mode=ro" if os.path.exists(path + "-wal") else "immutable=1"
    try:
        db = sqlite3.connect(f"file:{path.replace('%', '%25').replace('?', '%3f').replace('#', '%23')}?{how}", uri=True, timeout=0.2)
        try:
            return dict(db.execute("select conversation_id, title from conversation_summaries where title <> '' order by last_modified_time desc limit 1000"))
        finally:
            db.close()
    except sqlite3.Error:
        return {}


def running():
    return {c for pid in programs("agy") for c in held(pid)}
