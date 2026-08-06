#!/usr/bin/env python3
"""
Subtitle Fetching Pipeline for LouiePriceAction videos.

Uses youtube-transcript-api to fetch subtitles.
3-tier architecture:
  Tier 1: Fetch zh-Hans/zh subtitles via Transcript API
  Tier 2: Fetch en subtitles (if Chinese unavailable)
  Tier 3: Whisper transcription for videos with subtitles disabled

Usage:
  python fetch_subtitles.py                     # Process all missing
  python fetch_subtitles.py --dry-run           # Preview
  python fetch_subtitles.py --limit 5           # Test 5 videos
  python fetch_subtitles.py --video-id VID      # Single video
"""

import json
import re
import sys
import time
import random
from pathlib import Path
from datetime import timedelta

# Fix Windows encoding and buffering
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# Point to the ORIGINAL data directory where VTT files live
DATA_DIR = Path("C:/Users/nolan/Desktop/videoFTT/LouiePriceAction")

ZH_LANGUAGES = ["zh-Hans", "zh", "zh-CN", "zh-TW", "zh-Hant"]
EN_LANGUAGES = ["en", "en-US", "en-GB"]

MIN_DELAY = 1.0
MAX_DELAY = 4.0
RETRY_DELAY = 10.0
MAX_RETRIES = 3


def find_info_files(data_dir):
    files = sorted(data_dir.glob("*.info.json"))
    return [f for f in files if not f.stem.startswith("NA_")]


def extract_video_id(info_path):
    try:
        with open(info_path, encoding="utf-8") as f:
            data = json.load(f)
        vid = data.get("id", "")
        if vid and re.match(r"^[A-Za-z0-9_-]{11}$", vid):
            return vid
    except Exception:
        pass
    return None


def extract_url(info_path):
    try:
        with open(info_path, encoding="utf-8") as f:
            data = json.load(f)
        url = data.get("webpage_url", "")
        if url:
            return url
        vid = data.get("id", "")
        if vid:
            return f"https://www.youtube.com/watch?v={vid}"
    except Exception:
        pass
    return None


def extract_upload_date(info_path):
    try:
        with open(info_path, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("upload_date", "")
    except Exception:
        return ""


def extract_title(info_path):
    try:
        with open(info_path, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("title", "")
    except Exception:
        return ""


def has_subtitle_file(data_dir, lang):
    existing = set()
    for vtt_path in data_dir.glob(f"*.{lang}.vtt"):
        parts = vtt_path.stem.split("_")
        for p in parts:
            if re.match(r"^[A-Za-z0-9_-]{11}$", p) and p != lang:
                existing.add(p)
                break
    return existing


def scan_status(data_dir):
    info_files = find_info_files(data_dir)
    has_zh = has_subtitle_file(data_dir, "zh-Hans")
    has_en = has_subtitle_file(data_dir, "en")
    status = {}
    for info_path in info_files:
        vid = extract_video_id(info_path)
        if not vid:
            continue
        url = extract_url(info_path)
        status[vid] = {
            "info_json": info_path,
            "has_zh": vid in has_zh,
            "has_en": vid in has_en,
            "url": url or f"https://www.youtube.com/watch?v={vid}",
        }
    return status


def seconds_to_vtt_timestamp(seconds):
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def transcript_to_vtt(transcript_data):
    lines = ["WEBVTT", ""]
    for i, snippet in enumerate(transcript_data, 1):
        start = snippet["start"]
        duration = snippet.get("duration", 1.0)
        end = start + duration
        text = snippet["text"].strip()
        if not text:
            continue
        start_ts = seconds_to_vtt_timestamp(start)
        end_ts = seconds_to_vtt_timestamp(end)
        lines.append(str(i))
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines)


def build_vtt_filename(data_dir, info_path, lang):
    upload_date = extract_upload_date(info_path)
    vid = extract_video_id(info_path)
    title = extract_title(info_path)
    if not upload_date or not vid:
        return None
    safe_title = re.sub(r'[\\/:*?"<>|]', '', title)[:80]
    safe_title = safe_title.replace('\n', ' ').replace('\r', '')
    return data_dir / f"{upload_date}_{vid}_{safe_title}.{lang}.vtt"


def fetch_transcript_api(vid, languages):
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    try:
        transcript = api.fetch(vid, languages=languages)
        data = []
        for snippet in transcript:
            data.append({
                "text": snippet.text,
                "start": snippet.start,
                "duration": snippet.duration,
            })
        return (data, transcript.language_code)
    except Exception as e:
        error_name = type(e).__name__
        error_msg = str(e)
        if "disabled" in error_msg.lower() or "Disabled" in error_name:
            return (None, "DISABLED")
        if "NoTranscriptFound" in error_name:
            return (None, "NOT_FOUND")
        if "Unavailable" in error_name:
            return (None, "UNAVAILABLE")
        if "TooManyRequests" in error_name or "rate" in error_msg.lower():
            return (None, "RATE_LIMITED")
        if "Blocked" in error_name:
            return (None, "BLOCKED")
        return (None, f"ERROR: {error_name}")


def fetch_subtitle_for_video(vid, info_path, data_dir, tier=1):
    if tier == 1:
        lang_attempts = [(ZH_LANGUAGES, "zh-Hans"), (EN_LANGUAGES, "en")]
    else:
        lang_attempts = [(EN_LANGUAGES, "en")]

    for languages, output_lang in lang_attempts:
        transcript_data, result = fetch_transcript_api(vid, languages)
        if transcript_data is not None:
            vtt_content = transcript_to_vtt(transcript_data)
            vtt_path = build_vtt_filename(data_dir, info_path, output_lang)
            if vtt_path is None:
                return (False, output_lang, "Cannot build filename")
            with open(vtt_path, "w", encoding="utf-8") as f:
                f.write(vtt_content)
            return (True, output_lang, f"OK: {len(transcript_data)} lines")
        # DISABLED is permanent - no point trying other languages
        if result == "DISABLED":
            return (False, output_lang, "DISABLED")
        if result == "NOT_FOUND":
            continue  # Try next language
        if result == "UNAVAILABLE":
            return (False, output_lang, "UNAVAILABLE")
        # Transient errors - return for caller to retry
        return (False, output_lang, result)
    return (False, "none", "NOT_FOUND")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Fetch missing subtitles for LouiePriceAction videos")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR,
                        help="Directory containing info.json and .vtt files")
    parser.add_argument("--limit", type=int, default=0, help="Limit to N videos (0 = all)")
    parser.add_argument("--dry-run", action="store_true", help="Preview only")
    parser.add_argument("--tier", type=int, choices=[1, 2], default=1,
                        help="1=zh-Hans, 2=en fallback")
    parser.add_argument("--video-id", type=str, help="Process a single video by ID")
    parser.add_argument("--year-from", type=int, default=0,
                        help="Only process videos from this year onwards (e.g. 2025)")
    parser.add_argument("--min-delay", type=float, default=MIN_DELAY)
    parser.add_argument("--max-delay", type=float, default=MAX_DELAY)
    args = parser.parse_args()

    data_dir = args.data_dir
    if not data_dir.exists():
        print(f"ERROR: Data directory not found: {data_dir}")
        sys.exit(1)

    print("=" * 60)
    print("LouiePriceAction Subtitle Fetching Pipeline")
    print("=" * 60)

    print("\nScanning video inventory...")
    status = scan_status(data_dir)
    total = len(status)
    zh_ok = sum(1 for s in status.values() if s["has_zh"])
    en_ok = sum(1 for s in status.values() if s["has_en"])

    print(f"  Total videos:     {total}")
    print(f"  With zh-Hans VTT: {zh_ok}")
    print(f"  Missing zh-Hans:  {total - zh_ok}")
    print(f"  With en VTT:      {en_ok}")
    print(f"  Missing en:       {total - en_ok}")

    if args.video_id:
        if args.video_id not in status:
            print(f"ERROR: Video ID {args.video_id} not found")
            sys.exit(1)
        work_list = {args.video_id: status[args.video_id]}
    elif args.tier == 1:
        work_list = {vid: s for vid, s in status.items() if not s["has_zh"]}
    else:
        work_list = {vid: s for vid, s in status.items() if not s["has_en"]}

    # Apply year filter
    if args.year_from:
        filtered = {}
        for vid, s in work_list.items():
            date = extract_upload_date(s["info_json"])
            if date and int(date[:4]) >= args.year_from:
                filtered[vid] = s
        print(f"  Year filter (>= {args.year_from}): {len(work_list)} -> {len(filtered)} videos")
        work_list = filtered

    if not work_list:
        print("\nAll videos already have subtitles for this tier!")
        return

    print(f"\nTarget: {len(work_list)} videos to process (Tier {args.tier})")

    if args.limit and args.limit < len(work_list):
        work_ids = list(work_list.keys())[:args.limit]
        work_list = {vid: work_list[vid] for vid in work_ids}
        print(f"  Limited to first {args.limit} videos")

    if args.dry_run:
        print("\nDRY RUN - would process:")
        for i, (vid, s) in enumerate(work_list.items(), 1):
            title = extract_title(s["info_json"])[:80]
            lang = "zh-Hans" if args.tier == 1 else "en"
            print(f"  {i:3d}. [{vid}] {title} -> .{lang}.vtt")
        print(f"\n  Total: {len(work_list)} videos would be processed")
        return

    tier_name = "zh-Hans (Chinese)" if args.tier == 1 else "en (English)"
    print(f"\nFetching {tier_name} subtitles...")
    print(f"  Rate limit: {args.min_delay}-{args.max_delay}s")
    print(f"  Max retries: {MAX_RETRIES}\n")

    results = {"zh_success": 0, "en_fallback": 0, "disabled": 0,
               "unavailable": 0, "rate_limited": 0, "failed": 0}
    start_time = time.time()
    work_ids = list(work_list.keys())

    for i, vid in enumerate(work_ids, 1):
        s = work_list[vid]
        info = s["info_json"]
        title = extract_title(info)[:80]

        elapsed = time.time() - start_time
        rate = elapsed / i if i > 0 else 0
        eta = rate * (len(work_ids) - i)
        pct = i / len(work_ids) * 100

        print(f"[{i}/{len(work_ids)} {pct:.0f}% | ETA {str(timedelta(seconds=int(eta)))}] [{vid}] {title}")

        for attempt in range(1, MAX_RETRIES + 1):
            success, lang, msg = fetch_subtitle_for_video(vid, info, data_dir, tier=args.tier)
            if success:
                if lang == "zh-Hans":
                    print(f"    OK zh-Hans: {msg}")
                    results["zh_success"] += 1
                else:
                    print(f"    OK en: {msg}")
                    results["en_fallback"] += 1
                break
            elif msg in ("RATE_LIMITED", "BLOCKED"):
                wait = RETRY_DELAY * (2 ** (attempt - 1))
                print(f"    !! {msg}, waiting {wait}s (attempt {attempt}/{MAX_RETRIES})")
                time.sleep(wait)
                if attempt == MAX_RETRIES:
                    results["rate_limited"] += 1
                continue
            elif msg in ("DISABLED", "NOT_FOUND"):
                print(f"    -- Subtitles disabled/not available")
                results["disabled"] += 1
                break
            elif msg == "UNAVAILABLE":
                print(f"    -- Video unavailable")
                results["unavailable"] += 1
                break
            else:
                if attempt < MAX_RETRIES:
                    wait = RETRY_DELAY * attempt
                    print(f"    !! Retry {attempt}/{MAX_RETRIES} in {wait}s: {msg}")
                    time.sleep(wait)
                else:
                    results["failed"] += 1
                    print(f"    XX {msg}")
                continue

        if i < len(work_ids):
            time.sleep(args.min_delay + random.uniform(0, args.max_delay - args.min_delay))

    # Report
    elapsed_total = time.time() - start_time
    print()
    print("=" * 60)
    print("Pipeline Complete")
    print("=" * 60)
    print(f"  zh-Hans success:    {results['zh_success']}")
    print(f"  en fallback:        {results['en_fallback']}")
    print(f"  Disabled/not found: {results['disabled']}")
    print(f"  Unavailable:        {results['unavailable']}")
    print(f"  Rate limited:       {results['rate_limited']}")
    print(f"  Failed:             {results['failed']}")
    print(f"  Time:               {str(timedelta(seconds=int(elapsed_total)))}")

    # Re-scan
    status2 = scan_status(data_dir)
    zh_now = sum(1 for s2 in status2.values() if s2["has_zh"])
    en_now = sum(1 for s2 in status2.values() if s2["has_en"])
    print(f"\nUpdated inventory:")
    print(f"  zh-Hans: {zh_ok} -> {zh_now} (+{zh_now - zh_ok})")
    print(f"  en:      {en_ok} -> {en_now} (+{en_now - en_ok})")

    # Whisper list
    still_missing = [vid for vid, s3 in status2.items() if not s3["has_zh"]]
    if still_missing:
        whisper_list = data_dir / "subtitles_need_whisper.txt"
        with open(whisper_list, "w", encoding="utf-8") as f:
            for vid in sorted(still_missing):
                f.write(f"{status2[vid]['url']}\n")
        print(f"\n{len(still_missing)} videos still need Whisper transcription")
        print(f"   List saved: {whisper_list}")

    print("\nNext: run 'python build_obsidian.py' to regenerate vault")


if __name__ == "__main__":
    main()
