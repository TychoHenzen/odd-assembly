-- dip <boards|tin|copper|red_alloy|wood|wafers> [items]: dips items into a pool and keeps it full.
--
-- Put the turtle in front of a hole of one block, with solid blocks on its other five sides.
-- Put a chest with the items and with full buckets on top of the turtle, and a chest for the
-- products and the empty buckets below it. The turtle needs no fuel.
--
-- The pool is latex for boards and cables, polyethylene for HV cable, creosote
-- for wood and photoresist for wafers.
local odd = require("odd")

local LATEX = "odd:latex"
local POOLS = {
  boards = { input = "gtceu:wood_plate", pool = LATEX, product = "gtceu:resin_circuit_board" },
  tin = { input = "gtceu:tin_single_wire", pool = LATEX, product = "gtceu:tin_single_cable" },
  copper = { input = "gtceu:copper_single_wire", pool = LATEX, product = "gtceu:copper_single_cable" },
  red_alloy = { input = "gtceu:red_alloy_single_wire", pool = LATEX, product = "gtceu:red_alloy_single_cable" },
  gold = { input = "gtceu:gold_single_wire", pool = "odd:polyethylene", product = "gtceu:gold_single_cable",
    seconds = 2, per_dip = 8 },
  wood = { input = "minecraft:.*_planks", pool = "gtceu:creosote", product = "gtceu:treated_wood_planks",
    seconds = 3 },
  wafers = { input = "gtceu:silicon_wafer", pool = "odd:photoresist", product = "odd:resist_wafer", seconds = 3 },
}
local EMPTY = "minecraft:bucket"
local PER_DIP = 8

local kind, items = ...
items = tonumber(items)
local recipe = POOLS[kind]
if not recipe then
  print("Usage: dip <boards|tin|copper|red_alloy|gold|wood|wafers> [items]")
  return
end
local bucket = recipe.pool .. "_bucket"

local function full()
  local there, block = turtle.inspect()
  return there and block.name == recipe.pool
end

local function fill()
  if full() then return true end
  odd.need("top", bucket, 1)
  odd.select(bucket)
  turtle.place()
  return full()
end

local done = 0
while not items or done < items do
  odd.wait("Cannot fill the pool", fill, 2)
  if odd.count(recipe.input) == 0 then
    odd.wait("Waiting for " .. recipe.input, function()
    odd.take("top", recipe.input, recipe.per_dip or PER_DIP)
      return odd.count(recipe.input) > 0
    end)
  end
  local count = math.min(recipe.per_dip or PER_DIP, odd.count(recipe.input))
  odd.select(recipe.input)
  turtle.drop(count)
  -- One item soaks at a time. The pool can run dry before the last one.
  for _ = 1, (recipe.seconds or 2) * count + 1 do
    if full() then sleep(1) end
  end
  while turtle.suck() do end
  local made = odd.count(recipe.product)
  if made > 0 then
    odd.put("bottom", recipe.product)
    odd.put("bottom", EMPTY)
    done = done + made
    print("Dipped " .. done .. " " .. recipe.product .. ".")
  end
end
