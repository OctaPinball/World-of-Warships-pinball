#!/bin/sh
# Turn the m1_draw.py layer folders into .aseprite files: sh build_ase.sh <dst dir> [file ...]
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
DST="$1"; mkdir -p "$DST"; shift; ONLY="$*"
ASE="/c/Program Files/Aseprite/Aseprite.exe"
PAL="E:/MPF/wows/wows-dev/World-of-Warships-pinball/art/palette/wows_dmd.gpl"
b() {  # name w h frames layers(bottom first) hidden
  if [ -n "$ONLY" ]; then case " $ONLY " in *" $1 "*) ;; *) return 0;; esac; fi
  "$ASE" -b --script-param dst="$DST/$1.aseprite" --script-param pal="$PAL" \
    --script-param dir="$HERE/layers/$1" --script-param w="$2" --script-param h="$3" \
    --script-param frames="$4" --script-param dur=40 --script-param layers="$5" \
    --script-param hidden="$6" --script "$HERE/ase_build.lua"
}
b m1_hull 128 32 1 "m1_hull_side" ""
b m1_fx 16 16 7 "m1_hole,m1_sparks,m1_shell" "m1_sparks,m1_shell"
b m1_blast 32 32 8 "m1_blast" ""
b m1_room 128 32 1 "m1_room,m1_wall,m1_wall_hole,m1_lamp_off,m1_lamp_red,m1_lamp_green,m1_patch,m1_carrier,m1_crew_stand,m1_crew_wave,m1_welder_idle,m1_welder,m1_hose_crew,m1_steam_main,m1_wheel_crew,m1_chief,m1_chief_wave,m1_lever_up,m1_lever_down" "m1_lamp_off,m1_lamp_green,m1_crew_stand,m1_crew_wave,m1_welder,m1_hose_crew,m1_steam_main,m1_wheel_crew,m1_chief,m1_chief_wave,m1_lever_up,m1_lever_down"
b m1_leak 128 32 12 "m1_puddle,m1_leak_jet,m1_leak_spurt,m1_weld_seam,m1_weld_sparks" "m1_leak_spurt"
b m1_fire 128 32 16 "m1_ceiling_smoke,m1_spray" ""
b m1_firefx 12 12 8 "m1_fire_die,m1_steam_puff" "m1_steam_puff"
b m1_turret 128 32 5 "m1_turret_smoke,m1_barrels_droop,m1_turret_side,m1_deck,m1_wrench_up,m1_wrench_down,m1_deck_crew,m1_deck_crew_wave,m1_mount_lamp_off,m1_mount_lamp_red,m1_mount_lamp_green" "m1_wrench_down,m1_deck_crew_wave,m1_mount_lamp_off,m1_mount_lamp_green"
b m1_engine 128 32 5 "m1_steam_jet,m1_valve_wheel" ""
b m1_engine_bg 128 32 4 "m1_engine_bg" ""
b m1_silhouette 128 32 12 "m1_sil_comp_1,m1_sil_comp_2,m1_sil_comp_3,m1_sil_comp_4,m1_sil_outline,m1_sil_sweep" "m1_sil_sweep"
b m1_cruiser 100 18 3 "m1_cruiser,m1_bow_wave" ""
b m1_smoke_bank 128 32 10 "m1_smoke_bank" ""
