"""Hosted acceptance only: delay the actual JVM before EMI and then fail a new startup."""

import os
from pathlib import Path
import signal
import subprocess
import time

from test_client_startup_process import java_child

CLIENT = Path(".run/client").resolve()
LOG = CLIENT / "logs/latest.log"
GOAL = "Reloaded EMI in"
DELAY = 60


def launch(args, path):
    with path.open("w") as log:
        return subprocess.Popen([
            "xvfb-run", "-a", "pwsh", "-NoProfile", "-File", "scripts/test-client.ps1",
            "-PrismDir", str(Path(".run/prism").resolve()), *args,
        ], stdout=log, stderr=subprocess.STDOUT)


def read_log():
    return LOG.read_text(errors="replace") if LOG.exists() else ""


def delay_before_emi(process):
    deadline = time.monotonic() + 900
    while process.poll() is None and time.monotonic() < deadline:
        text = read_log()
        if GOAL in text:
            raise RuntimeError("EMI completed before the controlled delay")
        if "Sound engine started" in text:
            fd = java_child(process.pid, CLIENT)
            if fd is not None:
                break
        time.sleep(0.1)
    else:
        raise RuntimeError("No owned JVM reached the pre-EMI sound marker")
    try:
        signal.pidfd_send_signal(fd, signal.SIGSTOP)
        if GOAL in read_log():
            raise RuntimeError("EMI already completed as the delay began")
        print(f"Controlled delay: actual JVM suspended for {DELAY}s before EMI", flush=True)
        time.sleep(DELAY)
        if GOAL in read_log() or process.poll() is not None:
            raise RuntimeError("Client unexpectedly completed or exited during suspension")
    finally:
        try:
            signal.pidfd_send_signal(fd, signal.SIGCONT)
        finally:
            os.close(fd)


def main():
    if os.environ.get("GITHUB_ACTIONS") != "true" or not Path(".run/server/world/level.dat").exists():
        raise RuntimeError("Run only in the isolated hosted CI checkout with its test world")
    output = Path(".run/client-startup-evidence")
    output.mkdir(parents=True, exist_ok=True)
    (output / "before.txt").write_text(read_log())
    LOG.unlink(missing_ok=True)
    slow = output / "slow-run.txt"
    process = launch([], slow)
    try:
        delay_before_emi(process)
    finally:
        code = process.wait(timeout=1800)
    print(slow.read_text())
    text = read_log()
    (output / "slow-game.log").write_text(text)
    if code or GOAL not in text or f"PASS: the client got to '{GOAL}'" not in slow.read_text():
        raise RuntimeError("Delayed actual EMI reload failed")
    negative = output / "negative-run.txt"
    failure = launch(["-JvmArgs:-XX:OddAcceptanceInvalidOption"], negative)
    code = failure.wait(timeout=1800)
    text = negative.read_text()
    print(text)
    stderr = (CLIENT / "stderr.txt").read_text(errors="replace")
    (output / "negative-stderr.txt").write_text(stderr)
    if not code or "FAIL: the game closed with exit code" not in text or "PASS:" in text:
        raise RuntimeError("Startup failure was not rejected by the unchanged harness")
    if "OddAcceptanceInvalidOption" not in stderr or GOAL in read_log():
        raise RuntimeError("Negative run did not prove the intentional real JVM startup failure")


if __name__ == "__main__":
    main()
