"""Read-only facts about local Claude Code sessions, for the Kite Herder layout of Herdr.

    peek.py '{"threads": {"t9r": 1234}, "known": {"t9r": "<sig>"}}'
    peek.py '{"launch": true}'

Reads the Claude config folder ($CLAUDE_CONFIG_DIR or ~/.claude) and prints one JSON object.
Never writes, never uses the network. Transcripts are read from the end, only as far as needed.
Standard library only; anything missing or malformed is left out instead of raising.
"""

import glob
import json
import os
import re
import sys
import time
from datetime import datetime

ROOT = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
TAILS = (256 << 10, 2 << 20, 16 << 20)
ANSWER_MAX = 6000

# How a turn hands the ball back when it doesn't end in a question mark.
ASK = re.compile(
    r"\b(?:cần (?:anh|bạn|em)\b|(?:anh|bạn|em) (?:cần|chọn|quyết)\b|chờ (?:anh|bạn)\b|"
    r"nếu (?:anh|bạn) (?:đồng ý|muốn|duyệt)|(?:hãy )?trả lời\b.{0,40}[\"“:]|"
    r"(?:reply|answer) with\b|tell me\b|let me know\b|i need (?:you|your)\b|your call\b|"
    r"(?:needs?|waiting (?:for|on)) (?:you|your)\b|say the word\b|do you want\b|if you(?:'d| would)? (?:like|want|agree))",
    re.I,
)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def stamp(text):
    """ISO time to epoch ms, or None."""
    try:
        return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)
    except (AttributeError, ValueError):
        return None


def plain(line):
    """One Markdown line as the words a person reads."""
    line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
    line = re.sub(r"^\s*(?:#{1,6}\s+|>\s?|[-*+]\s+|\d+[.)]\s+)+", "", line)
    line = re.sub(r"(\*\*|__|`)", "", line)
    line = re.sub(r"(?<!\w)[*_](\S.*?\S|\S)[*_](?!\w)", r"\1", line)
    return re.sub(r"\s+", " ", line).strip()


def prose(text):
    """The answer's readable lines: no code blocks, tables or rules."""
    out, fence = [], False
    for raw in text.split("\n"):
        if re.match(r"\s*(?:```|~~~)", raw):
            fence = not fence
            continue
        if fence or re.match(r"\s*\|", raw) or re.fullmatch(r"\s*(?:[-*_]\s*){3,}", raw):
            continue
        line = plain(raw)
        if line:
            out.append((line, bool(re.match(r"\s*#{1,6}\s", raw))))
    return out


def sentences(line):
    return [s for s in re.split(r"(?<=[.!?…])\s+(?=[\"“(]?[^\s\da-z])", line) if s]


def headline(text):
    """What came out of the turn: the first sentence that isn't a heading."""
    lines = prose(text)
    body = [line for line, heading in lines if not heading] or [line for line, _ in lines]
    if not body:
        return ""
    first = sentences(body[0])
    said = first[0] if first else body[0]
    # "Done." alone says nothing: take the next sentence too.
    if len(said) < 24:
        rest = first[1:] or [s for line in body[1:2] for s in sentences(line)]
        said = " ".join([said, *rest[:1]])
    return said


def ask(text):
    """What the turn asks of the person, from its last lines, or None."""
    lines = [line for line, _ in prose(text)]
    for i in range(len(lines) - 1, max(-1, len(lines) - 5), -1):
        line = lines[i]
        # "Cần bạn giúp:" introduces the ask: the next line says what.
        if line.endswith(":") and len(line) < 40 and i + 1 < len(lines):
            line = f"{line} {lines[i + 1]}"
        parts = sentences(line)
        for part in reversed(parts):
            if part.rstrip("\"”')* ").endswith("?"):
                return part
        if ASK.search(line):
            return next((p for p in parts if ASK.search(p)), line)
    return None


def tail(path, size, limit):
    with open(path, "rb") as f:
        f.seek(max(0, size - limit))
        data = f.read()
    lines = data.split(b"\n")
    return lines if size <= limit else lines[1:]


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
                    out["prompt"] = words[:400]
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


def checkout(folder):
    """Is a folder a checkout? One without a single file in it (what `.git/index` counts) only groups the projects inside."""
    git = os.path.join(folder, ".git")
    if not os.path.isdir(git):
        return os.path.exists(git)  # a worktree's is a file that points elsewhere
    try:
        with open(os.path.join(git, "index"), "rb") as f:
            return int.from_bytes(f.read(12)[8:], "big") > 0
    except OSError:
        return False


def repo(cwd):
    """The checkout a folder is in: its name and path (the folder itself outside git)."""
    here = cwd
    while here and here != os.path.dirname(here):
        if checkout(here):
            return {"name": os.path.basename(here), "path": here}
        here = os.path.dirname(here)
    return {"name": "~" if cwd == os.path.expanduser("~") else os.path.basename(cwd) or cwd, "path": cwd}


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


def thread(pid, known):
    session = load(os.path.join(ROOT, "sessions", f"{int(pid)}.json"))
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
    answer = out.get("answer")
    if answer:
        out["said"] = headline(answer)
        out["asks"] = ask(answer)
        out["answer"] = answer if len(answer) <= ANSWER_MAX else answer[:ANSWER_MAX].rsplit("\n", 1)[0] + "\n\n…"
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


def top(path):
    """The checkout a folder is in, or None outside git."""
    found = repo(path)["path"]
    return found if checkout(found) else None


GUARDED = {"Desktop", "Documents", "Downloads", "Library", "Movies", "Music", "Pictures", "Public"}  # macOS asks you before a program looks in there


def private(path):
    """Folders not to go through: the home folder itself, what lies outside it, hidden ones, and those macOS guards."""
    parts = os.path.relpath(path, os.path.expanduser("~")).split(os.sep)
    return parts[0] in GUARDED or any(p.startswith(".") for p in parts)


def around(places):
    """Every project folder beside the ones you worked in, also a level down in a folder that groups some: {path: is it a checkout}."""
    found = {}

    def walk(folder, deeper):
        try:
            inside = [e.path for e in os.scandir(folder) if not e.name.startswith(".") and e.is_dir(follow_symlinks=False)]
        except OSError:
            return
        checkouts = {p for p in inside if checkout(p)}
        if not checkouts:
            return  # not a folder of projects
        for p in inside:
            if not private(p):
                found[p] = p in checkouts
                if deeper and p not in checkouts:
                    walk(p, False)

    for root in {os.path.dirname(top(p)) if top(p) else p for p in places if not private(p)}:
        if not private(root):
            walk(root, True)
    return found


def launch(now=None):
    """Where work happens lately, recent sessions that can be picked up again (none that is open now), and the other project folders."""
    now, live = now or time.time() * 1000, running()
    folders, sessions = {}, {}
    try:
        f = open(os.path.join(ROOT, "history.jsonl"), encoding="utf-8", errors="replace")
    except OSError:
        return {"folders": [], "sessions": [], "others": []}
    with f:
        for raw in f:
            try:
                row = json.loads(raw)
            except ValueError:
                continue
            at, cwd, sid = row.get("timestamp"), row.get("project"), row.get("sessionId")
            if not cwd or not isinstance(at, (int, float)) or now - at > 60 * 86400e3:
                continue
            seen = folders.setdefault(cwd, {"path": cwd, "score": 0.0, "at": 0})
            seen["score"] += 0.5 ** ((now - at) / (10 * 86400e3))
            seen["at"] = max(seen["at"], at)
            if sid and sid not in live and now - at < 14 * 86400e3:
                words = (row.get("display") or "").strip()
                entry = sessions.setdefault(sid, {"id": sid, "cwd": cwd, "at": 0, "prompt": "", "count": 0})
                entry["at"] = max(entry["at"], at)
                entry["count"] += 1
                if words and not words.startswith("/"):
                    entry["prompt"] = words[:160]
    there = [p for p in sorted(folders.values(), key=lambda p: -p["score"]) if os.path.isdir(p["path"])]
    places = there[:24]
    for p in places:
        p["name"], p["score"], p["top"] = "~" if p["path"] == os.path.expanduser("~") else os.path.basename(p["path"]), round(p["score"], 2), top(p["path"])
    shown = {p["path"] for p in places}
    others = [{"path": p, "name": os.path.basename(p), "top": p if git else None}
              for p, git in sorted(around([p["path"] for p in there]).items(), key=lambda f: os.path.basename(f[0]).lower()) if p not in shown]
    recent = []
    for s in sorted(sessions.values(), key=lambda s: -s["at"]):
        path = locate({"sessionId": s["id"], "cwd": s["cwd"]})
        if not path or not os.path.isdir(s["cwd"]):
            continue
        s["title"] = title(path) or s["prompt"]
        s["repo"], s["top"] = repo(s["cwd"])["name"], top(s["cwd"])
        if s["title"]:
            recent.append(s)
        if len(recent) >= 40:
            break
    return {"folders": places, "sessions": recent, "others": others}


def main(request):
    if request.get("launch"):
        return launch()
    known, threads = request.get("known") or {}, {}
    for address, pid in (request.get("threads") or {}).items():
        try:
            found = thread(pid, known.get(address))
        except (TypeError, ValueError, KeyError, AttributeError):
            found = None
        if found:
            threads[address] = found
    return {"threads": threads, "quota": quota()}


if __name__ == "__main__":
    json.dump(main(json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}), sys.stdout, ensure_ascii=False)
