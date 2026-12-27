from quest_data import check, item, quest  # noqa: F401

TITLE = "Turtles"
ICON = "computercraft:turtle_advanced"
GROUP = "guides"

# The quests that automate one craft stay where they are. This chapter teaches what they take for granted,
# and its last quest points to each of them.
QUESTS = [
    quest("tools", "Tools and Tables for a Turtle", 0, 0,
          item("minecraft:diamond_pickaxe"), after=["miniature/turtle", "odd2/diamonds"],
          text=["A turtle does only what its hands can do, and you give it hands in a crafting grid. Put the "
                "turtle and a diamond pickaxe next to each other, and it comes out as a turtle with a pickaxe, "
                "which digs. An axe, a shovel and a hoe work the same way.",
                "A crafting table in the grid gives a turtle that can craft in its own slots. The programs of "
                "the pack need no such turtle. The tend program wants a pickaxe, and the blast program wants an "
                "advanced turtle, because an explosion destroys a normal one."]),
    quest("edit", "Read and Change a Program", 2, 0, check(), after=["tools"],
          text=["Type edit and the path of a program, such as edit rom/programs/turtle/latex.lua, and the turtle "
                "shows its text. The pack's programs lie in a folder that nobody can save to, so to change one, "
                "copy it first with copy rom/programs/turtle/latex.lua mylatex, and edit the copy.",
                "Each program starts with a comment that tells you what it does and how to set up the chest "
                "and the turtle. Read it before you build anything, because the layout has to fit exactly.",
                "To start a program again after a restart, type edit startup and write the command into it, "
                "such as shell.run(\"latex\"). Tick this quest when you have changed a copy of a program."]),
    quest("disk", "Copy a Program to Another Turtle", 4, 0,
          [item("computercraft:disk_drive"), item("computercraft:disk")], after=["edit"],
          text=["Put a disk drive next to a turtle and a floppy disk in the drive, and the disk shows as a "
                "folder called disk. Type copy mylatex disk/mylatex to save the program on the disk.",
                "Carry the disk to the next turtle, put it in a drive there and type copy disk/mylatex "
                "mylatex. The programs of the pack are on every turtle already, so a disk is for the ones you "
                "write yourself, such as a program that does two of the jobs in turn."]),
    quest("programs", "Ten Programs, Ten Quests", 6, 0, check(), after=["disk", "miniature/turtle"],
          text=["The pack adds seven programs to every turtle, and three short names for them. The quest "
                "that sets each one up is named here.",
                "field builds a miniaturization field, and frames is short for field miniaturized_frame: "
                "Automated Miniaturization, in Miniaturization.",
                "tend looks after a row of blocks: A Kiln That Runs Itself, in Crafting in the World, and The "
                "Crystal Cave, in Crystals, Light and Chips.",
                "dip works a pool: Keep the Pool Full, in Crafting in the World.",
                "blast makes diamonds and clad steel, and diamonds is short for blast diamonds: Blasting on "
                "Schedule and Automate the Diamonds, in Crafting in the World.",
                "strike lets lightning charge a stack, and certus is short for strike certus: Harvest a "
                "Thunderstorm in Crafting in the World, and Automate the Lightning in 6. ME Network.",
                "runes fills the runic altar: Automate the Runes, in Botania.",
                "latex empties the tree taps: Automate the Latex, in 3. Steam Age.",
                "Type field, tend, dip, blast, strike or runes alone and the program tells you how to use it. "
                "Certus, diamonds, frames and latex start work at once, so set up the turtle before you type "
                "them. Tick this quest when you know where each one belongs."]),
]
