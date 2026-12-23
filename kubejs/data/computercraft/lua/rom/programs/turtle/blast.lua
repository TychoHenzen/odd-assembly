-- blast <diamonds|clad> [blasts]: makes things in an explosion.
--
-- Use an advanced turtle, because a blast destroys a normal one. Put it in front of a hole
-- of one block that has obsidian on its other five sides. Put one chest behind the turtle,
-- which holds the supplies and gets the diamonds. Leave the other sides of the turtle free,
-- because the blast reaches a little around its edges.
--
-- The chest needs a flint and steel, either powderbarrels or TNT, and the blocks:
--   diamonds   8 coal blocks for each blast, which give 4 diamonds
--   clad       4 aluminium and 4 steel blocks, which give 12 blocks of explosion-clad steel
local odd = require("odd")

local RECIPES = {
  diamonds = { inputs = { ["minecraft:coal_block"] = 8 }, product = "minecraft:diamond" },
  clad = { inputs = { ["gtceu:aluminium_block"] = 4, ["gtceu:steel_block"] = 4 }, product = "odd:clad_steel" },
}
local EXPLOSIVES = { "gtceu:powderbarrel", "minecraft:tnt" }
local LIGHTER = "minecraft:flint_and_steel"

local kind, blasts = ...
local recipe = RECIPES[kind]
if not recipe then
  print("Usage: blast <diamonds|clad> [blasts]")
  return
end
if not term.isColor() then error("A blast would destroy this turtle. Use an advanced one.", 0) end
blasts = tonumber(blasts)

local function turnAround()
  turtle.turnRight()
  turtle.turnRight()
end

local function takeExplosive()
  for _, explosive in ipairs(EXPLOSIVES) do
    if odd.take("front", explosive, 1) then return explosive end
  end
  return false
end

local done = 0
while not blasts or done < blasts do
  turnAround()
  for item, amount in pairs(recipe.inputs) do odd.need("front", item, amount) end
  odd.need("front", LIGHTER, 1)
  local explosive = odd.wait("Waiting for a powderbarrel or TNT", takeExplosive)
  turnAround()

  odd.select(explosive)
  odd.wait("Cannot place the explosive", turtle.place)
  -- A lit explosive is no longer a block, so the blocks fit into the hole before the blast.
  odd.select(LIGHTER)
  odd.wait("Cannot light the explosive", turtle.place)
  for item, amount in pairs(recipe.inputs) do
    odd.select(item)
    turtle.drop(amount)
  end

  sleep(5)
  while turtle.suck() do end
  local made = odd.count(recipe.product)
  turnAround()
  odd.put("front", recipe.product)
  turnAround()
  done = done + 1
  print("Blast " .. done .. " gave " .. made .. " " .. recipe.product .. ".")
end
