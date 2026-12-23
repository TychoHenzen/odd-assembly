-- diamonds [blasts]: blows up coal blocks to make diamonds.
--
-- Use an advanced turtle, because a blast destroys a normal one. Put it in front of a hole
-- of one block that has obsidian on its other five sides. Put one chest behind the turtle,
-- which holds the supplies and gets the diamonds. Leave the other sides of the turtle free,
-- because the blast reaches a little around its edges.
--
-- The chest needs a flint and steel, coal blocks and either powderbarrels or TNT.
-- Each blast turns eight coal blocks into four diamonds.
local odd = require("odd")

local COAL, DIAMOND = "minecraft:coal_block", "minecraft:diamond"
local EXPLOSIVES = { "gtceu:powderbarrel", "minecraft:tnt" }
local LIGHTER = "minecraft:flint_and_steel"
local COAL_PER_BLAST = 8

if not term.isColor() then error("A blast would destroy this turtle. Use an advanced one.", 0) end
local blasts = tonumber((...))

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
  odd.need("front", COAL, COAL_PER_BLAST)
  odd.need("front", LIGHTER, 1)
  local explosive = odd.wait("Waiting for a powderbarrel or TNT", takeExplosive)
  turnAround()

  odd.select(explosive)
  odd.wait("Cannot place the explosive", turtle.place)
  -- A lit explosive is no longer a block, so the coal fits into the hole before the blast.
  odd.select(LIGHTER)
  odd.wait("Cannot light the explosive", turtle.place)
  odd.select(COAL)
  turtle.drop(COAL_PER_BLAST)

  sleep(5)
  while turtle.suck() do end
  local made = odd.count(DIAMOND)
  turnAround()
  odd.put("front", DIAMOND)
  turnAround()
  done = done + 1
  print("Blast " .. done .. " gave " .. made .. " diamonds.")
end
