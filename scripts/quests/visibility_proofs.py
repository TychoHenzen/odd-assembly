"""Certificates for hidden prerequisite targets."""

import json
from pathlib import Path

from mv_visibility_proofs import MV_PROOFS
from ev_visibility_proofs import EV_PROOFS

_STEAM = (
    "crafters lv_casing",
    "crafters mechanical_press",
    "crafters create_grinding pbf extractor rubber",
    "lv_mechanism steel lv_casing",
    "lv_mechanism precision saw_deployer mechanical_press",
    "lv_mechanism rubber",
    "water_wheel fan lv_casing",
    "water_wheel mechanical_press",
    "water_wheel andesite_alloy tools tap latex latex_block rubber",
)

PROOFS = {"steam": {"andesite_alloy": _STEAM}, "mv": MV_PROOFS, "ev": EV_PROOFS}

# Branch certificate keys are whole-target sets already removed, in sorted order.
def proof_key(key):
    if not key:
        return ()
    return tuple(key.split(","))


def global_proofs(chapter):
    data = json.loads(Path(__file__).with_name(f"{chapter}_global_proofs.json").read_text(encoding="utf-8"))
    return {proof_key(key): paths for key, paths in data.items()}


GLOBAL_PROOFS = {"steam": {(): _STEAM}, "mv": global_proofs("mv"), "ev": global_proofs("ev")}
