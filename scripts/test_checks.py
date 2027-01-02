# ruff: noqa: F401
"""Runs the pack-tool tests. Use --offline to skip checks requiring a server export."""

import sys
import unittest

from test_checks_adapter_cases import AdapterTest
from test_checks_costtest_1 import CostTest
from test_checks_drillingrigtest_1 import DrillingRigTest
from test_checks_factory_cases import FactoryTest
from test_checks_field_cases import FieldTest
from test_checks_gate_cases import GateTest
from test_checks_generator_cases import GeneratorTest
from test_checks_pricetest_1 import PriceTest
from test_checks_reference_cases import ReferenceTest
from test_checks_shop_cases import ShopTest
from test_checks_solvertest_1 import SolverTest
from test_hv import HighVoltageTest
from test_hv_parts import HvPartsTest
from test_ev_parts import EvPartsTest
from test_iv_boards import IVBoardTest
from test_iv_board_review_fixes import IVBoardReviewFixTest
from test_ev_controllers import EvControllersTest
from test_ev_network import EvNetworkTest
from test_ev_network_reach import EvNetworkReachTest
from test_ev_receipt import EvReceiptTest
from test_fixture_placement import FixturePlacementTest
from test_boundary_fixture_order import BoundaryFixtureOrderTest
from test_forms_ae2 import Ae2FormsTest
from test_field_core import FieldCoreTest
from test_plastic_etching import PlasticEtchingTest
from test_forms_export import FormExportTest
from test_forms_mechanism import FormMechanismTest
from test_forms_quests import FormQuestTest
from test_forms_precision_quests import PrecisionQuestTest
from test_machine_gate_export import MachineGateExportTest
from test_machine_gates import MachineGateScriptsTest
from test_create_gates import CreateGateTest
from test_forms_parts import FormPartsTest
from test_forms_scripts import FormScriptsTest
from test_create_form_scripts import CreateFormScriptsTest
from test_hv_create import HvCreatePartsTest
from test_ev_create import EvCreateTest
from test_ore_factory import OreFactoryTest
from test_spawn_rewards import SpawnRewardParity
from test_quest_visibility import QuestVisibilityTest
from test_relax_layout import RelaxLayoutTests
from test_relax_layout_direction import RelaxLayoutDirectionTests
from test_relax_octilinear import CoordinatedAlignmentTests
from test_issue99_layouts import Issue99LayoutTests
from test_issue95_layouts import Issue95LayoutTests
from test_storm_fixture import StormFixtureTest

if "--offline" in sys.argv:
    sys.argv.remove("--offline")
    FormExportTest = unittest.skip("offline run, CI checks the fresh export")(FormExportTest)

if __name__ == "__main__":
    unittest.main()
