#!/bin/bash
# Final 2560x1440 pictures, one at a time. Finished ones are skipped, so it can be started again after a power cut.
# ./final.sh            all shots       ./final.sh neon asylum     only these
cd "$(dirname "$0")"; declare -A N=([sodium]=80 [neon]=96 [skyline]=96 [asylum]=72 [hideout]=80 [valley]=72)
for s in ${@:-sodium skyline neon hideout asylum valley}; do
  out=../renders/$s.png; [ -s "$out" ] && { echo "$s: already done"; continue; }
  echo "$(date +%T) $s starts"; nice -n 15 ~/tools/bl -b -P shots.py -- $s ../renders/.$s.part.png 2560 1440 ${N[$s]} > ../build/render-$s.log 2>&1
  [ -s ../renders/.$s.part.png ] && mv ../renders/.$s.part.png "$out"; echo "$(date +%T) $s $(grep -E 'RENDERED|Error' ../build/render-$s.log | tail -1 | grep -oE '[0-9]+ s$|Error.*')"
done
