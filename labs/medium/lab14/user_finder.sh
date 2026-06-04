#!/usr/bin/env bash

read -p "Insert a system username: " username

echo -e "\nFinding information about $username:\n"
eval "id $username"
