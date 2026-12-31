-- field <name> [fields]: builds and runs a miniaturization field.
--
-- Type "field" alone for the names of all fields. Put the turtle above the middle of the
-- field with one empty block between them:
--
--   Match Field Proxy     linked to a projector of this field
--   turtle                a chest in front with supplies, a chest behind for the products
--   (empty)
--   field                 solid ground below it
--
-- The supply chest needs the blocks of the field, its catalyst and coal. "field <name> list"
-- prints how many of each. The program runs until you stop it, or until it has run the
-- number of fields you ask for. It writes down where it is, so it goes on after the chunk
-- was unloaded.
local odd = require("odd")
local fields = require("odd_fields")

local name, limit = ...
local field = fields[name]
if not field then
  print("Usage: field <name> [fields|list]")
  local names = {}
  for known in pairs(fields) do names[#names + 1] = known end
  table.sort(names)
  print(table.concat(names, ", "))
  return
end

local CATALYST, PRODUCT = field.catalyst, field.product
local SIZE = #field.layers[1]
local CENTER = math.floor(SIZE / 2)
local PROXY = "compactcrafting:match_proxy"
local STATE = "/field.state"
-- Leave enough fuel for a full 5x5x5 placement, catalyst, and collection pass.
local MOVES = 300

-- Walk each layer in a row snake, so every cell is reached by one step.
local CELLS = {}
for z = -CENTER, CENTER do
  for index = 0, SIZE - 1 do
    local x = z % 2 == 0 and index - CENTER or CENTER - index
    CELLS[#CELLS + 1] = { x, z }
  end
end

-- What stands in a cell, or nil when it stays empty.
local function blockAt(layer, cell)
  local mark = field.layers[layer][cell[2] + CENTER + 1]:sub(cell[1] + CENTER + 1, cell[1] + CENTER + 1)
  return field.blocks[mark]
end

-- How many of each block one field takes.
local needs = {}
for layer = 1, SIZE do
  for _, cell in ipairs(CELLS) do
    local block = blockAt(layer, cell)
    if block then needs[block] = (needs[block] or 0) + 1 end
  end
end
if limit == "list" then
  for block, amount in pairs(needs) do print(amount .. " " .. block) end
  print("1 " .. CATALYST .. " to throw in")
  return
end

-- Where the turtle is, counted from its place at the start. It starts facing z+, and
-- facing 1 is x+. step is "supply", a layer number, "throw" or "collect".
local state = { name = name, x = 0, y = 0, z = 0, facing = 0, step = "supply" }

local function save()
  state.fuel = turtle.getFuelLevel()
  local file = fs.open(STATE, "w")
  file.write(textutils.serialize(state))
  file.close()
end

local function load()
  if not fs.exists(STATE) then return end
  local file = fs.open(STATE, "r")
  local saved = textutils.unserialize(file.readAll())
  file.close()
  if not saved then return end
  state = saved
  -- The file names a move before the turtle makes it. A move costs fuel, so the fuel
  -- shows whether the turtle still made it.
  if state.next and turtle.getFuelLevel() ~= state.fuel then
    state.x, state.y, state.z = state.next[1], state.next[2], state.next[3]
  end
  state.next = nil
end

local function setStep(step)
  state.step = step
  save()
end

local function move(walk, x, y, z)
  state.next = { x, y, z }
  save()
  odd.wait("Something is in the way", walk, 1)
  state.x, state.y, state.z, state.next = x, y, z, nil
end

local function face(facing)
  while state.facing ~= facing do
    local left = (state.facing - facing) % 4 == 1
    state.facing = (state.facing + (left and 3 or 1)) % 4
    save()
    if left then turtle.turnLeft() else turtle.turnRight() end
  end
end

local function goAcross(x, z)
  while state.x ~= x do
    local step = state.x < x and 1 or -1
    face(step == 1 and 1 or 3)
    move(turtle.forward, state.x + step, state.y, state.z)
  end
  while state.z ~= z do
    local step = state.z < z and 1 or -1
    face(step == 1 and 0 or 2)
    move(turtle.forward, state.x, state.y, state.z + step)
  end
end

-- Goes up or down in the middle column, which is free above the layer that is being built.
local function goTo(y)
  if state.y ~= y then goAcross(0, 0) end
  while state.y < y do move(turtle.up, state.x, state.y + 1, state.z) end
  while state.y > y do move(turtle.down, state.x, state.y - 1, state.z) end
end

local function goHome()
  goTo(0)
  face(0)
end

local function matched() return redstone.getInput("top") end

-- What stands below the turtle, or nil.
local function below()
  local there, block = turtle.inspectDown()
  return there and block.name or nil
end

local function supply()
  goHome()
  odd.fuel("front", MOVES)
  for block, amount in pairs(needs) do odd.need("front", block, amount) end
  odd.need("front", CATALYST, 1)
end

local function build(layer)
  goTo(layer - SIZE - 1)
  for _, cell in ipairs(CELLS) do
    local block = blockAt(layer, cell)
    goAcross(cell[1], cell[2])
    local there = below()
    if there and there ~= block then error("There is " .. there .. " in the field. Take it out.", 0) end
    if block and not there then
      if not odd.select(block) then error("I have no " .. block .. ". Give me some.", 0) end
      odd.wait("Cannot place " .. block, turtle.placeDown)
    end
  end
end

-- Throws the catalyst once the proxy says that the pattern is complete. The blocks vanish
-- when the field takes it.
local function throw()
  goHome()
  odd.wait("Waiting for the proxy's signal", matched, 1)
  -- The center can be air and the proxy stays powered while crafting. Throw once.
  if odd.count(CATALYST) == 0 then odd.need("front", CATALYST, 1) end
  goTo(-1)
  odd.select(CATALYST)
  odd.wait("Cannot throw " .. CATALYST, function() return turtle.dropDown(1) end)
end

-- Waits for the end of the craft and looks for the product on the ground.
local function collect()
  goHome()
  odd.wait("Shrinking", function() return not matched() end, 1)
  goTo(-SIZE)
  local before = odd.count(PRODUCT)
  for _ = 1, 2 do
    for _, cell in ipairs(CELLS) do
      if odd.count(PRODUCT) > before then break end
      goAcross(cell[1], cell[2])
      while turtle.suckDown() do end
    end
  end
  local made = odd.count(PRODUCT) - before
  goHome()
  face(2)
  odd.put("front", PRODUCT)
  face(0)
  return made
end

load()
if state.name ~= name then
  error("I stopped in the middle of the field " .. state.name .. ". Finish that one first, or delete " .. STATE, 0)
end
if state.x == 0 and state.y == 0 and state.z == 0 then
  local there, block = turtle.inspectUp()
  if not there or block.name ~= PROXY then error("Put a Match Field Proxy on top of me.", 0) end
end

if limit ~= nil then
  limit = tonumber(limit)
  if not limit or limit <= 0 or limit % 1 ~= 0 then error("Field count must be a positive integer.", 0) end
end
local done = 0
while not limit or done < limit do
  if state.step == "supply" then
    supply()
    setStep(1)
  elseif state.step == "throw" then
    throw()
    setStep("collect")
  elseif state.step == "collect" then
    local made = collect()
    done = done + 1
    print("Field " .. done .. " gave " .. made .. " " .. PRODUCT .. ".")
    setStep("supply")
  else
    build(state.step)
    setStep(state.step < SIZE and state.step + 1 or "throw")
  end
end
