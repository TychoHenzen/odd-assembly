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
  local placed, reason = turtle.placeUp()
  print("placed the proxy: " .. tostring(placed) .. " " .. tostring(reason or ""))
end

-- The test writes one job on each line.
for job in io.lines("/jobs.txt") do
  print("start " .. job)
  print((shell.run(job) and "end " or "failed ") .. job)
end
