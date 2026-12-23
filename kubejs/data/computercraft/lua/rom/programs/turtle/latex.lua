-- latex [blocks]: turns the latex of a tapped jungle tree into latex blocks.
--
-- Put the turtle in front of the bucket that hangs under a tap, with an Ex Nihilo barrel on
-- its left. Put a chest with empty buckets and tiny piles of sulfur dust on top of the
-- turtle and a chest for the latex blocks below it. The turtle needs no fuel.
local odd = require("odd")

local EMPTY, FULL = "minecraft:bucket", "odd:latex_bucket"
local SULFUR, BLOCK = "gtceu:tiny_sulfur_dust", "odd:latex_block"

-- The click does nothing until the hanging bucket is full.
local function harvest()
  odd.select(EMPTY)
  turtle.place()
  return odd.count(FULL) > 0
end

local function pour()
  return not odd.select(FULL) or turtle.place()
end

local blocks = tonumber((...))
local done = 0
while not blocks or done < blocks do
  if odd.count(FULL) == 0 then
    odd.need("top", EMPTY, 1)
    odd.wait("Waiting for the tap", harvest, 10)
  end
  odd.need("top", SULFUR, 1)
  turtle.turnLeft()
  odd.wait("The barrel is not free", pour)
  odd.select(SULFUR)
  turtle.drop(1)
  odd.wait("Waiting for the latex to set", function() return turtle.suck() or odd.count(BLOCK) > 0 end, 1)
  turtle.turnRight()
  odd.put("bottom", BLOCK)
  done = done + 1
  print("Block " .. done .. " is finished.")
end
