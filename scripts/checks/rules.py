"""The rules that check_pack.py reasons with, and the readers that build them.

Everything a player can have is a key: an item ID ("minecraft:dirt"), a fluid ID
with a prefix ("fluid:minecraft:water"), or a fact that starts with "@", such as
"@power:2" for being able to power MV machines. A rule says that a player who has
its slots gets its outputs. Recipes, machines and actions in the world all become
rules, so the solver needs no special cases.
"""
import re
from collections import namedtuple

# One of the options is enough. A slot that is not consumed needs its amount only once.
Slot = namedtuple("Slot", "options amount consumed")
# outputs is a list of (key, amount). A recycling rule takes a finished thing apart, so
# it is never the way to get the first one.
Rule = namedtuple("Rule", "name slots outputs recycling", defaults=(False,))

# Weakest first. Every recipe that asks for an orb also takes a better one.
BLOOD_ORBS = tuple(f"bloodmagic:{name}bloodorb" for name in ("weak", "apprentice", "magician", "master", "archmage"))

_BREW_KEY = re.compile(r'brewKey:\s*"([^"]+)"')
_WORLD_TERM = re.compile(r"(!?)(?:(\d+) )?(#|fluid:#|fluid:)?(\S+)")


def need(*options, amount=1):
    """A slot for something that is used but not used up, such as a machine."""
    return Slot(options, amount, False)


def brewed(item, brew):
    """The key for a vial, flask or other container that holds a Botania brew, such as
    "botania:brew_vial[botania:speed]". The item ID alone could not tell two brews apart."""
    return f"{item}[{brew}]"


class UnknownIngredient(ValueError):
    pass


class Reader:
    """Turns the ways recipes write ingredients and results into slots and outputs."""

    def __init__(self, exports):
        self.exports = exports

    def item_tag(self, tag):
        return tuple(self.exports.item_tags.get(tag, ()))

    def fluid_tag(self, tag):
        return tuple("fluid:" + fluid for fluid in self.exports.fluid_tags.get(tag, ()))

    def items_like(self, pattern):
        """Every item whose ID matches, for machines that come in many woods or materials."""
        return tuple(sorted(item for item in self.exports.items if re.fullmatch(pattern, item)))

    def block(self, block_id):
        """The key for having a block in the world."""
        if block_id in self.exports.block_items:
            return self.exports.block_items[block_id]
        if block_id not in self.exports.items and block_id in self.exports.fluids:
            return "fluid:" + block_id
        return block_id

    def block_state(self, data):
        """Every key that can stand for a block in the world, however the recipe names it."""
        if isinstance(data, str):
            data = {"tag": data[1:]} if data.startswith("#") else {"block": data}
        if "tag" in data:
            return tuple(self.block(block) for block in self.exports.block_tags.get(data["tag"], ()))
        blocks = data.get("blocks") or [data.get("block") or data.get("name")]
        if blocks == [None]:
            raise UnknownIngredient(f"cannot read the block {str(data)[:120]}")
        return tuple(self.block(block) for block in blocks)

    def slot(self, data, consumed=True):
        options, amount = self._options(data)
        return Slot(tuple(dict.fromkeys(options)), max(int(amount), 1), consumed)

    def _options(self, data):
        """Returns the keys that satisfy an ingredient, and the amount it asks for."""
        if isinstance(data, str):
            return (self.item_tag(data[1:]) if data.startswith("#") else (data,)), 1
        if isinstance(data, list):
            return [key for entry in data for key in self._options(entry)[0]], 1
        amount = data.get("amount", data.get("count", data.get("Count", 1)))
        if data.get("type") == "gtceu:circuit":
            return ("gtceu:programmed_circuit",), 1
        if data.get("type") == "bloodmagic:bloodorb":
            return BLOOD_ORBS[data["orb_tier"] - 1:], 1
        if data.get("type") == "forge:difference":
            without = self._options(data["subtracted"])[0]
            return [key for key in self._options(data["base"])[0] if key not in without], amount
        if "ingredient" in data:
            return self._options(data["ingredient"])[0], amount
        if "tag" in data:
            # GregTech writes fluid tags inside "value", which the branch below handles.
            return self.item_tag(data["tag"]), amount
        if "fluidTag" in data:
            return self.fluid_tag(data["fluidTag"]), amount
        if "item" in data and isinstance(data["item"], str):
            # An ingredient that asks for one brew by its NBT, which only differs in the brew.
            found = _BREW_KEY.search(str(data.get("nbt", "")))
            return ((brewed(data["item"], found.group(1)) if found else data["item"]),), amount
        if isinstance(data.get("fluid"), str):
            return ("fluid:" + data["fluid"],), amount
        if isinstance(data.get("fluid"), dict):
            return self._options(data["fluid"])
        if "id" in data:
            return (data["id"],), amount
        if isinstance(data.get("value"), list):
            keys = [key for entry in data["value"] for key in
                    (self.fluid_tag(entry["tag"]) if "tag" in entry else ("fluid:" + entry["fluid"],))]
            return keys, amount
        raise UnknownIngredient(f"cannot read the ingredient {str(data)[:120]}")

    def output(self, data):
        """Returns (key, amount) for a result."""
        slot = self.slot(data)
        return slot.options[0], slot.amount

    def world_rule(self, name, inputs, outputs):
        """Builds a rule from the short notation that world.py explains."""
        slots = []
        for term in inputs:
            keep, amount, kind, name_part = _WORLD_TERM.fullmatch(term).groups()
            options = {"#": self.item_tag, "fluid:#": self.fluid_tag}.get(kind, lambda _: (term_key(kind, name_part),))
            slots.append(Slot(tuple(options(name_part)), int(amount or 1), not keep))
        made = []
        for term in outputs:
            _, amount, kind, name_part = _WORLD_TERM.fullmatch(term).groups()
            made.append((term_key(kind, name_part), int(amount or 1)))
        return Rule(name, slots, made)


def term_key(kind, name):
    return (kind or "") + name


def merge(slots):
    """Adds up slots that ask for the same thing, such as nine ingots in a grid."""
    merged = {}
    for slot in slots:
        key = (slot.options, slot.consumed)
        merged[key] = merged.get(key, 0) + slot.amount if slot.consumed else max(merged.get(key, 0), slot.amount)
    return [Slot(options, amount, consumed) for (options, consumed), amount in merged.items()]
