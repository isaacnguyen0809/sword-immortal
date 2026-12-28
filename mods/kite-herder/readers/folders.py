"""Projects: which checkout a folder is in, and which project folders lie beside it."""

import os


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
