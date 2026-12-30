#!/usr/bin/env bash
# Usage: fetch_firmware.sh <google-drive-url> <outdir>
# Extracts only the recovery image and scatter file. Nothing in the zip is run.
set -euo pipefail
url=$1 out=$2; mkdir -p "$out"; zip="$out/fw.zip"
case $url in
  *drive.google.com*) pip3 -q install gdown; gdown -q "$url" -O "$zip" ;;
  *) echo "Unsupported host"; exit 1 ;;
esac
sha256sum "$zip"; ls -l "$zip"
7z l -ba "$zip" | grep -iE 'recovery|scatter|vbmeta|dtbo|lk' || true
7z e -y -o"$out" "$zip" -r 'recovery*.img' '*scatter*.txt' >/dev/null
rm -f "$zip"; ls -l "$out"
