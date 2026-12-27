-- bake [items]: bakes charcoal dust into carbon slugs on a lit campfire.
--
-- Put the turtle on top of a lit campfire, with solid blocks on the other four sides of the fire so
-- that the slugs cannot pop out sideways, and a chest with charcoal dust on top of the turtle. The
-- slugs go back into the same chest. The turtle needs no fuel and never moves.
--
-- A campfire holds four items and takes thirty seconds for each of them, so the turtle puts
-- four on it, waits, and takes them back as the campfire drops them.
local odd = require("odd")

local DUST, SLUG = "gtceu:charcoal_dust", "odd:carbon_slug"
local SLOTS, SECONDS = 4, 31

local items = tonumber((...))
local done = 0
while not items or done < items do
  local batch = math.min(SLOTS, items and items - done or SLOTS)
  odd.need("top", DUST, 1)
  odd.take("top", DUST, batch)
  local placed = 0
  while placed < batch and odd.select(DUST) and turtle.placeDown() do placed = placed + 1 end
  if placed == 0 then
    print("The campfire takes nothing. Is it lit, and does the tag turtle_can_use hold it?")
    sleep(5)
  else
    sleep(SECONDS)
    -- The campfire drops each slug when its own thirty seconds are over.
    local waited = 0
    while odd.count(SLUG) < placed and waited < 120 do
      if not turtle.suckDown() then sleep(1) waited = waited + 1 end
    end
    local baked = odd.count(SLUG)
    odd.put("top", SLUG)
    odd.put("top", DUST)
    done = done + baked
    print("Baked " .. done .. " " .. SLUG .. ".")
  end
end
