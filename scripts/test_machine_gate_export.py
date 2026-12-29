"""Export-backed throughput checks for the GregTech core machines."""
import os
import unittest

import prices
from checks import exports, forms
from checks.factory import factory_demand
from checks.reach import Reach
from form_fixtures import ROOT


@unittest.skipUnless(os.path.exists(os.path.join(ROOT, exports.EXPORT_DIR, "recipes.json")),
                     "needs the export of a test server boot")
class MachineGateExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = exports.load_exports(ROOT)
        cls.exports.load_recipes()
        cls.reach = Reach(cls.exports)

    def test_the_mv_factory_uses_each_gregtech_gate_machine_at_least_ten_times(self):
        crafts = factory_demand(*prices.cheapest(self.exports, self.reach))[1]
        for form in ("packer", "canner", "fluid heater"):
            with self.subTest(form):
                self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS)
