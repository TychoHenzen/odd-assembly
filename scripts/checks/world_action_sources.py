"""Actions generated from exported ores and fluid containers."""

PICKAXE = "!#minecraft:pickaxes"


def ore_rules(read):
    """Mining a GregTech ore block that an orechid grew. Other ore blocks have no source."""
    for ore in read.items_like(r"gtceu:(?!crushed_|purified_|refined_).*_ore"):
        raw = ore.replace("gtceu:", "gtceu:raw_").removesuffix("_ore")
        if raw in read.exports.items:
            yield read.world_rule(f"mining {ore}", [ore, PICKAXE], [raw])


def fluid_container_actions(buckets):
    """Filling and emptying a bucket, for each fluid that has a bucket item."""
    for fluid, bucket in buckets.items():
        yield f"filling a bucket with {fluid}", ["minecraft:bucket", f"1000 fluid:{fluid}"], [bucket]
        yield f"emptying a bucket of {fluid}", [bucket], [f"1000 fluid:{fluid}", "minecraft:bucket"]
