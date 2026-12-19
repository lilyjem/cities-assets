#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
managed="$(cd "${ManagedDllDir:-$PWD/libs}" && pwd)"
python3 factory/textures.py
"${BLENDER:-blender}" -b --factory-startup --python-exit-code 1 -P factory/build.py
python3 factory/atlas.py
dotnet run --project assets/Pack.csproj -c Release -p:ManagedDllDir="$managed" -- "$managed" QT1200
python3 -m unittest discover -s tests -p test_factory.py -v
