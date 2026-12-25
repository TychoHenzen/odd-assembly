-- soak [rounds]: grows fluix crystals in water.
--
-- Put the turtle over one block of water that sits in a pit with stone on its four sides and
-- below, so that no current carries the items away. Put a chest on top of the turtle with
-- charged certus quartz, redstone dust and nether quartz in equal numbers. The crystals go
-- back into the same chest. The turtle needs no fuel and never moves.
--
-- A charged certus crystal, a redstone dust and a nether quartz that lie in the same water
-- turn into two fluix crystals. The turtle drops one of each, waits, and picks up what lies
-- there.
local odd = require("odd")

local INPUTS = { "ae2:charged_certus_quartz_crystal", "minecraft:redstone", "minecraft:quartz" }
local CRYSTAL = "ae2:fluix_crystal"
local SETTLE, SECONDS = 5, 20

local rounds = tonumber((...))
local done = 0
while not rounds or done < rounds do
  for _, input in ipairs(INPUTS) do odd.need("top", input, 1) end
  for _, input in ipairs(INPUTS) do
    odd.select(input)
    turtle.dropDown(1)
  end
  -- The items have to lie in the water for a moment, so a turtle that picks them up at once
  -- takes the three items back and grows nothing.
  sleep(SETTLE)
  local waited = 0
  while odd.count(CRYSTAL) < 2 and waited < SECONDS do
    if not turtle.suckDown() then sleep(1) waited = waited + 1 end
  end
  if odd.count(CRYSTAL) < 2 then
    print("Nothing grew. Is the block below water, and is the chest in step?")
  end
  done = done + 1
  odd.put("top", CRYSTAL)
  for _, input in ipairs(INPUTS) do odd.put("top", input) end
  print("Soaked " .. done .. " rounds.")
end
