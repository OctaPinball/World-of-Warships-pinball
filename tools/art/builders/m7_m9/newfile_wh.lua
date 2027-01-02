-- Create a new 128x32 RGB sprite with the project palette and one layer per PNG (bottom first).
-- params: dst, pal, dir, prefix, layers="a,b,c"
local spr = Sprite(tonumber(app.params["w"] or 128), tonumber(app.params["h"] or 32), ColorMode.RGB)
spr:setPalette(Palette{ fromFile = app.params["pal"] })
local first = true
for name in string.gmatch(app.params["layers"], "[^,]+") do
  local layer
  if first then layer = spr.layers[1]; first = false else layer = spr:newLayer() end
  layer.name = name
  local img = Image{ fromFile = app.params["dir"] .. "/" .. app.params["prefix"] .. name .. ".png" }
  local conv = Image(spr.width, spr.height, spr.colorMode)
  conv:drawImage(img, Point(0, 0))
  spr:newCel(layer, 1, conv, Point(0, 0))
end
spr.frames[1].duration = 0.1
spr:saveAs(app.params["dst"])
for i, l in ipairs(spr.layers) do print(i, l.name) end
print("palette", #spr.palettes[1])
spr:close()
