#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
managed="${ManagedDllDir:-$PWD/libs}"
for lib in Assembly-CSharp ColossalManaged ICities UnityEngine; do
    if [[ ! -f "$managed/$lib.dll" ]]; then
        echo "缺少 $lib.dll，请指定 ManagedDllDir。" >&2
        exit 1
    fi
done
managed="$(cd "$managed" && pwd)"
python3 export_game.py
dotnet run --project assets/Pack.csproj -c Release -p:ManagedDllDir="$managed" -- "$managed"
CHECK_CRP=1 python3 -m unittest discover -s tests -v
