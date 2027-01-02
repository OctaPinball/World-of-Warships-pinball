#!/bin/sh
# Turn the m4_draw.py layer folders into .aseprite files: sh build_ase.sh <dst dir>
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
DST="$1"; mkdir -p "$DST"
ASE="/c/Program Files/Aseprite/Aseprite.exe"
PAL="E:/MPF/wows/wows-dev/World-of-Warships-pinball/art/palette/wows_dmd.gpl"
b() {  # name w h frames layers hidden
  "$ASE" -b --script-param dst="$DST/$1.aseprite" --script-param pal="$PAL" \
    --script-param dir="$HERE/layers/$1" --script-param w="$2" --script-param h="$3" \
    --script-param frames="$4" --script-param dur=40 --script-param layers="$5" \
    --script-param hidden="$6" --script "$HERE/ase_build.lua"
}
b m4_smoke_gen 128 32 4 "m4_gen,m4_gen_wheel,m4_gen_needle_1,m4_gen_needle_2,m4_gen_needle_3,m4_gen_needle_4,m4_gen_hiss_1,m4_gen_hiss_2" "m4_gen_needle_2,m4_gen_needle_3,m4_gen_needle_4,m4_gen_hiss_1,m4_gen_hiss_2"
b m4_puff 128 32 12 "m4_puff" ""
b m4_canisters 128 32 20 "m4_rack,m4_can_fill_1,m4_can_fill_2,m4_can_fill_3,m4_can_full_1,m4_can_full_2,m4_can_full_3" "m4_can_fill_1,m4_can_fill_2,m4_can_fill_3,m4_can_full_1,m4_can_full_2,m4_can_full_3"
b m4_smoke_screen 128 32 41 "ref_sea,m4_smoke_screen,m4_smoke_dark" "m4_smoke_dark"
b m4_destroyer 58 16 1 "m4_destroyer" ""
b m4_reticle 23 19 1 "m4_reticle,m4_reticle_open" "m4_reticle_open"
