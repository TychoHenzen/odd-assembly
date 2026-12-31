-- Runs on the turtles of scripts/test-turtles.ps1. Each turtle runs the pack's own
-- programs and writes what they print to log.txt in its folder.
local function write(...)
  local file = fs.open("/log.txt", "a")
  file.writeLine(table.concat({ ... }, " "))
  file.close()
end
local show, showError = print, printError
_G.print = function(...) write(...) return show(...) end
_G.printError = function(...) write("ERROR", ...) return showError(...) end

-- A previously saved turtle can start during the next boot. Wait until the test
-- host sees the new fixture's actual build marker and explicitly releases us.
while not fs.exists("/fixture.ready") do sleep(0.25) end

-- A Match Field Proxy only learns its field from the item, so the turtle places it.
if turtle.getItemDetail(16) then
  turtle.select(16)
  local placed, reason = turtle.placeUp()
  print("placed the proxy: " .. tostring(placed) .. " " .. tostring(reason or ""))
end

-- Probe an air target across the staged chunk edge, then an identical target inside.
local function boundaryGuard()
  turtle.select(1)
  if turtle.detect() then return false end
  local outside, reason = turtle.place()
  print("outside place: " .. tostring(outside) .. " " .. tostring(reason))
  if outside or turtle.detect() then return false end
  turtle.turnRight()
  if turtle.detect() then return false end
  local inside = turtle.place()
  print("inside place: " .. tostring(inside))
  return inside and turtle.detect()
end

-- Exercise the actual field ROM program before the two valid EV batches.
local function checkFieldCounts()
  local field = assert(loadfile(shell.resolveProgram("field"), "t", _ENV))
  local fuel = turtle.getFuelLevel()
  for _, count in ipairs({ "two", "0", "-1", "1.5" }) do
    local ok, message = pcall(field, "ev_motor_core", count)
    if ok or message ~= "Field count must be a positive integer." then
      printError("Unexpected field argument result: " .. tostring(message))
      return false
    end
  end
  if turtle.getFuelLevel() ~= fuel or fs.exists("/field.state") then return false end
  print("PASS field batch argument validation")
  return true
end

-- The test writes one job on each line.
for job in io.lines("/jobs.txt") do
  print("start " .. job)
  local ok
  if job == "boundary_guard" then
    ok = boundaryGuard()
  elseif job == "field ev_motor_core 2" then
    ok = checkFieldCounts() and shell.run(job)
  else
    ok = shell.run(job)
  end
  print((ok and "end " or "failed ") .. job)
end
