-- Runs on the turtles of scripts/test-turtles.ps1. Each turtle runs the pack's own
-- programs and writes what they print to log.txt in its folder.
local JOBS = {
  -- frames runs until the test ends, because the test also restarts it halfway.
  [901] = { "frames" },
  [902] = { "diamonds 2" },
  [903] = { "runes fire 1", "runes air 1", "runes water 1", "runes earth 1" },
  [904] = { "latex 3" },
  [905] = { "certus 3" },
}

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

for _, job in ipairs(JOBS[os.getComputerID()]) do
  print("start " .. job)
  print((shell.run(job) and "end " or "failed ") .. job)
end
