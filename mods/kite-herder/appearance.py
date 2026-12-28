"""Set Herdr's light or dark, as Settings > Look does: that one key of settings.json, nothing else in it.

usage: appearance.py <settings.json> light|dark
"""
import json
import os
import re
import sys
import tempfile


def turn(text, want):
    new, n = re.subn(r'("appearance"\s*:\s*)"[^"]*"', rf'\g<1>"{want}"', text, count=1)
    if not n:
        rest = text[text.index("{") + 1:]
        new = f'{text[:text.index("{") + 1]}\n  "appearance": "{want}"{"," if json.loads(text) else ""}{rest}'
    before, after = json.loads(text), json.loads(new)
    before["appearance"] = want
    if after != before:
        raise SystemExit("settings.json has an unexpected shape: left as it was")
    return new


def main(path, want):
    if want not in ("light", "dark"):
        raise SystemExit("light or dark")
    path = os.path.realpath(path)
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else "{}"
    new = turn(text, want)
    if new == text:
        return
    fd, temp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".settings-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(new)
    if os.path.exists(path):
        os.chmod(temp, os.stat(path).st_mode & 0o777)
    os.replace(temp, path)


if __name__ == "__main__":
    main(*sys.argv[1:3])
