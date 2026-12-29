# ruff: noqa: F401,F811
from test_checks_shared import ADAPTERS, Context, Reader, exports, types


class AdapterTestFixture:
    """Runs the adapters of the mods with several recipe types on small recipes."""

    DIP = {
        "type": "lychee:item_inside",
        "item_in": {"item": "a:dirt"},
        "block_in": {"blocks": ["a:mud"]},
        "post": [
            {"type": "drop_item", "item": "a:brick"},
            {"type": "place", "block": "minecraft:air", "contextual": {"type": "chance", "chance": 0.125}},
        ],
    }

    SPEED = {"type": "botania:brew", "brew": "botania:speed",
             "ingredients": [{"item": "minecraft:nether_wart"}, {"item": "minecraft:sugar"}]}

    def adapt(self, recipe):
        found = self.adapted(recipe)
        self.assertLessEqual(len(found), 1)
        if not found:
            return [], []
        return found[0]

    def used(self, slots):
        """The amount that a recipe takes of each thing, without what it gives back."""
        return {slot.options[0]: slot.amount for slot in slots if slot.consumed}

    def kept(self, slots):
        return {slot.options[0]: slot.amount for slot in slots if not slot.consumed}

    def reader(self):
        return Reader(types.SimpleNamespace(
            items={"botania:apothecary_default", "exnihilosequentia:oak_barrel"}, fluids={"a:water"},
            block_items={"a:wire": "a:dust"}, item_tags={"a:rocks": ["a:stone", "a:slate"]}, fluid_tags={},
            block_tags={"a:logs": ["a:oak", "a:birch"]}))

    def adapted(self, recipe):
        """Every recipe that the adapter of the type makes of this one, each as (slots, outputs)."""
        return list(ADAPTERS[recipe["type"]](recipe, Context(self.reader(), {}, ADAPTERS)))
