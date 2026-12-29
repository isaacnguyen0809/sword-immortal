#!/bin/bash
# Adds the "Sword Immortal" layout to the Herdr app, or brings it up to date.
# It never replaces a mod, key or theme choice of yours, and it doesn't switch the layout you are in.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
home=${HERDR_APP_HOME:-$HOME/.config/herdr-app}
stop() { echo "$1" >&2; exit 1; }

[ "$(uname)" = Darwin ] || stop "This layout runs on macOS only."
[ -d "$home/layouts" ] || stop "No Herdr app found. Get it from herdr.dev, open it once, then run this again."

# The same order in which the mod itself looks for Python. Without Apple's tools /usr/bin/python3 only opens a dialog.
python=
for p in /opt/homebrew/bin/python3 /usr/local/bin/python3; do [ -x "$p" ] && python=$p && break; done
if [ -z "$python" ]; then
  xcode-select -p >/dev/null 2>&1 || stop "Apple's command line tools are missing. Run: xcode-select --install, then run this again."
  python=/usr/bin/python3
fi

if [ ! -e "$home/mods/sword-immortal/.sword-immortal" ] && { [ -e "$home/mods/sword-immortal" ] || [ -e "$home/layouts/sword-immortal.json" ]; }; then
  stop "Your Herdr already has another mod or layout called sword-immortal, so nothing was changed."
fi

mkdir -p "$home/mods" "$home/themes"
rsync -a --delete --exclude gpui-kit.d.ts --exclude jsconfig.json --exclude __pycache__ "$here/mods/sword-immortal/" "$home/mods/sword-immortal/"
cp "$here"/themes/sword-immortal-*.json "$home/themes/"
cp "$here/layouts/sword-immortal.png" "$home/layouts/"

"$python" -I - "$here" "$home" <<'PY'
import json, os, shutil, sys
here, home = sys.argv[1:3]

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def save(path, data):
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(path + ".new", path)

path = os.path.join(home, "layouts", "sword-immortal.json")
layout = load(os.path.join(here, "layouts", "sword-immortal.json"))
if os.path.exists(path):
    layout["theme"] = load(path).get("theme", layout["theme"])  # Herdr's theme menu writes the choice there
save(path, layout)

path = os.path.join(home, "keys.json")
try:
    keys = load(path) if os.path.exists(path) else {}
    merged = {**keys, **{name: {**wanted, **keys.get(name, {})} for name, wanted in load(os.path.join(here, "keys-sword-immortal.json")).items()}}
    if merged != keys:
        if os.path.exists(path) and not os.path.exists(path + ".before-sword-immortal"):
            shutil.copy2(path, path + ".before-sword-immortal")
        save(path, merged)
except (ValueError, AttributeError):
    print("Your keys.json could not be read, so no shortcuts were added. Copy the layout:sword-immortal section of the keys-sword-immortal.json here into it.")
PY

app=$(command -v herdr-app || echo "$HOME/.local/bin/herdr-app") # Herdr puts it there on its first start
if [ -x "$app" ]; then
  HERDR_APP_HOME=$home "$app" check "$home/mods/sword-immortal" || stop "Herdr could not run the mod. Please open an issue with the lines above."
fi
echo "Done. Press shift-cmd-L in Herdr until Sword Immortal shows."
echo "Your own layout is still there: shift-cmd-L brings it back."
