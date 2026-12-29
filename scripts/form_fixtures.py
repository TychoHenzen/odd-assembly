"""What the tests of crafting forms share: their table, a script reader and a small reach.

The tests are in test_forms_mechanism.py, test_forms_scripts.py, test_forms_ae2.py,
test_forms_quests.py and test_forms_export.py. test_checks.py imports them, so
`python scripts/test_checks.py` runs them too.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from checks.rules import Rule, need  # noqa: E402
from checks.solver import ENDLESS, Solver  # noqa: E402

# The form, the part that only it makes, the quest key, the chapter that holds it, the script that
# needs the part, and a thing that a player loses without it.
GATES = [
    ("hammer", "odd:glass_wool", "glass_wool", "mv", "blood_magic.js", "gtceu:phenolic_printed_circuit_board"),
    ("crook", "odd:plant_fibre", "plant_fibre", "mv", "blood_magic.js", "gtceu:mv_electric_pump"),
    ("crucible", "fluid:odd:molten_resin", "resin", "mv", "phenolic_boards.js", "gtceu:phenolic_circuit_board"),
    ("barrel solidifying", "odd:salt_crust", "salt", "ae2", "ae2.js", "ae2:logic_processor"),
    ("composting", "allthecompressed:dirt_2x", "soil", "electronics", "lychee.js", "odd:crystal_bed"),
    ("falling anvil", "odd:carbon_sheet", "carbon_sheet", "mv", "create.js", "gtceu:mv_machine_casing"),
    ("mechanical saw", "odd:sawn_aluminium_rod", "sawn_rod", "mv", "stations.js",
     "gtceu:mv_electric_motor"),
    ("deployer", "odd:deployed_board", "deployed_board", "mv", "blood_magic.js",
     "gtceu:phenolic_printed_circuit_board"),
    ("item drain", "odd:glue_bead", "glue_bead", "mv", "blood_magic.js",
     "gtceu:phenolic_printed_circuit_board"),
    ("fan haunting", "odd:haunted_silica", "haunted_silica", "mv", "blood_magic.js",
     "gtceu:phenolic_printed_circuit_board"),
    ("charger", "appflux:charged_redstone", "charged_redstone", "ae2", "ae2_forms.js", "ae2:logic_processor"),
    ("crafts in water", "ae2:fluix_crystal", "fluix", "ae2", "ae2_forms.js", "ae2:controller"),
    ("entropy manipulator", "ae2:smooth_sky_stone_block", "smooth_sky_stone", "ae2", "ae2_forms.js",
     "ae2:controller"),
    ("crushing wheels and millstone", "odd:mv_grit", "create_grinding", "steam", "create.js", "gtceu:mv_robot_arm"),
    ("mechanical press and basin compacting", "odd:mv_pressed_core", "create_press", "steam", "create.js",
     "gtceu:mv_robot_arm"),
    ("mechanical mixer", "odd:mv_blended_core", "create_mixer", "steam", "create.js", "gtceu:mv_robot_arm"),
    ("packer", "odd:packed_core_lid", "packer", "machine_gates", "machine_gates.js", "odd:forge_core"),
    ("fluid heater", "fluid:odd:core_steam", "fluid_heater", "machine_gates", "machine_gates.js", "odd:thermal_core"),
    ("canner", "odd:canned_core_corner", "canner", "machine_gates", "machine_gates.js", "odd:thermal_core"),
    ("brewery", "fluid:odd:brewery_mash", "brewery", "mv", "mv_machine_gates.js", "gtceu:phenolic_circuit_board"),
    ("fermenter", "fluid:odd:fermented_mash", "fermenter", "mv", "mv_machine_gates.js", "gtceu:phenolic_circuit_board"),
    ("gas collector", "fluid:odd:collected_air", "gas_collector", "mv", "mv_machine_gates.js",
     "gtceu:phenolic_circuit_board"),
    ("air scrubber", "fluid:odd:scrubbed_air", "air_scrubber", "mv", "mv_machine_gates.js",
     "gtceu:phenolic_circuit_board"),
]

# The island holds one block of soil and a bed takes two, so composting gates the bed and not the block.
GATED_INSTEAD = {
    "composting": "odd:crystal_bed",
    "brewery": "gtceu:good_electronic_circuit",
    "fermenter": "gtceu:good_electronic_circuit",
    "gas collector": "gtceu:good_electronic_circuit",
    "air scrubber": "gtceu:good_electronic_circuit",
}

MACHINE_GATES = [
    ("bender", "aluminium plates", "bender", "lv", "gtceu:mv_machine_casing", "gtceu:lv_bender"),
    ("wiremill", "cupronickel double wire", "wiremill", "lv", "gtceu:mv_electric_motor", "gtceu:lv_wiremill"),
    ("extruder", "long steel rods", "mv_casing", "mv", "gtceu:mv_machine_casing", "gtceu:lv_extruder"),
]

# The stations of Blood Magic and Botania that gate an MV machine part: the form, its quest, the chapter of
# the quest, the station that the quest asks for, and the quest item that a player loses without the form.
STATION_GATES = [
    ("alchemy table", "bearing", "mv", "bloodmagic:alchemytable", "gtceu:mv_electric_motor"),
    ("alchemy array", "etched_rod", "mv", "bloodmagic:arcaneashes", "gtceu:mv_assembler"),
    ("reaction chamber", "gasket", "mv", "bloodmagic:alchemicalreactionchamber", "gtceu:mv_electric_pump"),
    ("botania brewery", "brewed_vial", "botania", "botania:brewery", "gtceu:mv_electric_pump"),
    ("botania marimorphosis", "metamorphic", "mv", "botania:marimorphosis", "gtceu:mv_machine_hull"),
]


def script(name):
    """The text of one KubeJS server script."""
    with open(os.path.join(ROOT, "kubejs", "server_scripts", name), encoding="utf-8", newline="") as file:
        return file.read()


class FakeReach:
    """Four recipes: a hammer makes wool from glass, an anvil makes a sheet, and a pump needs both."""

    def __init__(self):
        self.rules = [
            Rule("t:hammer/wool", [need("t:hammer"), need("t:glass")], [("t:wool", 4)]),
            Rule("t:anvil/sheet", [need("t:anvil"), need("t:coal_block")], [("t:sheet", 8)]),
            Rule("t:pump", [need("t:wool"), need("t:sheet")], [("t:pump", 1)]),
            Rule("t:plain", [need("t:glass")], [("t:window", 1)]),
        ]
        self.kinds = {"t:hammer/wool": "exnihilosequentia:crushing", "t:anvil/sheet": "lychee:block_crushing",
                      "t:pump": "minecraft:crafting_shaped", "t:plain": "minecraft:crafting_shaped"}
        self.start = dict.fromkeys(("t:hammer", "t:glass", "t:anvil", "t:coal_block"), ENDLESS)

    def solver(self, rules):
        """The same call as Reach.solver, in the little world of these four recipes."""
        return Solver(rules, self.start)
