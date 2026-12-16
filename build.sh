#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
managed="${ManagedDllDir:-$PWD/libs}"
for lib in Assembly-CSharp ColossalManaged ICities UnityEngine; do
    if [[ ! -f "$managed/$lib.dll" ]]; then
        echo "缺少 $lib.dll，请检查 ManagedDllDir 所指的游戏程序集目录。" >&2
        exit 1
    fi
done
managed="$(cd "$managed" && pwd)"
python3 export_game.py
dotnet build game/Yanan109.csproj -c Release -p:ManagedDllDir="$managed"
dotnet run --project tests/Smoke -c Release -- "$managed" game/bin/Release/net35/Yanan109.dll
python3 - <<'PY'
import pathlib,zipfile
pathlib.Path('dist').mkdir(exist_ok=True)
with zipfile.ZipFile('dist/Yanan109.zip','w',zipfile.ZIP_DEFLATED) as package:
    package.write('game/bin/Release/net35/Yanan109.dll','Yanan109/Yanan109.dll')
    package.write('game/README.md','Yanan109/README.md')
PY
python3 -m unittest discover -s tests -v
