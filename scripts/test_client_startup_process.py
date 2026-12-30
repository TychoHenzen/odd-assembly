"""Locate the JVM owned by the hosted client acceptance run."""

import os
from pathlib import Path


def descendant(pid, root):
    while pid > 1:
        if pid == root:
            return True
        status = Path(f"/proc/{pid}/status").read_text().splitlines()
        pid = int(next(line.split()[1] for line in status if line.startswith("PPid:")))
    return False


def java_child(root, client):
    for proc in Path("/proc").iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            if (proc / "cwd").resolve(strict=True) != client:
                continue
            if (proc / "comm").read_text().strip() == "java" and descendant(int(proc.name), root):
                return os.pidfd_open(int(proc.name))
        except (OSError, StopIteration, ValueError):
            continue
    return None
