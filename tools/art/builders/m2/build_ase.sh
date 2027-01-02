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
# night only (2026-12-28 evening): per-wave light variants of the planes, 4 night skies / seas
want() { [ -z "$ONLY" ] || echo " $ONLY " | grep -q " $1 "; }
ONLY="$*"
want m2_torpedo_bomber && b m2_torpedo_bomber 16 16 4 "m2_torpedo_bomber,m2_torpedo_bomber_dusk,m2_torpedo_bomber_lit" "m2_torpedo_bomber_dusk,m2_torpedo_bomber_lit"
want m2_dive_bomber && b m2_dive_bomber 16 16 4 "m2_dive_bomber,m2_dive_bomber_moon,m2_dive_bomber_lit" "m2_dive_bomber_moon,m2_dive_bomber_lit"
want m2_heavy_bomber && b m2_heavy_bomber 20 20 4 "m2_heavy_bomber,m2_heavy_bomber_glow,m2_heavy_bomber_lit" "m2_heavy_bomber_glow,m2_heavy_bomber_lit"
want m2_skies && b m2_skies 128 32 1 "m2_sky_dusk,m2_sky_moon,m2_sky_night,m2_sky_fire" "m2_sky_moon,m2_sky_night,m2_sky_fire"
want m2_sea && b m2_sea 128 32 1 "m2_sea_dusk,m2_sea_moon,m2_sea_night,m2_sea_fire" "m2_sea_moon,m2_sea_night,m2_sea_fire"
want m2_ship && b m2_ship 128 32 1 "m2_ship" ""
want m2_flak && b m2_flak 13 9 16 "m2_flak" ""
want m2_gunner && b m2_gunner 128 32 20 "m2_gun_barrels_high,m2_gun_barrels_mid,m2_gun_barrels_low,m2_gun_fx,m2_gunner" "m2_gun_barrels_mid,m2_gun_barrels_low"
want m2_final_beams && b m2_final_beams 128 32 12 "m2_final_beams" ""
exit 0
