"""Mutable plan for one turtle test group."""

CHUNKY = 'LeftUpgrade:"advancedperipherals:chunky_turtle"'
PICKAXE = 'RightUpgrade:"minecraft:diamond_pickaxe"'
# The rooms differ only in their middle block, so one of them is enough.
ROOMS = "execute in compactmachines:compact_world run "


class Sites:
    def __init__(self):
        self.commands, self.turtles, self.chests, self.next_id = [], [], [], 910
        self.inside = ""  # what goes before each command, to build in another dimension
        self.later = []  # commands for the function "feed", which runs a while after the build

    def add(self, *lines):
        self.commands += [self.inside + line for line in lines]

    def chest(self, x, y, z, items):
        self.add(f"setblock {x} {y} {z} minecraft:chest", *self.fill((x, y, z), items))

    def late_chest(self, at, items):
        """A chest whose items arrive only when the function "feed" runs."""
        self.add("setblock {} {} {} minecraft:chest".format(*at))
        self.later += [self.inside + line for line in self.fill(at, items)]

    @staticmethod
    def fill(at, items):
        lines, slot = [], 0
        for item, count in items:
            while count > 0:
                lines.append("item replace block {} {} {} container.{} with {} {}".format(
                    *at, slot, item, min(count, 64)))
                count, slot = count - 64, slot + 1
        return lines

    def turtle(self, x, y, z, jobs, advanced=False, pickaxe=False):
        kind = "advanced" if advanced else "normal"
        tools = CHUNKY + ("," + PICKAXE if pickaxe else "")
        block = f"computercraft:turtle_{kind}[facing=south]{{ComputerId:{self.next_id},On:1b,{tools}}}"
        self.add(f"setblock {x} {y} {z} {block}")
        self.turtles.append({"id": self.next_id, "jobs": jobs, "done": f"end {jobs[-1]}"})
        self.next_id += 1

    def expect(self, x, y, z, *wants, path="Items"):
        """What the container at x y z must hold. path is the NBT list to read: Items for a chest."""
        self.chests.append({"inside": self.inside, "at": f"{x} {y} {z}", "path": path,
                            "wants": [{"item": item, "count": count} for item, count in wants]})
