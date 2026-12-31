"""The shared field rows are Z/X, but CompactCrafting's 4.0.6 codec is X/Z."""

import json
import unittest

from gen_fields import FIELDS, recipe


def turtle_positions(layers):
    return {(x, y, z): mark for y, layer in enumerate(layers)
            for z, row in enumerate(layer) for x, mark in enumerate(row)}


def game_positions(patterns):
    # RecipeHelper.convertSingleArrayToMap calls BlockPos(outer, 0, inner).
    return {(x, y, z): mark for y, pattern in enumerate(patterns)
            for x, column in enumerate(pattern) for z, mark in enumerate(column)}


def rotate(positions, size):
    return {(size - 1 - z, y, x): mark for (x, y, z), mark in positions.items()}


def rotation_mismatches(turtle, game, size):
    mismatches = []
    for _ in range(4):
        mismatches.append(sum(turtle[key] != game[key] for key in turtle))
        turtle = rotate(turtle, size)
    return mismatches


class FieldOrientationTest(unittest.TestCase):
    def test_every_generated_field_matches_the_turtle_at_original_orientation(self):
        for name, field in FIELDS.items():
            patterns = [layer["pattern"] for layer in json.loads(recipe(field))["layers"]]
            self.assertEqual(game_positions(patterns), turtle_positions(field["layers"]), name)

    def test_original_ev_transpose_cannot_match_at_any_of_four_rotations(self):
        layers = FIELDS["ev_motor_core"]["layers"]
        turtle = turtle_positions(layers)
        wrong = game_positions(layers)
        self.assertEqual(rotation_mismatches(turtle, wrong, 5), [30, 2, 30, 2])
        corrected = json.loads(recipe(FIELDS["ev_motor_core"]))["layers"]
        actual = game_positions([layer["pattern"] for layer in corrected])
        self.assertEqual(rotation_mismatches(turtle, actual, 5), [0, 30, 2, 30])
        # Preserve the physical notch on its authored bottom layer, not a reflected recipe.
        self.assertEqual(turtle[(3, 0, 0)], "-")
        self.assertEqual(turtle[(0, 0, 3)], "T")
