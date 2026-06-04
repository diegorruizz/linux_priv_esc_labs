#!/usr/bin/env bash

[ -d /var/www/html/uploads ] && [ -z "$(ls -A /var/www/html/uploads 2>/dev/null)" ] && echo "[+] Files cleaned" || echo "[-] An error occurred while cleaning"
