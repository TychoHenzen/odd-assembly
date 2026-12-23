-- runes <water|fire|earth|air> [crafts]: makes elemental runes on a runic altar.
--
-- Put the turtle next to the altar, facing it. Put a chest with supplies on top of the
-- turtle and a chest for the runes below it. Point a mana spreader at the altar.
--
-- The altar tosses the runes up. Put a block on each of the other three sides of the space
-- above the altar, and one more on top of that space. Without that lid a rune can land on the
-- supply chest, and the turtle then waits forever.
--
-- The supply chest needs a Wand of the Forest, livingrock, mana powder, manasteel ingots
-- and the three items of the rune, which the table below lists. Each craft makes two runes.
local odd = require("odd")

local RECIPES = {
  water = { "minecraft:bone_meal", "minecraft:sugar_cane", "minecraft:fishing_rod" },
  fire = { "minecraft:nether_brick", "minecraft:gunpowder", "minecraft:nether_wart" },
  earth = { "minecraft:stone", "minecraft:coal_block", "minecraft:.*_mushroom" },
  air = { "minecraft:.*_carpet", "minecraft:feather", "minecraft:string" },
}
local COMMON = { "botania:mana_powder", "botania:manasteel_ingot" }
local WAND, LIVINGROCK = "botania:twig_wand", "botania:livingrock"

local kind, crafts = ...
crafts = tonumber(crafts)
if not RECIPES[kind] then
  print("Usage: runes <water|fire|earth|air> [crafts]")
  return
end
local rune = "botania:rune_" .. kind

-- Clicks the altar with an item, which puts one of it on the altar.
local function put(item)
  odd.select(item)
  return turtle.place()
end

-- Clicks the altar with the wand until it has enough mana and gives the runes. The turtle
-- also picks up the livingrock that an early click left there, and puts it back.
local function finish()
  if odd.count(LIVINGROCK) > 0 then put(LIVINGROCK) end
  sleep(1)
  put(WAND)
  sleep(2)
  while turtle.suck() do end
  return odd.count(rune) > 0
end

local done = 0
while not crafts or done < crafts do
  local items = { COMMON[1], COMMON[2], RECIPES[kind][1], RECIPES[kind][2], RECIPES[kind][3] }
  odd.need("top", WAND, 1)
  odd.need("top", LIVINGROCK, 1)
  -- Everything first, so that a half filled altar never waits for the last item.
  for _, item in ipairs(items) do odd.need("top", item, 1) end
  for _, item in ipairs(items) do
    odd.wait("The altar does not take " .. item, function() return put(item) end, 1)
  end
  odd.wait("Waiting for mana", finish, 2)
  odd.put("bottom", rune)
  done = done + 1
  print("Craft " .. done .. " is finished.")
end
