#!/usr/bin/env bash
# Usage: fetch_firmware.sh <mediafire-or-drive-url> <outdir>
# Extracts only the recovery image and scatter file. Nothing in the zip is run.
set -euo pipefail
url=$1 out=$2; mkdir -p "$out"; zip="$out/fw.zip"
case $url in
  *mediafire.com*)
    page=$(curl -fsSL -A 'Mozilla/5.0' "$url")
    link=$(grep -oE 'https://download[0-9]+\.mediafire\.com/[^"'"'"' ]+' <<<"$page" | head -1 || true)
    [ -n "$link" ] || link=$(grep -oE 'data-scrambled-url="[^"]+' <<<"$page" | cut -d'"' -f2 | base64 -d || true)
    [[ $link == https://download*.mediafire.com/* ]] || { echo "No download link on the page"; exit 1; }
    curl -fSL --retry 3 -sS -o "$zip" "$link" ;;
  *drive.google.com*) pip3 -q install gdown; gdown -q --fuzzy "$url" -O "$zip" ;;
  *) echo "Unsupported host"; exit 1 ;;
esac
sha256sum "$zip"; ls -l "$zip"
7z l -ba "$zip" | grep -iE 'recovery|scatter|vbmeta|dtbo|lk' || true
7z e -y -o"$out" "$zip" -r 'recovery*.img' '*scatter*.txt' >/dev/null
rm -f "$zip"; ls -l "$out"
