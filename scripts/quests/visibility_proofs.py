"""Certificates for hidden prerequisite targets."""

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
