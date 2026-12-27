# ruff: noqa: F401,F811
from test_checks_shared import importlib, server_scripts, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart2(ReferenceTestFixture, unittest.TestCase):
    def test_the_assembler_presses_the_slate_into_the_bare_phenolic_board(self):
        script = server_scripts()["blood_magic.js"]
        # The wood dust is smoked first (stations.js), so only smoked sawdust goes into the assembler.
        # Without this remove GregTech's own recipe makes bare boards from wood dust and glue, slate or no slate.
        remove = "event.remove({ output: 'gtceu:phenolic_circuit_board' })"
        self.assertEqual(script.count(remove), 1)
        self.assertLess(script.index(remove), script.index("gtceu.assembler('odd:phenolic_board')"))
        assembler = script[script.index(remove) : script.index("event.remove({ output: 'gtceu:phenolic_printed")]
        for part in (
            "2x odd:smoked_sawdust",
            "'bloodmagic:blankslate'",
            "'gtceu:glue 100'",
            "'2x gtceu:phenolic_circuit_board'",
        ):
            self.assertIn(part, assembler)
        etching = script[script.index("event.remove({ output: 'gtceu:phenolic_printed") : script.index("A heart valve")]
        self.assertNotIn("blankslate", etching)
        self.assertNotIn("event.shaped", etching)
        for part in (
            "iron_iii_chloride: 100",
            "sodium_persulfate: 200",
            "'4x #forge:foils/silver'",
            "'gtceu:phenolic_printed_circuit_board'",
        ):
            self.assertIn(part, etching)

    def test_the_quests_put_the_slate_in_the_bare_board(self):
        wanted = {
            ("mv", "good_circuit"): ("assembler", "two"),
            ("blood", "slate_line"): ("assembler", "two"),
            ("lv", "chem"): ("reactor takes none",),
        }
        for (key, name), parts in wanted.items():
            module = importlib.import_module(f"chapters.{key}")
            text = " ".join(next(q for q in module.QUESTS if q["key"] == name)["text"])
            self.assertNotIn("by hand", text)
            self.assertNotIn("your hands", text)
            for part in parts:
                self.assertIn(part, text)
