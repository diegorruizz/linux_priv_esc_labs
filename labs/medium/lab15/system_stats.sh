#!/usr/bin/env bash

./folder/get_stats.sh
stats_output=$(cat /opt/folder2/folder/stats.txt)

cpu=$(echo "$stats_output" | awk "{print \$1}")
proc=$(echo "$stats_output" | awk "{print \$2}")
disk=$(echo "$stats_output" | awk "{print \$3}")

echo "===== SYSTEM STATISTICS ====="
echo "CPU Load (1 min): $cpu"
echo "Active Processes: $proc"
echo "Disk Usage on /: $disk"
