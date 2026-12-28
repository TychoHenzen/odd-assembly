-- heat [blocks]: heats sky stone into smooth sky stone with an entropy manipulator.
--
-- Put the turtle, with a pickaxe, in front of an empty space, and a chest on top of it that
-- holds the manipulator and the blocks of sky stone. The smooth blocks go back into the same
-- chest. The turtle needs no fuel and never moves.
--
-- The turtle puts a block down and clicks it with the manipulator, which heats it. A turtle
-- clicks as a player does when it does not sneak. Then it mines the block again. The
-- manipulator spends power on every click, so charge it in a charger now and then.
local odd = require("odd")

local TOOL, BLOCK, SMOOTH = "ae2:entropy_manipulator", "ae2:sky_stone_block", "ae2:smooth_sky_stone_block"

local blocks = tonumber((...))
local done = 0
odd.need("top", TOOL, 1)
while not blocks or done < blocks do
  odd.need("top", BLOCK, 1)
  odd.select(BLOCK)
  turtle.place()
  odd.select(TOOL)
  turtle.place()
  turtle.dig()
  if odd.count(SMOOTH) == 0 then
    print("The block stayed rough. Is the manipulator charged?")
    odd.put("top", BLOCK)
    sleep(5)
  else
    odd.put("top", SMOOTH)
    done = done + 1
    print("Heated " .. done .. " " .. SMOOTH .. ".")
  end
end
