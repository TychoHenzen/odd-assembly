# ruff: noqa: F401
"""Runs the pack-tool tests. Use --offline to skip checks requiring a server export."""

import sys
import unittest

from test_checks_adaptertest_1 import AdapterTestPart1
from test_checks_adaptertest_2 import AdapterTestPart2
from test_checks_adaptertest_3 import AdapterTestPart3
from test_checks_adaptertest_4 import AdapterTestPart4
from test_checks_adaptertest_5 import AdapterTestPart5
from test_checks_adaptertest_6 import AdapterTestPart6
from test_checks_costtest_1 import CostTestPart1
from test_checks_drillingrigtest_1 import DrillingRigTestPart1
from test_checks_factorytest_1 import FactoryTestPart1
from test_checks_fieldtest_1 import FieldTestPart1
from test_checks_gatetest_1 import GateTestPart1
from test_checks_gatetest_10 import GateTestPart10
from test_checks_gatetest_11 import GateTestPart11
from test_checks_gatetest_2 import GateTestPart2
from test_checks_gatetest_3 import GateTestPart3
from test_checks_gatetest_4 import GateTestPart4
from test_checks_gatetest_5 import GateTestPart5
from test_checks_gatetest_6 import GateTestPart6
from test_checks_gatetest_7 import GateTestPart7
from test_checks_gatetest_8 import GateTestPart8
from test_checks_gatetest_9 import GateTestPart9
from test_checks_generatortest_1 import GeneratorTestPart1
from test_checks_generatortest_2 import GeneratorTestPart2
from test_checks_generatortest_3 import GeneratorTestPart3
from test_checks_generatortest_4 import GeneratorTestPart4
from test_checks_pricetest_1 import PriceTestPart1
from test_checks_referencetest_1 import ReferenceTestPart1
from test_checks_referencetest_10 import ReferenceTestPart10
from test_checks_referencetest_2 import ReferenceTestPart2
from test_checks_referencetest_3 import ReferenceTestPart3
from test_checks_referencetest_4 import ReferenceTestPart4
from test_checks_referencetest_5 import ReferenceTestPart5
from test_checks_referencetest_6 import ReferenceTestPart6
from test_checks_referencetest_7 import ReferenceTestPart7
from test_checks_referencetest_8 import ReferenceTestPart8
from test_checks_referencetest_9 import ReferenceTestPart9
from test_checks_shoptest_1 import ShopTestPart1
from test_checks_shoptest_2 import ShopTestPart2
from test_checks_shoptest_3 import ShopTestPart3
from test_checks_solvertest_1 import SolverTestPart1
from test_hv import HighVoltageTest
from test_forms_export import FormExportTest
from test_forms_mechanism import FormMechanismTest
from test_forms_quests import FormQuestTest
from test_forms_scripts import FormScriptsTest
from test_hv_create import HvCreatePartsTest
from test_ore_factory import OreFactoryTest

if "--offline" in sys.argv:
    sys.argv.remove("--offline")
    FormExportTest = unittest.skip("offline run, CI checks the fresh export")(FormExportTest)

if __name__ == "__main__":
    unittest.main()
