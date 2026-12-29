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

-- Quarto embeds inline SVG charts as long base64 images in the Markdown pages. Remove them:
-- the figures are in the chart text.
for _, dir in ipairs({"_site", "_site/projects"}) do
  for _, name in ipairs(pandoc.system.list_directory(dir)) do
    if name:match("%.llms%.md$") then
      local path = dir .. "/" .. name
      local file = assert(io.open(path))
      local page = file:read("a")
      file:close()
      page = page:gsub("!%[[^%]]*%]%(data:image/svg%+xml;base64,[^)]*%)%s*", "")
      file = assert(io.open(path, "w"))
      file:write(page)
      file:close()
    end
  end
end
