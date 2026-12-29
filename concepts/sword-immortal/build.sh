#!/bin/bash
# Draws the art and writes the Sword Immortal mod, layout, themes, keys and installer from Kite Herder.
# usage: ./build.sh [python with numpy, pillow and scipy]   (Google Chrome draws the small vector parts)
set -euo pipefail
cd "$(dirname "$0")"; python=${1:-python3}; repo=$(cd ../.. && pwd); art=${ART:-$repo/mods/sword-immortal/art}
mkdir -p "$art"; rsync -a "$repo/mods/kite-herder/art/" "$art/"
for step in mod_art kiem_art sang may; do "$python" "$step.py" "$art"; done
"$python" tao.py "$repo"
