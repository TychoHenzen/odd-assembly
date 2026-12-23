-- What the Odd Assembly turtle programs share. Load it with require("odd").
-- An item is named by its ID or by a Lua pattern for the ID, such as "minecraft:.*_carpet".
local odd = {}

local SUCK = { front = turtle.suck, top = turtle.suckUp, bottom = turtle.suckDown }
local DROP = { front = turtle.drop, top = turtle.dropUp, bottom = turtle.dropDown }
local FUELS = { "minecraft:coal", "minecraft:charcoal", "gtceu:coke_gem" }

local function matches(name, wanted)
  return name == wanted or name:find("^" .. wanted .. "$") ~= nil
end

local function find(wanted)
  for slot = 1, 16 do
    local item = turtle.getItemDetail(slot)
    if item and matches(item.name, wanted) then return slot end
  end
end

-- How many of this item the turtle holds.
function odd.count(wanted)
  local count = 0
  for slot = 1, 16 do
    local item = turtle.getItemDetail(slot)
    if item and matches(item.name, wanted) then count = count + item.count end
  end
  return count
end

-- Selects a slot that holds this item. Returns false when the turtle has none.
function odd.select(wanted)
  local slot = find(wanted)
  return slot ~= nil and turtle.select(slot)
end

-- Calls try() until it returns something true. It says once what the turtle waits for.
function odd.wait(message, try, seconds)
  local said
  while true do
    local result, why = try()
    if result then return result end
    local line = message .. (why and " (" .. why .. ")" or "")
    if line ~= said then print(line) said = line end
    sleep(seconds or 5)
  end
end

-- Pulls items out of the inventory on this side until the turtle holds `amount` of them.
-- turtle.suck() always takes the first stack, so the chest moves the right one there.
function odd.take(side, wanted, amount)
  while odd.count(wanted) < amount do
    local chest = peripheral.wrap(side)
    if not chest or not chest.list then return false, "there is no chest" end
    local stacks, from, first, empty = chest.list(), nil, nil, nil
    for slot = 1, chest.size() do
      if stacks[slot] then
        first = first or slot
        if not from and matches(stacks[slot].name, wanted) then from = slot end
      else
        empty = empty or slot
      end
    end
    if not from then return false, "the chest is out of it" end
    if from ~= first then
      if first == 1 and (not empty or chest.pushItems(side, 1, 64, empty) == 0) then
        return false, "the chest needs an empty slot"
      end
      chest.pushItems(side, from, 64, 1)
    end
    turtle.select(1)
    if not SUCK[side](math.min(64, amount - odd.count(wanted))) then return false, "the turtle is full" end
  end
  return true
end

-- Like odd.take(), but waits until the chest has the items.
function odd.need(side, wanted, amount)
  odd.wait("Waiting for " .. amount .. " " .. wanted, function() return odd.take(side, wanted, amount) end)
end

-- Puts every stack of this item into the inventory on this side.
function odd.put(side, wanted)
  odd.wait("No room for " .. wanted, function()
    while odd.select(wanted) do
      if not DROP[side]() then return false end
    end
    return true
  end)
end

-- Burns coal, charcoal or coke from the turtle or from the chest until it can go `moves` far.
function odd.fuel(side, moves)
  odd.wait("Waiting for coal or charcoal", function()
    while turtle.getFuelLevel() ~= "unlimited" and turtle.getFuelLevel() < moves do
      local burnt = false
      for _, fuel in ipairs(FUELS) do
        if not burnt and (odd.count(fuel) > 0 or odd.take(side, fuel, 1)) then
          burnt = odd.select(fuel) and turtle.refuel(1)
        end
      end
      if not burnt then return false end
    end
    return true
  end)
end

return odd
