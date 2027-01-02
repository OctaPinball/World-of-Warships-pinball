#!/bin/sh
# Turn the m2_draw.py layer folders into .aseprite files: sh build_ase.sh <dst dir> [names...]
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
DST="$1"; shift; mkdir -p "$DST"
ASE="/c/Program Files/Aseprite/Aseprite.exe"
PAL="E:/MPF/wows/wows-dev/World-of-Warships-pinball/art/palette/wows_dmd.gpl"
b() {  # name w h frames layers hidden
  "$ASE" -b --script-param dst="$DST/$1.aseprite" --script-param pal="$PAL" \
    --script-param dir="$HERE/layers/$1" --script-param w="$2" --script-param h="$3" \
    --script-param frames="$4" --script-param dur=40 --script-param layers="$5" \
    --script-param hidden="$6" --script "$HERE/ase_build.lua" > /dev/null
  echo "$1"
}
b m2_torpedo_bomber 16 16 4 "m2_torpedo_bomber" ""
b m2_dive_bomber 16 16 4 "m2_dive_bomber" ""
b m2_heavy_bomber 20 20 4 "m2_heavy_bomber,m2_heavy_bomber_lit" "m2_heavy_bomber_lit"
b m2_skies 128 32 1 "m2_sky_dawn,m2_sky_day,m2_sky_dusk,m2_sky_night" "m2_sky_day,m2_sky_dusk,m2_sky_night"
b m2_sea 128 32 1 "m2_sea_dawn,m2_sea_day,m2_sea_dusk,m2_sea_night" "m2_sea_day,m2_sea_dusk,m2_sea_night"
b m2_ship 128 32 1 "m2_ship,m2_ship_night" "m2_ship_night"
b m2_flak 13 9 16 "m2_flak,m2_flak_night" "m2_flak_night"
b m2_gunner 128 32 20 "m2_gun_barrels_high,m2_gun_barrels_mid,m2_gun_barrels_low,m2_gun_fx,m2_gunner" "m2_gun_barrels_mid,m2_gun_barrels_low"
b m2_final_beams 128 32 12 "m2_final_beams" ""
