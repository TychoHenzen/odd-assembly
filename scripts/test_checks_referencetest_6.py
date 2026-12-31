# ruff: noqa: F401,F811
from test_checks_shared import re, server_scripts, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart6(ReferenceTestFixture, unittest.TestCase):
    def test_the_facade_crafts_and_the_cable_form_of_the_provider_stay(self):
        # Keeps: no script removes the facade crafts, so facades still come out of a grid, and the cable form of
        # the provider still converts to the block form.
        for name, script in server_scripts().items():
            self.assertNotIn("pattern_providers_interface_alt", script, name)
            for crafted in ("ae2:special/facade", "gtceu:crafting/facade_cover"):
                self.assertNotIn(crafted, script, name)
            for facade in ("ae2:facade'", "gtceu:facade_cover'"):
                self.assertNotRegex(script, r"remove\(\{[^}]*" + re.escape(facade), name)

    def test_only_the_provider_and_the_wall_take_a_facade_or_a_cover(self):
        # Keeps: every MV machine recipe stays as it is, with its core and no new cover. Each facade item may
        # appear once in all the server scripts, and the two tests above show that the one place is its recipe.
        scripts = server_scripts()
        for ingredient, owner in (("ae2:facade", "ae2.js"), ("gtceu:facade_cover", "compact_crafting.js")):
            quoted = re.compile("['\"]" + re.escape(ingredient) + "['\"]")
            seen = {name: len(quoted.findall(script)) for name, script in scripts.items()}
            self.assertEqual({name: count for name, count in seen.items() if count}, {owner: 1}, ingredient)

    def test_the_pack_check_knows_both_facade_crafts_and_needs_a_block_for_each(self):
        from checks import ae2, recipes, world

        actions = {name: (inputs, outputs) for name, inputs, outputs in [*ae2.ACTIONS, *world.ACTIONS]}
        self.assertEqual(
            actions["making AE2 facades"], (["minecraft:cobblestone", "4 ae2:cable_anchor"], ["4 ae2:facade"])
        )
        self.assertEqual(
            actions["making GregTech facade covers"],
            (["#forge:plates/iron", "minecraft:cobblestone"], ["6 gtceu:facade_cover"]),
        )
        # The two recipes have no JSON, so the actions stand in for them.
        self.assertLessEqual({"ae2:facade", "gtceu:crafting_facade_cover"}, recipes.IGNORED)
