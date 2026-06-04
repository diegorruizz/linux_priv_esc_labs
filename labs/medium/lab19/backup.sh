#!/usr/bin/env bash

INPUT="/opt/folder2/folder/file_list.txt"
OUTPUT_DIR="/tmp/backup"

mkdir -p "$OUTPUT_DIR"

while read file; do
    [ -z "$file" ] && continue

    if [ -f "$file" ]; then
        cat "$file" > "$OUTPUT_DIR/$(basename "$file")"
    fi

done < "$INPUT"
