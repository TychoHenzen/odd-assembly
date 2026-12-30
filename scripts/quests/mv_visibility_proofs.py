"""Minimum visible-link exception proofs for the MV chapter."""

from mv_gasket_direction import MV_GASKET_DIRECTION
from mv_plunger_direction import MV_PLUNGER_DIRECTION

MV_PROOFS = {
    "mv_chem": (
        "mv_assembler good_circuit mv_sensor milestone",
        "mv_assembler mv_hull",
        "mv_assembler ebf_mv mv_power pyrolyse_oven",
        "mv_hull mv_casing aluminium bearing mv_motor",
        "mv_hull mv_chem",
        "mv_chem mv_pump pyrolyse_oven",
        "mv_chem milestone",
        "milestone mv_motor",
        "mv_motor pyrolyse_oven",
    ),
    "mv_power": (
        "mv_power good_circuit mv_sensor milestone",
        "mv_power mv_hull",
        "mv_power pyrolyse_oven",
        "mv_hull mv_casing aluminium bearing mv_motor",
        "mv_hull mv_assembler",
        "mv_assembler etched_rod pyrolyse_liner pyrolyse_oven",
        "mv_assembler drilling_rig mv_chem milestone",
        "milestone mv_motor",
        "mv_motor pyrolyse_oven",
    ),
    "gasket": MV_GASKET_DIRECTION,
    "plunger": MV_PLUNGER_DIRECTION,
}
