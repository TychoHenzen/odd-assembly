"""Verified strict-forward planar obstruction for a restored MV target."""

from mv_direction_common import COMMON_PATHS

MV_PLUNGER_DIRECTION = {
    "paths": (
        *COMMON_PATHS,
        "aluminium plunger",
        "plunger mv_assembler",
        "plunger pyrolyse_oven",
        "mv_pump gasket etched_rod",
    ),
    "junction": "mv_assembler",
    "rotation": {
        "aluminium": ["plunger", "mv_motor", "mv_sensor", "good_circuit", "mv_assembler"],
        "plunger": ["aluminium", "mv_assembler", "pyrolyse_oven"],
        "mv_sensor": ["good_circuit", "aluminium", "milestone"],
        "good_circuit": ["mv_assembler", "aluminium", "mv_sensor", "milestone"],
        "mv_motor": ["milestone", "aluminium", "pyrolyse_oven", "mv_pump", "mv_assembler"],
        "mv_assembler": [
            "plunger",
            "aluminium",
            "good_circuit",
            "milestone",
            "mv_motor",
            "etched_rod",
            "pyrolyse_oven",
        ],
        "pyrolyse_oven": ["mv_pump", "mv_motor", "plunger", "mv_assembler", "etched_rod"],
        "milestone": ["mv_sensor", "mv_motor", "mv_assembler", "good_circuit"],
        "mv_pump": ["mv_motor", "pyrolyse_oven", "etched_rod"],
        "etched_rod": ["pyrolyse_oven", "mv_assembler", "mv_pump"],
    },
}
