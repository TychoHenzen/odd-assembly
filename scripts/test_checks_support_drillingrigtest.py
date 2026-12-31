# ruff: noqa: F401,F811
from test_checks_shared import GregTech, Solver, exports, types


class DrillingRigTestFixture:
    def reachable(self, start):
        rig, casing, hatch = "gtceu:mv_fluid_drilling_rig", "gtceu:casing", "gtceu:ulv_energy_input_hatch"
        machine = {
            "id": rig,
            "tier": 2,
            "multiblock": True,
            "recipe_types": ["gtceu:dummy"],
            "output_limits": {},
            "structures": [[rig, casing, hatch]],
        }
        veins = [
            {"fluid": "a:oil", "weight": 20, "dimensions": ["minecraft:overworld"]},
            {"fluid": "a:gas", "weight": 20, "dimensions": ["minecraft:the_nether"]},
            {"fluid": "a:brine", "weight": 0, "dimensions": ["minecraft:overworld"]},
        ]
        exports = types.SimpleNamespace(
            items={rig, casing, hatch, "gtceu:mv_energy_input_hatch"},
            gregtech={
                "machines": [machine],
                "coils": [],
                "fluid_veins": veins,
                "recipe_types": [{"id": "gtceu:dummy", "group": "dummy", "proxies": []}],
            },
        )
        solver = Solver(GregTech(exports, None).setup, dict.fromkeys([rig, casing, *start], 1))
        return {key for key in solver.supply if key.startswith("fluid:")}
