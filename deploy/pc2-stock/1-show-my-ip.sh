#!/usr/bin/env bash
# Works alone: this file can be sent without the rest of the folder.
printf '\n  Address of this PC:\n\n'
ip -4 route get 1.1.1.1 | sed -nE 's/.* dev ([^ ]+).* src ([^ ]+).*/     \2   (\1)/p'
echo
