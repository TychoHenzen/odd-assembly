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

-- A Match Field Proxy only learns its field from the item, so the turtle places it.
if turtle.getItemDetail(16) then
  turtle.select(16)
  print("placed the proxy: " .. tostring(turtle.placeUp()))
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

-- The test writes one job on each line.
for job in io.lines("/jobs.txt") do
  print("start " .. job)
  local ok
  if job == "boundary_guard" then ok = boundaryGuard() else ok = shell.run(job) end
  print((ok and "end " or "failed ") .. job)
end
