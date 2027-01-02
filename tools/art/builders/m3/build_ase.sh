#!/bin/sh
# Turn the m3_draw.py layer folders into .aseprite files: sh build_ase.sh <dst dir>
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
DST="$1"; mkdir -p "$DST"
ASE="/c/Program Files/Aseprite/Aseprite.exe"
PAL="E:/MPF/wows/wows-dev/World-of-Warships-pinball/art/palette/wows_dmd.gpl"
b() {  # name w h frames layers hidden
  "$ASE" -b --script-param dst="$DST/$1.aseprite" --script-param pal="$PAL" \
    --script-param dir="$HERE/layers/$1" --script-param w="$2" --script-param h="$3" \
    --script-param frames="$4" --script-param dur=40 --script-param layers="$5" \
    --script-param hidden="$6" --script "$HERE/ase_build.lua" > /dev/null
  echo "$1"
}
b m3_bomber 32 10 1 "m3_bomber" ""
b m3_bomber_fall 36 32 9 "m3_bomber_fall" ""
b m3_bomber_rear 32 24 14 "m3_bomber_rear" ""
b m3_fighter 24 16 9 "m3_fighter" ""
b m3_fighter_far 16 12 9 "m3_fighter_far" ""
b m3_fighter_big 56 32 2 "m3_fighter_big,m3_fighter_big_prop,m3_fighter_big_climb" "m3_fighter_big_climb"
b m3_takeoff 128 32 8 "m3_cat_bg,m3_cat_trolley,m3_cat_puff,m3_cat_lamp_on,m3_cruiser,m3_cruiser_puff,m3_bomber_dots" "m3_cat_lamp_on,m3_cruiser,m3_cruiser_puff,m3_bomber_dots"
b m3_pilot 128 32 7 "m3_pilot_horizon,m3_pilot_canopy,m3_pilot,m3_pilot_down" "m3_pilot_down"
b m3_stick 128 32 4 "m3_stick" ""
b m3_goggles 128 32 11 "m3_goggles,m3_goggles_reflect" ""
b m3_sight 128 32 19 "m3_sight_horizon,m3_sight_frame" ""
b m3_sight_ring 128 32 4 "m3_sight_ring" ""
b m3_grip 128 32 3 "m3_grip,m3_grip_cover,m3_grip_glint" "m3_grip_glint"
b m3_thumb 128 32 10 "m3_thumb" ""
b m3_kill_fx 128 32 24 "m3_kill_fx" ""
b m3_kill_trail 128 32 24 "m3_kill_trail" ""
b m3_engine_fire 8 8 6 "m3_engine_fire" ""
