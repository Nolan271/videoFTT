#!/usr/bin/env bash
# Auto-restarting download loop for LouiePriceAction
# Stops when all 172 videos are downloaded

DIR="D:\\Users\\muzhi\\Desktop\\FTTVidio\\LouiePriceAction"
COOKIES="D:\\Users\\muzhi\\Downloads\\cookies.txt"
TARGET=172

while true; do
  COUNT=$(wc -l < "$DIR/archive.txt" 2>/dev/null || echo 0)
  echo "[$(date '+%H:%M:%S')] archive.txt: $COUNT / $TARGET videos"

  if [ "$COUNT" -ge "$TARGET" ]; then
    echo "[$(date '+%H:%M:%S')] ALL DONE! $COUNT videos downloaded."
    break
  fi

  echo "[$(date '+%H:%M:%S')] Starting yt-dlp..."
  python -m yt_dlp \
    --js-runtimes node \
    -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
    -o "$DIR/%(upload_date>%Y%m%d)s_%(id)s_%(title).80s.%(ext)s" \
    --restrict-filenames \
    --write-auto-sub --sub-lang "en,zh-Hans" \
    --write-thumbnail --write-info-json \
    --download-archive "$DIR/archive.txt" \
    --sleep-requests 1 --sleep-interval 3 --max-sleep-interval 8 \
    --concurrent-fragments 5 \
    --no-part --no-continue \
    --abort-on-unavailable-fragment \
    --max-downloads 5 \
    "https://www.youtube.com/@LouiePriceAction" 2>&1

  echo "[$(date '+%H:%M:%S')] yt-dlp exited. Restarting in 5s..."
  sleep 5
done
