from test_checks_shared import unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestMainTests2(AdapterTestFixture, unittest.TestCase):
    def test_the_brewery_needs_mana_and_an_empty_vial_besides_the_ingredients(self):
        slots = self.adapted(self.SPEED)[0][0]
        self.assertEqual(self.kept(slots), {"botania:brewery": 1, "@mana": 1})
        self.assertEqual(self.used(slots), {"botania:vial": 1, "minecraft:nether_wart": 1, "minecraft:sugar": 1})
