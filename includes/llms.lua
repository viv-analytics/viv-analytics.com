-- Replaces Quarto's automatic llms.txt with the curated one.
-- Fails the build if the curated file links to a page that does not exist.
local source = assert(io.open("includes/llms.txt"))
local text = source:read("a")
source:close()
for path in text:gmatch("https://viv%-analytics%.com/([^)%s]+)") do
  assert(io.open("_site/" .. path)):close()
end
local target = assert(io.open("_site/llms.txt", "w"))
target:write(text)
target:close()
