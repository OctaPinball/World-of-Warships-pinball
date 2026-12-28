-- Recolour an Aseprite file to the panel-safe palette (2026-12-28). Called by recolour_art.py:
--   Aseprite.exe -b <file> --script-param map=<map.txt> --script-param pal=<wows_dmd.gpl>
--                --script recolour_art.lua
-- map.txt: one "r g b nr ng nb" line per old colour (from tools/art/panel_palette.py OLD_TO_NEW).
-- Every cel of every layer (hidden ones too) is recoloured, except layers whose own name or a
-- parent group's name starts with "ref" or "_" (references, the user's originals). Alpha is
-- kept. Then the file's palette is replaced with the new one and the file is saved.

local p = app.params
local spr = app.activeSprite
if spr == nil then
  print("ERROR no sprite")
  return
end
if spr.colorMode ~= ColorMode.RGB then
  print("SKIP (not RGB colour mode): " .. spr.filename)
  return
end

local map = {}
for line in io.lines(p.map) do
  local r, g, b, nr, ng, nb = line:match("(%d+) (%d+) (%d+) (%d+) (%d+) (%d+)")
  if r then
    map[(tonumber(r) << 16) | (tonumber(g) << 8) | tonumber(b)] =
      { tonumber(nr), tonumber(ng), tonumber(nb) }
  end
end

-- true if this layer or one of its parent groups is a reference / helper layer
-- (a top-level layer's parent is the Sprite, which has no name: pcall stops the walk there)
local function skipped(layer)
  local l = layer
  while l ~= nil do
    local ok, name = pcall(function() return l.name end)
    if not ok or name == nil then
      return false
    end
    if name:sub(1, 3) == "ref" or name:sub(1, 1) == "_" then
      return true
    end
    l = l.parent
  end
  return false
end

local pc = app.pixelColor
local changed = 0
app.transaction(function()
  for _, cel in ipairs(spr.cels) do
    if not skipped(cel.layer) then
      local img = cel.image:clone()
      local n = 0
      for it in img:pixels() do
        local v = it()
        local a = pc.rgbaA(v)
        if a > 0 then
          local m = map[(pc.rgbaR(v) << 16) | (pc.rgbaG(v) << 8) | pc.rgbaB(v)]
          if m then
            it(pc.rgba(m[1], m[2], m[3], a))
            n = n + 1
          end
        end
      end
      if n > 0 then
        cel.image = img
        changed = changed + n
      end
    end
  end
  spr:setPalette(Palette { fromFile = p.pal })
end)
spr:saveAs(spr.filename)
print("recoloured " .. changed .. " px: " .. spr.filename)
