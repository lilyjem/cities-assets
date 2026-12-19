#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
managed="$(cd "${ManagedDllDir:-$PWD/libs}" && pwd)"
python3 office/textures.py
"${BLENDER:-blender}" -b --factory-startup --python-exit-code 1 -P office/build.py
python3 office/atlas.py
dotnet run --project assets/Pack.csproj -c Release -p:ManagedDllDir="$managed" -- "$managed" QJ2000
python3 -m unittest discover -s tests -p test_office.py -v
