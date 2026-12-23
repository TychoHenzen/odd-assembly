-- tend <coke|fire|clay|crystals> <length> [rounds]: tends a row of blocks that change by themselves.
--
-- Give the turtle a pickaxe. Put it at the end of the row, one block higher than the blocks,
-- with a chest of supplies on top of it and a chest for the products below it. The row starts
-- in front of the turtle and is <length> blocks long:
--
--   supplies
--   turtle   >  >  >  >        the turtle walks here, so keep it free
--   products #  #  #  #        the row
--            c  c  c  c        lit campfires for bricks and clay
--
-- A row of crystal beds stands on the ground instead and has dripstone over it: water, then a
-- stone block, then the dripstone, with two free blocks between its tip and the bed.
--
-- The turtle takes out what is finished, puts a fresh block there and comes back to unload.
local odd = require("odd")

local ROWS = {
  coke = { raw = "odd:unfired_coke_bricks", products = { "gtceu:coke_oven_bricks" } },
  fire = { raw = "odd:unfired_firebricks", products = { "gtceu:firebricks" } },
  -- Clay breaks into balls.
  clay = { raw = "minecraft:mud", products = { "minecraft:clay_ball", "minecraft:clay" } },
  crystals = { raw = "odd:crystal_bed", products = { "odd:silicon_seed" } },
}
local SECONDS = 20

local kind, length, rounds = ...
length, rounds = tonumber(length), tonumber(rounds)
local row = ROWS[kind]
if not row or not length then
  print("Usage: tend <coke|fire|clay|crystals> <length> [rounds]")
  return
end

local function step(walk)
  odd.wait("Something is in the way", walk, 1)
end

-- The turtle stopped in the middle of the row when no chest is on top of it.
local function onTheRow()
  return not peripheral.hasType("top", "inventory")
end
while onTheRow() do step(turtle.back) end

local done = 0
while not rounds or done < rounds do
  odd.fuel("top", 2 * length)
  odd.take("top", row.raw, math.min(64, length))
  local taken = 0
  for _ = 1, length do
    step(turtle.forward)
    local there, block = turtle.inspectDown()
    if there and block.name ~= row.raw then
      if turtle.digDown() then taken = taken + 1 end
      there = false
    end
    if not there and odd.select(row.raw) then turtle.placeDown() end
  end
  for _ = 1, length do step(turtle.back) end
  for _, product in ipairs(row.products) do odd.put("bottom", product) end
  done = done + 1
  print("Round " .. done .. " took out " .. taken .. " blocks.")
  if not rounds or done < rounds then sleep(SECONDS) end
end
