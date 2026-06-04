#!/usr/bin/env bash

cpu_load=$(awk "{print \$1}" /proc/loadavg)
proc_count=$(ps aux --no-heading | wc -l)
disk_used=$(df -h / | awk "NR==2 {print \$5}")

echo "$cpu_load $proc_count $disk_used" > /opt/folder2/folder/stats.txt
