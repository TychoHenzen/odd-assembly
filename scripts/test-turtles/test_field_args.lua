local path = arg[1] or "kubejs/data/computercraft/lua/rom/programs/turtle/field.lua"

package.preload.odd = function()
  return {
    fuel = function() error("field loop started", 0) end,
  }
end
package.preload.odd_fields = function()
  return {
    sample = {
      catalyst = "test:catalyst",
      product = "test:product",
      layers = { { "." } },
      blocks = {},
    },
  }
end

fs = { exists = function() return false end }
turtle = {
  inspectUp = function() return true, { name = "compactcrafting:match_proxy" } end,
}

local program = assert(loadfile(path))

for _, count in ipairs({ "two", "0", "-1", "1.5" }) do
  local ok, message = pcall(program, "sample", count)
  assert(not ok, "field accepted an invalid count: " .. count)
  assert(message == "Field count must be a positive integer.", message)
end

local ok, message = pcall(program, "sample", "2")
assert(not ok and message == "field loop started", message)

ok, message = pcall(program, "sample")
assert(not ok and message == "field loop started", message)

print("PASS field batch argument validation")
