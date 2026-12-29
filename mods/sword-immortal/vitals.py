"""This Mac's own numbers for the sidebar's foot, as one JSON line. Reads only, no network, standard library only.

CPU ticks and network bytes are totals since the start: the caller takes the difference of two readings.
Whatever can't be read is null. With `top` as argument it also names the programs that use the most.
"""

import ctypes
import ctypes.util
import json
import os
import re
import subprocess
import sys
import time

libc = ctypes.CDLL(ctypes.util.find_library("c") or "/usr/lib/libSystem.B.dylib")


def sysctl(name, kind):
    value = kind()
    size = ctypes.c_size_t(ctypes.sizeof(value))
    if libc.sysctlbyname(name.encode(), ctypes.byref(value), ctypes.byref(size), None, 0):
        raise OSError(name)
    return value


class VM(ctypes.Structure):
    """The kernel's vm_statistics64, up to what is read here."""
    _fields_ = [(n, ctypes.c_uint32) for n in ("free", "active", "inactive", "wired")] \
        + [(n, ctypes.c_uint64) for n in ("zero_fill", "reactivations", "pageins", "pageouts", "faults", "cow", "lookups", "hits", "purges")] \
        + [(n, ctypes.c_uint32) for n in ("purgeable", "speculative")] \
        + [(n, ctypes.c_uint64) for n in ("decompressions", "compressions", "swapins", "swapouts")] \
        + [(n, ctypes.c_uint32) for n in ("compressor", "throttled", "external", "internal")] \
        + [("compressed", ctypes.c_uint64)]


class Swap(ctypes.Structure):
    _fields_ = [("total", ctypes.c_uint64), ("avail", ctypes.c_uint64), ("used", ctypes.c_uint64), ("page", ctypes.c_uint32), ("encrypted", ctypes.c_uint32)]


def host():
    libc.mach_host_self.restype = ctypes.c_uint32
    return libc.mach_host_self()


def cpu():
    """Ticks of every core together: user, system, idle, nice."""
    ticks = (ctypes.c_uint32 * 4)()
    count = ctypes.c_uint32(4)
    if libc.host_statistics(host(), 3, ticks, ctypes.byref(count)):
        raise OSError("host_statistics")
    return list(ticks)


def memory():
    """Used as Activity Monitor counts it: app memory, wired and compressed."""
    vm = VM()
    count = ctypes.c_uint32(ctypes.sizeof(VM) // 4)
    if libc.host_statistics64(host(), 4, ctypes.byref(vm), ctypes.byref(count)):
        raise OSError("host_statistics64")
    page = sysctl("vm.pagesize", ctypes.c_uint32).value
    return {
        "used": (vm.internal - vm.purgeable + vm.wired + vm.compressor) * page,
        "total": sysctl("hw.memsize", ctypes.c_uint64).value,
        "pressure": sysctl("kern.memorystatus_vm_pressure_level", ctypes.c_uint32).value,  # 1 normal, 2 warning, 4 critical
        "swap": sysctl("vm.swapusage", Swap).used,
    }


def disk():
    s = os.statvfs("/System/Volumes/Data" if os.path.isdir("/System/Volumes/Data") else "/")
    return {"free": s.f_bavail * s.f_frsize, "total": s.f_blocks * s.f_frsize}


def ports(out):
    """Bytes through the Mac's own ports, and whether a tunnel has an address: that is a VPN."""
    down = up = 0
    online = vpn = False
    for line in out.splitlines()[1:]:
        f = line.split()
        if len(f) < 10:
            continue
        port = f[0].rstrip("*")
        if f[2].startswith("<Link"):
            if re.fullmatch(r"en\d+", port):
                down += int(f[-5])
                up += int(f[-2])
        elif re.fullmatch(r"\d+(\.\d+){3}", f[3]) and not f[3].startswith("169.254."):
            online |= port.startswith("en")
            vpn |= port.startswith(("utun", "ppp", "ipsec", "tun", "tap"))
    return {"down": down, "up": up, "online": online, "vpn": vpn}


def network():
    return ports(subprocess.run(["/usr/sbin/netstat", "-ibn"], capture_output=True, text=True, timeout=5, check=True).stdout)


class Usage(ctypes.Structure):
    """The start of the kernel's rusage_info: what Activity Monitor shows as a process's memory."""
    _fields_ = [("uuid", ctypes.c_uint8 * 16), ("times", ctypes.c_uint64 * 5), ("wired", ctypes.c_uint64), ("resident", ctypes.c_uint64), ("footprint", ctypes.c_uint64), ("rest", ctypes.c_uint64 * 8)]


def program(path):
    """What a person calls the program at `path`: its app, or its command."""
    app = re.search(r"/([^/]+)\.app/", path)
    if "/claude/versions/" in path or path.endswith("/claude"):
        return "Claude Code"
    if path.endswith(("/codex", "/agy")) and not app:
        return {"codex": "Codex", "agy": "Antigravity"}[os.path.basename(path)]
    if "com.apple.Virtualization" in path:
        return "Virtual machine"
    return app[1] if app else os.path.basename(path) or path


def top(out, footprint, count=3):
    """The programs that use the most, all their processes together, from `ps -Ao pid=,pcpu=,comm=`."""
    cpu, memory = {}, {}
    for line in out.splitlines():
        f = line.split(None, 2)
        if len(f) < 3:
            continue
        name = program(f[2])
        cpu[name] = cpu.get(name, 0) + float(f[1].replace(",", "."))
        memory[name] = memory.get(name, 0) + footprint(int(f[0]))
    most = lambda d, least: [(n, v) for n, v in sorted(d.items(), key=lambda x: -x[1])[:count] if v >= least]
    return {"cpu": [{"name": n, "percent": round(v, 1)} for n, v in most(cpu, 5)], "memory": [{"name": n, "bytes": v} for n, v in most(memory, 2**29)]}


def footprint(pid):
    usage = Usage()
    return 0 if libc.proc_pid_rusage(pid, 0, ctypes.byref(usage)) else usage.footprint  # another user's: unknown


def busiest():
    return top(subprocess.run(["/bin/ps", "-Ao", "pid=,pcpu=,comm="], capture_output=True, text=True, timeout=5, check=True).stdout, footprint)


def read(part):
    try:
        return part()
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return None


if __name__ == "__main__":
    print(json.dumps({"at": int(time.time() * 1000), "cpu": read(cpu), "memory": read(memory), "disk": read(disk), "network": read(network),
                      **({"top": read(busiest)} if "top" in sys.argv[1:] else {})}))
