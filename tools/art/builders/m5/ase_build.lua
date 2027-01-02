-- Build a (w x h, default 128x32) RGB .aseprite file with the project palette from PNG layers.
-- params: dst, pal, dir, layers="a,b,c" (bottom first), frames=N, dur=<ms per frame>,
--         hidden="x,y" (layers to hide)
-- A layer with files <dir>/<name>_f1.png .. _fN.png is animated; otherwise <dir>/<name>.png is
-- put on every frame (linked cels, so it stays one image and exports as one PNG).
local N = tonumber(app.params["frames"] or "1")
local spr = Sprite(tonumber(app.params["w"] or "128"), tonumber(app.params["h"] or "32"), ColorMode.RGB)
spr:setPalette(Palette{ fromFile = app.params["pal"] })
for i = 2, N do spr:newEmptyFrame() end
for i = 1, N do spr.frames[i].duration = tonumber(app.params["dur"] or "100") / 1000 end
local hidden = {}
for n in string.gmatch(app.params["hidden"] or "", "[^,]+") do hidden[n] = true end
local function load(path)
  local f = io.open(path, "rb")
  if not f then return nil end
  f:close()
  local img = Image{ fromFile = path }
  local conv = Image(spr.width, spr.height, spr.colorMode)
  conv:drawImage(img, Point(0, 0))
  return conv
end
local first = true
for name in string.gmatch(app.params["layers"], "[^,]+") do
  local layer
  if first then layer = spr.layers[1]; first = false else layer = spr:newLayer() end
  layer.name = name
  local dir = app.params["dir"]
  if load(dir .. "/" .. name .. "_f1.png") then
    for i = 1, N do
      local img = assert(load(dir .. "/" .. name .. "_f" .. i .. ".png"), "missing frame " .. i .. " of " .. name)
      spr:newCel(layer, i, img, Point(0, 0))
    end
  else
    local img = assert(load(dir .. "/" .. name .. ".png"), "missing " .. name)
    local cel = spr:newCel(layer, 1, img, Point(0, 0))
    for i = 2, N do spr:newCel(layer, i, img, Point(0, 0)) end
    if N > 1 then app.range.layers = { layer }; app.range.frames = spr.frames; app.command.LinkCels() end
  end
  if hidden[name] then layer.isVisible = false end
  if string.sub(name, 1, 3) == "ref" then layer.opacity = 128; layer.isEditable = false end
end
spr:saveAs(app.params["dst"])
for i, l in ipairs(spr.layers) do print(i, l.name, l.isVisible) end
print("frames", #spr.frames, "palette", #spr.palettes[1])
spr:close()
