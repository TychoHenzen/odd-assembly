"""Check hosted EMI frames, pack-installed assets and model warning absence."""
from hashlib import sha256
from pathlib import Path
import re

ids = (
    "coke_oven_coke", "crushed_rock", "forged_steel_plate", "mv_grit",
    "mv_compacted_core", "mv_pressed_core", "mv_blended_core", "pyrolyse_oven_liner",
)
client = Path(".run/client")
screens = Path(".run/item-browser")
logs = client / "logs"
client_log = (logs / "latest.log").read_text(encoding="utf-8", errors="replace")
probe_log = (logs / "kubejs/client.log").read_text(encoding="utf-8", errors="replace")
assert "Reloaded EMI in" in client_log, "Actual EMI reload was not recorded"
assert "ODD_QUEST_FRAMES DONE" in probe_log, "Probe did not complete"
digests = set()
for item in ids:
    assert f"EMI item=odd:{item} frame=odd-frame-{item}.png" in probe_log, item
    sprite = Path(f"kubejs/assets/odd/textures/item/{item}.png")
    assert sprite.read_bytes() == (client / sprite).read_bytes(), item
    frame = (screens / f"odd-frame-{item}.png").read_bytes()
    assert frame.startswith(bytes.fromhex("89504e470d0a1a0a")), item
    digests.add(sha256(frame).hexdigest())
    for line in (client_log + "\n" + probe_log).splitlines():
        # Restrict to actual warnings/errors for the target ID or resolved path.
        if re.search(r"warn|error|missing|unable to load", line, re.I) and item in line:
            raise AssertionError(f"Target model/texture warning for {item}: {line}")
    print(f"PASS odd:{item}: packed sprite intact, indexed/rendered by EMI, no model warnings")
assert len(digests) == len(ids), "Expected eight distinct visual captures"