# ruff: noqa: F401,F811
from test_checks_shared import gen_fields
from test_checks_shared import unittest


class FieldTestPart2(unittest.TestCase):
    def test_the_lv_and_mv_fields_make_what_they_made_before_the_field_core(self):
        made = {name: field["output"] for name, field in gen_fields.FIELDS.items() if name != "field_core"}
        self.assertEqual(made, {
            "miniaturized_frame": ("odd:miniaturized_frame", 4),
            "cupronickel_coil": ("gtceu:cupronickel_coil_block", 6),
            "kanthal_coil": ("gtceu:kanthal_coil_block", 6), "forge_core": ("odd:forge_core", 4),
            "thermal_core": ("odd:thermal_core", 4), "reaction_core": ("odd:reaction_core", 4),
            "logic_core": ("odd:logic_core", 4), "machine_tiny": ("compactmachines:machine_tiny", 1),
            "machine_small": ("compactmachines:machine_small", 1),
            "machine_normal": ("compactmachines:machine_normal", 1),
            "machine_large": ("compactmachines:machine_large", 1),
            "machine_giant": ("compactmachines:machine_giant", 1),
            "machine_maximum": ("compactmachines:machine_maximum", 1)})
        self.assertEqual(gen_fields.FIELDS["forge_core"]["catalyst"], "gtceu:lv_electric_piston")
