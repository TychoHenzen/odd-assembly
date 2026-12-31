"""Shared miniaturization field shapes and recipe definitions."""

# A winding on every edge of the cube, with firebricks through the middle.
COIL = (("BWB", "WFW", "BWB"), ("W-W", "-F-", "W-W"), ("BWB", "WFW", "BWB"))
# Four hulls around a wiring harness. The lid, floor, corners and posts tell the cores apart.
CORE = (("CLC", "LLL", "CLC"), ("PHP", "HXH", "PHP"), ("CLC", "LLL", "CLC"))
SHELL = (("WWW", "WWW", "WWW"), ("WWW", "WXW", "WWW"), ("WWW", "WWW", "WWW"))
# The HV core: manasteel blocks round a hull at the top and the bottom, and HV hulls, HV casings and a
# wiring harness in the middle layer.
FIELD_CORE = (("MMM", "MHM", "MMM"), ("HEH", "EXE", "HEH"), ("MMM", "MHM", "MMM"))
EV_MOTOR_CORE = (
    ("TTT-T", "T---T", "T---T", "T---T", "TTTTT"),
    ("T---T", "-HHH-", "H---H", "-HHH-", "T---T"),
    ("T---T", "H---H", "H-X-H", "H---H", "T---T"),
    ("T---T", "-HHH-", "H---H", "-HHH-", "T---T"),
    ("TTTTT", "T---T", "T---T", "T---T", "TTTTT"),
)
HULL, HARNESS = "gtceu:mv_machine_hull", "odd:wiring_harness"


def coil(metal, frame, catalyst):
    # 12 windings hold the 48 wires and 48 foils that GregTech's assembler puts into six coils.
    return {"layers": COIL, "ticks": 200, "catalyst": catalyst, "output": (f"gtceu:{metal}_coil_block", 6),
            "blocks": {"W": f"odd:{metal}_winding", "B": f"gtceu:{frame}_frame", "F": "gtceu:firebricks"}}


def core(name, lid, corner, post, catalyst):
    return {"layers": CORE, "ticks": 400, "catalyst": catalyst, "output": (f"odd:{name}_core", 4),
            "blocks": {"H": HULL, "X": HARNESS, "L": lid, "C": corner, "P": post}}


def field_core():
    """Four field cores from a casing of manasteel blocks around six HV hulls, four HV casings and a harness."""
    return {"layers": FIELD_CORE, "ticks": 400, "catalyst": "odd:field_catalyst", "output": ("odd:field_core", 4),
            "blocks": {"M": "botania:manasteel_block", "H": "gtceu:hv_machine_hull", "E": "gtceu:hv_machine_casing",
                       "X": HARNESS}}


def ev_motor_core():
    """Two armatures from EV hulls and a titanium frame around a wiring harness."""
    return {"layers": EV_MOTOR_CORE, "ticks": 800, "catalyst": "odd:field_catalyst",
            "output": ("odd:ev_motor_core", 2),
            "blocks": {"T": "gtceu:titanium_frame", "H": "gtceu:ev_machine_hull", "X": HARNESS}}


def room(size, heart):
    return {"layers": SHELL, "ticks": 600, "catalyst": "odd:pocket_anchor",
            "output": (f"compactmachines:machine_{size}", 1), "blocks": {"W": "compactmachines:wall", "X": heart}}
