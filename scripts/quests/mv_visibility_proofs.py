"""Three proof-backed MV hide targets; two targets cannot satisfy strict reading order."""

MV_PROOFS = {
    "mv_chem": (
        "bearing aluminium mv_storage good_circuit mv_chem",
        "bearing mv_motor",
        "bearing gasket",
        "mv_chem mv_pump",
        "mv_chem drilling_rig mv_assembler",
        "mv_motor mv_pump",
        "mv_motor mv_assembler",
        "mv_pump gasket",
        "mv_assembler etched_rod gasket",
    ),
    "mv_power": (
        "good_circuit mv_sensor milestone",
        "good_circuit mv_power",
        "good_circuit mv_storage aluminium bearing gasket",
        "mv_power mv_motor",
        "mv_power ebf_mv mv_assembler",
        "milestone mv_motor",
        "milestone mv_chem drilling_rig mv_assembler",
        "mv_motor mv_pump gasket",
        "gasket etched_rod mv_assembler",
    ),
    "pyrolyse_oven": (
        "bearing aluminium plunger pyrolyse_oven",
        "bearing mv_motor",
        "bearing gasket",
        "pyrolyse_oven mv_pump",
        "pyrolyse_oven pyrolyse_liner etched_rod",
        "mv_motor mv_pump",
        "mv_motor milestone mv_chem drilling_rig mv_assembler etched_rod",
        "mv_pump gasket",
        "gasket etched_rod",
    ),
}
