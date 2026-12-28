"""What an answer says, for a person who only glances at it. English and Vietnamese."""

import re

ANSWER_MAX = 6000

# How a turn hands the ball back when it doesn't end in a question mark.
ASK = re.compile(
    r"\b(?:cần (?:anh|bạn|em)\b|(?:anh|bạn|em) (?:cần|chọn|quyết)\b|chờ (?:anh|bạn)\b|"
    r"nếu (?:anh|bạn) (?:đồng ý|muốn|duyệt)|(?:hãy )?trả lời\b.{0,40}[\"“:]|"
    r"(?:reply|answer) with\b|tell me\b|let me know\b|i need (?:you|your)\b|your call\b|"
    r"(?:needs?|waiting (?:for|on)) (?:you|your)\b|say the word\b|do you want\b|if you(?:'d| would)? (?:like|want|agree))",
    re.I,
)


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


def told(answer):
    """The facts an answer gives: its outcome, what it asks, and the text itself, cut when it is very long."""
    if not answer:
        return {}
    whole = answer if len(answer) <= ANSWER_MAX else answer[:ANSWER_MAX].rsplit("\n", 1)[0] + "\n\n…"
    return {"said": headline(answer), "asks": ask(answer), "answer": whole}
