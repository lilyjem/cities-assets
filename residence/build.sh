#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
managed="$(cd "${ManagedDllDir:-$PWD/libs}" && pwd)"
python3 residence/textures.py
"${BLENDER:-blender}" -b --factory-startup --python-exit-code 1 -P residence/build.py
python3 residence/atlas.py
dotnet run --project assets/Pack.csproj -c Release -p:ManagedDllDir="$managed" -- "$managed" LJ1600
python3 -m unittest discover -s tests -p test_residence.py -v
