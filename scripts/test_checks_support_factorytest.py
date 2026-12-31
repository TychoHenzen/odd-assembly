# ruff: noqa: F401,F811
from test_checks_shared import Rule, Slot, need, types


class FactoryTestFixture:
    def flower_reach(self, stone):
        """A flower that turns stone into one of two kinds by chance, and a hull that takes stone in the slot."""
        rules = [Rule("flower/forest", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:forest", 1)]),
                 Rule("flower/plains", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:plains", 1)]),
                 Rule("hull", [stone, Slot(("t:plate",), 4, True)], [("t:hull", 1)])]
        kinds = {"flower/forest": "botania:marimorphosis", "flower/plains": "botania:marimorphosis",
                 "hull": "gtceu:assembler"}
        return types.SimpleNamespace(rules=rules, kinds=kinds)
