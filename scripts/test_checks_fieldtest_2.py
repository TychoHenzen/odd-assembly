# ruff: noqa: F401,F811
from test_checks_shared import gen_fields, json
from test_checks_shared import unittest


def ev_field_shape(field):
    return tuple(tuple(map(len, layer)) for layer in field["layers"])


def compact_pattern(layer):
    return [[layer[z][4 - x] for z in range(5)] for x in range(5)]


class FieldTestPart2(unittest.TestCase):
    def test_the_lv_and_mv_fields_make_what_they_made_before_the_field_core(self):
        made = {name: field["output"] for name, field in gen_fields.FIELDS.items()
                if name not in ("field_core", "ev_motor_core")}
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

    def test_the_ev_motor_core_uses_all_five_layers_and_has_no_small_field_bypass(self):
        field = gen_fields.FIELDS["ev_motor_core"]
        self.assertEqual(field["output"], ("odd:ev_motor_core", 2))
        self.assertEqual(len(field["layers"]), 5)
        self.assertEqual(ev_field_shape(field), ((5, 5, 5, 5, 5),) * 5)
        self.assertEqual(
            sum(previous["output"][0] == "odd:ev_motor_core" for previous in gen_fields.FIELDS.values()),
            1,
        )
        recipe = json.loads(gen_fields.recipe(field))
        self.assertEqual(recipe["recipeSize"], 5)
        self.assertEqual(len(recipe["layers"]), 5)

    def test_compact_crafting_patterns_reverse_x_and_layers_for_compact_crafting(self):
        field = gen_fields.FIELDS["ev_motor_core"]
        recipe = json.loads(gen_fields.recipe(field))
        self.assertEqual(len(recipe["layers"]), 5)
        expected_patterns = [compact_pattern(layer) for layer in reversed(field["layers"])]
        self.assertEqual([layer["pattern"] for layer in recipe["layers"]], expected_patterns)

        # The bottom authored row has a notch at x=3; reversed X puts it at pattern x=1.
        bottom_pattern = recipe["layers"][-1]["pattern"]
        self.assertEqual(bottom_pattern[1][0], "-")
        self.assertEqual(bottom_pattern[3][0], "T")
        self.assertEqual(bottom_pattern, compact_pattern(field["layers"][0]))
