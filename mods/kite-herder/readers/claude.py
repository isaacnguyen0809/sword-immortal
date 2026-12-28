"""Claude Code: $CLAUDE_CONFIG_DIR or ~/.claude. It lists its running sessions by process id."""

import glob
import json
import os
import re
import time

from .files import TAILS, load, stamp, tail
from .folders import repo
from .words import told

ROOT = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text") or "" for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def typed(record):
    """The words of a prompt the person typed, or None for tool results and injected text."""
    if record.get("isMeta") or record.get("isSidechain") or record.get("isCompactSummary"):
        return None
    content = (record.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return None
    text = re.sub(r"<(system-reminder|local-command-\w+|command-\w+)>.*?</\1>", "", text_of(content), flags=re.S).strip()
    return None if not text or text.startswith(("<", "[Request interrupted")) else text


def link(url):
    m = re.search(r"/(merge_requests|pull)/(\d+)", url or "")
    return {"url": url, "label": ("!" if m[1] == "merge_requests" else "#") + m[2]} if m else None


def transcript(path, size):
    """The newest answer, prompt, context size and MR links of the main conversation."""
    out = {}
    for limit in TAILS:
        out, links = {}, {}
        for raw in reversed(tail(path, size, limit)):
            if b'"type":' not in raw:
                continue
            pr = b'"pr-link"' in raw
            turn = b'"assistant"' in raw or b'"user"' in raw
            if not (pr or turn or b"compact_boundary" in raw):
                continue
            try:
                record = json.loads(raw)
            except ValueError:
                continue
            kind = record.get("type")
            if kind == "pr-link":
                found = link(record.get("prUrl"))
                if found and len(links) < 3:
                    links.setdefault(found["url"], found)
            elif kind == "system" and record.get("subtype") == "compact_boundary":
                out.setdefault("context", None)
            elif kind == "assistant" and not record.get("isSidechain"):
                message = record.get("message") or {}
                usage = message.get("usage") or {}
                used = sum(usage.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
                if used and message.get("model") != "<synthetic>":
                    out.setdefault("context", used)
                    out.setdefault("model", message.get("model"))
                text = text_of(message.get("content")).strip()
                if text and "answer" not in out:
                    out["answer"] = text
                    out["at"] = stamp(record.get("timestamp"))
            elif kind == "user" and "prompt" not in out:
                words = typed(record)
                if words:
                    out["prompt"], out["unanswered"] = words[:400], "answer" not in out
        if links:
            out["links"] = list(links.values())
        # The prompt of a long turn can be far back: worth one step further, not a third.
        need = {"answer", "context", "prompt"} if limit == TAILS[0] else {"answer", "context"}
        if size <= limit or need <= out.keys():
            break
    return out


def locate(session):
    sid, cwd = session.get("sessionId"), session.get("cwd") or ""
    if not re.fullmatch(r"[0-9a-fA-F-]{8,64}", sid or ""):
        return None
    path = os.path.join(ROOT, "projects", re.sub(r"[^A-Za-z0-9]", "-", cwd), sid + ".jsonl")
    if os.path.exists(path):
        return path
    return next(iter(glob.glob(os.path.join(ROOT, "projects", "*", sid + ".jsonl"))), None)


QUIET = 20 * 60  # s without a word: a sub-agent that was cut off never says it finished


def crew(path, idle):
    """The sub-agents at work for a session, oldest first: what each was asked to do."""
    out, now = [], time.time()
    folder = os.path.join(path[: -len(".jsonl")], "subagents")
    try:
        entries = [e for e in os.scandir(folder) if e.name.endswith(".meta.json")]
    except OSError:
        return out
    for e in entries:
        begun = heard = e.stat().st_mtime
        try:
            heard = max(heard, os.stat(e.path[: -len(".meta.json")] + ".jsonl").st_mtime)
        except OSError:
            pass  # its first line can come a moment after it is listed
        # With the main turn over, one that is silent was stopped.
        if now - heard > (180 if idle else QUIET):
            continue
        meta = load(e.path)
        if isinstance(meta, dict) and not meta.get("finished"):
            out.append((begun, e.name, meta.get("description") or meta.get("agentType") or "Sub-agent"))
    return [{"id": name[: -len(".meta.json")], "name": str(said)[:80]} for _, name, said in sorted(out)]


def thread(terminal, known):
    session = load(os.path.join(ROOT, "sessions", f"{int(terminal['pid'])}.json"))
    if not isinstance(session, dict):
        return None
    path = locate(session)
    try:
        info = os.stat(path) if path else None
    except OSError:
        info = None
    helpers = crew(path, session.get("status") == "idle") if path else []
    # While it waits for them its own transcript stands still.
    sig = f"{session.get('sessionId')}:{info.st_size if info else 0}:{info.st_mtime_ns if info else 0}:{session.get('status')}:{','.join(h['id'][-6:] for h in helpers)}"
    if sig == known:
        return {"same": True}
    out = {"sig": sig, "session": session.get("sessionId"), "status": session.get("status"), "repo": repo(session.get("cwd") or ""), "crew": helpers}
    if info:
        try:
            out.update(transcript(path, info.st_size))
        except OSError:
            pass
    out.update(told(out.get("answer")))
    return out


def quota():
    """Plan usage as the usage mod last cached it (no request is made)."""
    files = glob.glob(os.path.join(ROOT, "plugins", "store", "usage_*.json"))
    best = None
    for path in files:
        data = (load(path) or {}).get("quota")
        if isinstance(data, dict) and (best is None or (data.get("fetchedAt") or 0) > (best.get("fetchedAt") or 0)):
            best = data
    if not best:
        return None
    rows = [best.get("session"), best.get("week"), *(best.get("models") or [])]
    meters = [{"label": r.get("label") or "", "percent": r["percent"], "resets": stamp(r.get("resetsAt"))}
              for r in rows if isinstance(r, dict) and isinstance(r.get("percent"), (int, float))]
    return {"at": best.get("fetchedAt"), "meters": meters} if meters else None


def title(path):
    """A closed session's name, from the end of its transcript."""
    try:
        lines = tail(path, os.path.getsize(path), 128 << 10)
    except OSError:
        return None
    for raw in reversed(lines):
        if b"-title" in raw:
            try:
                record = json.loads(raw)
            except ValueError:
                continue
            name = record.get("customTitle") or record.get("aiTitle")
            if name:
                return name
    return None


def running():
    """Ids of the sessions open right now, in any terminal."""
    ids = set()
    for path in glob.glob(os.path.join(ROOT, "sessions", "*.json")):
        try:
            os.kill(int(os.path.basename(path)[:-5]), 0)
        except (OSError, ValueError):
            continue
        ids.add((load(path) or {}).get("sessionId"))
    return ids


def prompts(since):
    try:
        f = open(os.path.join(ROOT, "history.jsonl"), encoding="utf-8", errors="replace")
    except OSError:
        return
    with f:
        for raw in f:
            try:
                row = json.loads(raw)
            except ValueError:
                continue
            at = row.get("timestamp")
            if isinstance(at, (int, float)) and at >= since and row.get("project"):
                yield {"id": row.get("sessionId"), "folder": row["project"], "at": at, "words": (row.get("display") or "").strip()}


def closed(session):
    path = locate({"sessionId": session["id"], "cwd": session["cwd"]})
    return (title(path) or "") if path else None
