#!/usr/bin/env bash

echo -e "[*] System Users and Groups Information\n"

echo "[*] Users in the system:"
sed "" /etc/passwd

echo -e "\n\n[*] Groups in the system:"
sed "" /etc/group

echo -e "\n[*] Enumeration complete."
