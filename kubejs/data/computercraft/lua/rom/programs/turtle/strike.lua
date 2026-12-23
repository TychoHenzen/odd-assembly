-- strike <certus|steel> [strikes]: lets lightning charge certus quartz or magnetize steel rods.
--
-- Put a lightning rod in front of the turtle, on the same height and under the open sky. Put
-- stone below the rod and on its other three sides. One block higher, leave the space above
-- the rod and above the turtle free, and put glass all around these two spaces, so that
-- nothing rolls away. Put one chest behind the turtle, which holds certus quartz gems or
-- steel rods and some coal, and gets the products.
--
-- Each strike changes 16 items. Without a thunderstorm the turtle picks them up again.
local odd = require("odd")

local RECIPES = {
  certus = { "gtceu:certus_quartz_gem", "ae2:charged_certus_quartz_crystal" },
  steel = { "gtceu:steel_rod", "gtceu:magnetic_steel_rod" },
}
local kind, strikes = ...
if not RECIPES[kind] then
  print("Usage: strike <certus|steel> [strikes]")
  return
end
local GEM, CHARGED = RECIPES[kind][1], RECIPES[kind][2]
-- A strike destroys every item that it does not change, so more than 16 would go to waste.
local PER_STRIKE = 16
-- A second strike would destroy the products, so they must not lie there for long.
local SECONDS = 20

strikes = tonumber(strikes)

local function takeAll(suck)
  while suck() do end
end

local function turnAround()
  turtle.turnRight()
  turtle.turnRight()
end

-- The products appear above the rod. Some fall down next to it, and others stay on top of
-- the rod or roll onto the turtle.
local function collect()
  takeAll(turtle.suckUp)
  odd.wait("Cannot go up", turtle.up)
  takeAll(turtle.suck)
  odd.wait("Cannot go down", turtle.down)
end

-- The turtle hangs one block too high when it restarted in the middle of collect().
if not turtle.detect() then turtle.down() end

local done = 0
while not strikes or done < strikes do
  if odd.count(GEM) < PER_STRIKE then
    turnAround()
    odd.need("front", GEM, PER_STRIKE)
    odd.fuel("front", 2)
    turnAround()
  end
  odd.select(GEM)
  turtle.drop(PER_STRIKE)
  sleep(SECONDS)
  takeAll(turtle.suck)

  if odd.count(GEM) < PER_STRIKE then
    collect()
    local charged = odd.count(CHARGED)
    turnAround()
    odd.put("front", CHARGED)
    turnAround()
    done = done + 1
    print("Strike " .. done .. " gave " .. charged .. " " .. CHARGED .. ".")
  end
end
