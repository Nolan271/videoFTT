#!/usr/bin/env bash
DIR="D:\\Users\\muzhi\\Desktop\\FTTVidio\\LouiePriceAction"
cd "$DIR" || exit 1

# Extract IDs from complete videos (.webm and .mkv files)
COMPLETE_IDS=$(for f in *.webm *.mkv 2>/dev/null; do
  # Format: YYYYMMDD_VIDEOID_title.ext or YYYYMMDD - title - VIDEOID.ext
  if [[ "$f" =~ _([A-Za-z0-9_-]{11})_ ]]; then
    echo "${BASH_REMATCH[1]}"
  elif [[ "$f" =~ -\ ([A-Za-z0-9_-]{11})\. ]]; then
    echo "${BASH_REMATCH[1]}"
  fi
done | sort -u)

echo "Complete video IDs: $(echo "$COMPLETE_IDS" | grep -c .)"

# Rebuild archive.txt with only complete videos
TMP=$(mktemp)
for id in $COMPLETE_IDS; do
  grep "youtube $id$" archive.txt 2>/dev/null >> "$TMP"
done
sort -u "$TMP" > archive.txt
rm -f "$TMP"

echo "New archive: $(wc -l < archive.txt) entries"
echo "Complete videos: $(ls *.webm *.mkv 2>/dev/null | wc -l)"
echo "Size: $(du -sh . | cut -f1)"
