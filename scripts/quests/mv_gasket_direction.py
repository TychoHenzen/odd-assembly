"""Verified strict-forward planar obstruction for a restored MV target."""

from mv_direction_common import COMMON_PATHS

MV_GASKET_DIRECTION = {
    "paths": (
        *COMMON_PATHS,
        "aluminium bearing",
        "mv_motor bearing",
        "bearing gasket",
        "mv_pump gasket",
        "gasket etched_rod",
    ),
    "junction": "mv_assembler",
    "rotation": {
        "aluminium": ["mv_sensor", "mv_motor", "bearing", "mv_assembler", "good_circuit"],
        "mv_sensor": ["aluminium", "good_circuit", "milestone"],
        "bearing": ["mv_motor", "gasket", "aluminium"],
        "good_circuit": ["mv_sensor", "aluminium", "mv_assembler", "milestone"],
        "mv_motor": ["mv_assembler", "pyrolyse_oven", "mv_pump", "bearing", "aluminium", "milestone"],
        "mv_assembler": ["good_circuit", "aluminium", "etched_rod", "pyrolyse_oven", "mv_motor", "milestone"],
        "milestone": ["mv_motor", "mv_sensor", "good_circuit", "mv_assembler"],
        "mv_pump": ["gasket", "mv_motor", "pyrolyse_oven"],
        "pyrolyse_oven": ["mv_pump", "mv_motor", "mv_assembler", "etched_rod"],
        "gasket": ["bearing", "mv_pump", "etched_rod"],
        "etched_rod": ["pyrolyse_oven", "mv_assembler", "gasket"],
    },
}
