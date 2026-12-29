"""Reading what the agents left on disk, and asking macOS which files their programs have open."""

import json
import os
import struct
from datetime import datetime

TAILS = (256 << 10, 2 << 20, 16 << 20)  # how far back to look in a transcript, step by step


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def lines(path):
    """The objects in a file that holds one on each line."""
    try:
        f = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return
    with f:
        for raw in f:
            try:
                row = json.loads(raw)
            except ValueError:
                continue
            if isinstance(row, dict):
                yield row


def stamp(text):
    """ISO time to epoch ms, or None."""
    try:
        return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)
    except (AttributeError, ValueError):
        return None


def tail(path, size, limit):
    with open(path, "rb") as f:
        f.seek(max(0, size - limit))
        data = f.read()
    lines = data.split(b"\n")
    return lines if size <= limit else lines[1:]


libproc = None


def macos():
    """macOS's own list of processes, loaded when first needed: Claude Code names its sessions by process, so it isn't for that."""
    global libproc
    import ctypes
    libproc = libproc or ctypes.CDLL("/usr/lib/libproc.dylib")
    return libproc, ctypes


def opened(pid):
    """The files a process has open. Only your own processes tell."""
    lib, c = macos()
    room = lib.proc_pidinfo(pid, 1, c.c_uint64(0), None, 0)  # PROC_PIDLISTFDS
    if room <= 0:
        return []
    fds = c.create_string_buffer(room + 512)
    got, found = lib.proc_pidinfo(pid, 1, c.c_uint64(0), fds, len(fds)), []
    for at in range(0, got - 7, 8):
        fd, kind = struct.unpack_from("iI", fds, at)
        if kind != 1:  # a file, not a socket or a pipe
            continue
        info = c.create_string_buffer(1200)
        if lib.proc_pidfdinfo(pid, fd, 2, info, len(info)) > 176:  # PROC_PIDFDVNODEPATHINFO: the path is its last field
            found.append(info.raw[176:].split(b"\0", 1)[0].decode("utf-8", "replace"))
    return found


def pids(kind, which):
    lib, c = macos()
    room = lib.proc_listpids(kind, which, None, 0)
    list_ = (c.c_int32 * (max(0, room) // 4 + 64))()
    got = lib.proc_listpids(kind, which, list_, c.sizeof(list_))
    return [p for p in list_[: max(0, got) // 4] if p > 0]


def within(pid):
    """The program of a terminal, then those it runs through: npm can start one as a child of Node, and Herdr names the parent."""
    try:
        group = pids(2, os.getpgid(pid))  # PROC_PGRP_ONLY
    except OSError:
        group = []
    return [pid, *(p for p in group if p != pid)]


def programs(name):
    """Every running process of that name."""
    lib, c = macos()
    said, found = c.create_string_buffer(64), []
    for pid in pids(1, 0):  # PROC_ALL_PIDS
        if lib.proc_name(pid, said, len(said)) > 0 and said.value.decode("utf-8", "replace") == name:
            found.append(pid)
    return found
