# ruff: noqa: F401,F811
from test_checks_shared import insulator, rechiseled, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart3(GateTestFixture, unittest.TestCase):
    def test_the_insulator_scan_sees_every_way_to_make_it_but_the_chisel(self):
        makers = [
            "event.shaped('odd:stone_insulator', ['A'], { A: 'x' })",
            "event.stonecutting(\"odd:stone_insulator\", 'minecraft:stone')",
            "event.recipes.create.cutting('odd:stone_insulator', 'minecraft:stone')",
            "event.recipes.create.cutting(['odd:stone_insulator'], 'minecraft:stone')",
            "event.recipes.gtceu.macerator('a').itemInputs('x').itemOutputs('a', 'odd:stone_insulator')",
            "event.smelting(`odd:stone_insulator`, 'minecraft:stone')",
            "event.custom({ type: 'x', result: { item: 'odd:stone_insulator' } })",
            "const made = 'odd:stone_insulator'",
        ]
        for text in makers:
            self.assertEqual(len(insulator.stray_insulator_uses({"a.js": text})), 1, text)
        inputs = (
            "// a stone_insulator\nevent.shaped('x', ['I'], {\n  I: 'odd:stone_insulator'\n})\n"
            "event.recipes.gtceu.assembler('x').itemInputs('a',\n  '2x odd:stone_insulator').itemOutputs('b')\n"
        )
        self.assertEqual(insulator.stray_insulator_uses({"a.js": inputs}), [])
        self.assertEqual(
            insulator.stray_insulator_uses({"b.js": "a\nb\nevent.stonecutting('odd:stone_insulator')"}),
            ["b.js:3: event.stonecutting('odd:stone_insulator')"],
        )

    def test_only_a_chisel_makes_the_stone_insulator(self):
        files = insulator.insulator_files()
        self.assertIn("kubejs/server_scripts/chisel.js", files)
        self.assertEqual(insulator.stray_insulator_uses(files), [])
        groups = list(rechiseled.pack_groups())
        self.assertEqual(groups, [["minecraft:smooth_stone", "odd:stone_insulator"]])
        found = {(inputs[0], tuple(inputs[1:]), outputs[0]) for _, inputs, outputs in rechiseled.actions(groups)}
        self.assertIn(("minecraft:smooth_stone", ("!rechiseled:chisel",), "odd:stone_insulator"), found)
        self.assertIn(
            ("minecraft:smooth_stone", ("!rechiseledcreate:mechanical_chisel", "!@rotation"), "odd:stone_insulator"),
            found,
        )
