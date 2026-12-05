#!/bin/zsh
# Installs the AvocadoLoader Remote Script into Live's User Library and the device catalog the apps read.
# Live picks up a new Remote Script on its next launch.
set -euo pipefail
root=${0:A:h}
catalog="$root/catalog/m4l-devices.json"
library=$(python3 -c 'import json,os,sys; print(os.path.expanduser(json.load(open(sys.argv[1]))["libraryRoot"]))' "$catalog")
support=~/Library/"Application Support/Avocado"

[[ -d "$library/Presets" ]] || { echo "User Library not found at $library" >&2; exit 1; }
mkdir -p "$library/Remote Scripts" "$support"
rsync -a --delete --exclude __pycache__ "$root/RemoteScript/AvocadoLoader/" "$library/Remote Scripts/AvocadoLoader/"
cp "$catalog" "$support/m4l-devices.json"

missing=$(python3 -c 'import json,os,sys
c = json.load(open(sys.argv[1])); base = sys.argv[2]
print("\n".join(d["path"] for d in c["devices"] if not os.path.isfile(os.path.join(base, d["path"]))))' "$catalog" "$library")
[[ -z "$missing" ]] || { echo "catalog devices not in the User Library:"; echo "$missing"; }
echo "installed: $library/Remote Scripts/AvocadoLoader and $support/m4l-devices.json"
