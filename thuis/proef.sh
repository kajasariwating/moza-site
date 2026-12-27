#!/bin/sh
# Snelle proef: bouw thuis.js en zet hem op de tak proef-thuis. Met ?proef=1 laadt de voorpagina die versie meteen.
set -e
cd "$(dirname "$0")/.."
python3 thuis/bouw.py --uit /tmp/proef-thuis >/dev/null
B=$(git hash-object -w /tmp/proef-thuis/thuis.js)
T=$(printf '100644 blob %s\tthuis.js\n' "$B" | git mktree)
P=$(git ls-remote origin refs/heads/proef-thuis | cut -f1)
C=$(git commit-tree $T ${P:+-p $P} -m "proef van $(git rev-parse --short HEAD)")
git push -q origin $C:refs/heads/proef-thuis -f && echo $C
