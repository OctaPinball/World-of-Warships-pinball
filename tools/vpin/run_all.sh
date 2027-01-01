#!/bin/sh
# Runs each scenario in its own fresh game: launch -> run -> report -> stop.
# Usage (Git Bash, from the project folder): sh tools/vpin/run_all.sh [scenario names...]
PY=/e/MPF/wows/venv/mpf/Scripts/python.exe
V="$PY tools/vpin/vpin.py"
names="${*:-status_report mode_7 mode_9 mode_8 mode_6 mode_4 mode_5 mode_1 mode_3 mode_2 mode_2_aa aircraft_carrier dmg_con hc hc_no_hold commander container_more_time port_hole port_hole_mode_4 bomb capture battle hc_fx}"
stamp=$(date +%H%M%S)
for n in $names; do
  echo "################ $n"
  $V launch --name "${stamp}_$n" || { echo "launch failed"; continue; }
  $V run "tools/vpin/scenarios/$n.py" 2>&1 | tail -40
  $V report
  $V stop
  sleep 3
done
