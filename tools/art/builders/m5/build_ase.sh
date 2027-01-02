#!/bin/sh
# Turn the m5_draw.py layer folders into .aseprite files: sh build_ase.sh <dst dir>
set -e
# only some files: sh build_ase.sh <dst dir> m5_sea ...
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
DST="$1"; mkdir -p "$DST"; shift; ONLY="$*"
ASE="/c/Program Files/Aseprite/Aseprite.exe"
PAL="E:/MPF/wows/wows-dev/World-of-Warships-pinball/art/palette/wows_dmd.gpl"
b() {  # name w h frames layers hidden
  if [ -n "$ONLY" ]; then case " $ONLY " in *" $1 "*) ;; *) return 0;; esac; fi
  "$ASE" -b --script-param dst="$DST/$1.aseprite" --script-param pal="$PAL" \
    --script-param dir="$HERE/layers/$1" --script-param w="$2" --script-param h="$3" \
    --script-param frames="$4" --script-param dur=40 --script-param layers="$5" \
    --script-param hidden="$6" --script "$HERE/ase_build.lua"
}
b m5_telegraph 128 32 32 "m5_tg_face,m5_tg_win_slow,m5_tg_win_half,m5_tg_win_full,m5_tg_win_flank,m5_tg_pointer,m5_tg_hub,m5_tg_bell,m5_tg_ring" "m5_tg_win_slow,m5_tg_win_half,m5_tg_win_full,m5_tg_win_flank,m5_tg_ring"
b m5_engine 128 32 4 "m5_engine,m5_engine_steam" "m5_engine_steam"
b m5_ship_fx 128 16 3 "m5_wake,ref_ship,m5_bow_wave" ""
b m5_sea 128 32 1 "m5_sea" ""
