#!/usr/bin/env python3
"""
Build an Obsidian knowledge base from downloaded LouiePriceAction videos.
- Reads info.json for metadata
- Reads .vtt for subtitle content
- Generates markdown notes with [[wiki links]], tags, and YAML frontmatter
"""
import json, os, re, glob
from pathlib import Path
from datetime import datetime

SRC = Path(r"D:\Users\muzhi\Desktop\FTTVidio\LouiePriceAction")
OUT = SRC / "obsidian-vault"
OUT.mkdir(exist_ok=True)

# ── Series detection patterns ──
SERIES_PATTERNS = [
    (r"边做边讲\s*[\(（]?\s*(\d+)", "边做边讲"),
    (r"踏上交易之路\s*[\(（]?\s*(\d+)", "踏上交易之路"),
    (r"突破专题\s*[\(（]?\s*(\d+)", "突破专题"),
    (r"答疑\s*[\(（]?\s*(\d+)", "答疑"),
    (r"止盈目标位\s*[\(（]?\s*(\d+)", "止盈目标位"),
    (r"订单类型和应用\s*[\(（]?\s*(\d+)", "订单类型和应用"),
    (r"直播答疑\s*[\(（]?\s*(\d+)", "直播答疑"),
    (r"直击交易\s*[\(（]?\s*(\d+)", "直击交易"),
    (r"仓位管理\s*[\(（]?\s*(\d+)", "仓位管理"),
]

# ── Tag inference from title keywords ──
TAG_KEYWORDS = {
    "期权": "topic/期权",
    "A股": "topic/A股",
    "标普": "topic/标普",
    "纳指": "topic/纳指",
    "ES": "topic/标普期货",
    "国债": "topic/国债",
    "黄金": "topic/黄金",
    "比特币": "topic/比特币",
    "加密货币": "topic/加密货币",
    "剥头皮": "style/剥头皮",
    "scalp": "style/剥头皮",
    "波段": "style/波段交易",
    "日内": "style/日内交易",
    "突破": "concept/突破",
    "回撤": "concept/回撤",
    "反转": "concept/反转",
    "止损": "concept/止损",
    "止盈": "concept/止盈",
    "盈亏比": "concept/盈亏比",
    "仓位": "concept/仓位管理",
    "支撑": "concept/支撑阻力",
    "阻力": "concept/支撑阻力",
    "K线": "concept/K线",
    "价格行为": "core/价格行为学",
    "Al Brooks": "reference/Al-Brooks",
    "实盘": "type/实盘",
    "复盘": "type/复盘",
    "FOMC": "event/FOMC",
    "CPI": "event/CPI",
}

def extract_series_and_number(title):
    for pattern, series_name in SERIES_PATTERNS:
        m = re.search(pattern, title)
        if m:
            num = int(m.group(1))
            return series_name, num
    return None, None

def extract_tags(title, description=""):
    tags = set()
    text = title + " " + description
    for keyword, tag in TAG_KEYWORDS.items():
        if keyword.lower() in text.lower():
            tags.add(tag)
    return sorted(tags)

def vtt_to_text(vtt_path):
    """Convert VTT subtitle to plain text, removing timestamps"""
    if not vtt_path.exists():
        return ""
    with open(vtt_path, encoding='utf-8') as f:
        content = f.read()
    # Remove VTT headers and timestamps
    lines = []
    for line in content.split('\n'):
        line = line.strip()
        if not line or '-->' in line or line.startswith('WEBVTT') or line.startswith('Kind:') or line.startswith('Language:'):
            continue
        # Remove <c> tags and other VTT markup
        line = re.sub(r'<[^>]+>', '', line)
        if line and not line.isdigit():
            lines.append(line)
    # Deduplicate consecutive identical lines
    result = []
    for line in lines:
        if not result or line != result[-1]:
            result.append(line)
    return '\n'.join(result)

def build_notes():
    """Main build function"""
    # Read all info.json files
    videos = []
    for jf in sorted(SRC.glob("*.info.json")):
        # Skip playlist metadata files
        if jf.stem.startswith("NA_"):
            continue
        try:
            with open(jf, encoding='utf-8') as f:
                data = json.load(f)
            vid = {
                'id': data.get('id', ''),
                'title': data.get('title', ''),
                'upload_date': data.get('upload_date', ''),
                'description': data.get('description', ''),
                'duration': data.get('duration', 0),
                'webpage_url': data.get('webpage_url', ''),
                'view_count': data.get('view_count', 0),
            }
            if vid['id'] and vid['title']:
                videos.append(vid)
        except:
            pass

    print(f"Loaded {len(videos)} videos from info.json")

    # Find subtitle files
    vtt_files = {}
    for vf in SRC.glob("*.zh-Hans.vtt"):
        # Extract video ID from filename pattern: YYYYMMDD_VIDEOID_title.zh-Hans.vtt
        parts = vf.stem.split('_')
        if len(parts) >= 2:
            for p in parts:
                if re.match(r'^[A-Za-z0-9_-]{11}$', p) and p not in ('zh-Hans',):
                    vtt_files[p] = vf
                    break
    print(f"Found {len(vtt_files)} subtitle files")

    # Build series index
    series = {}  # series_name -> [(num, video)]
    ungrouped = []

    for v in videos:
        title = v['title']
        sname, snum = extract_series_and_number(title)
        if sname:
            if sname not in series:
                series[sname] = []
            series[sname].append((snum, v))
        else:
            ungrouped.append(v)

    # Sort series entries
    for sname in series:
        series[sname].sort(key=lambda x: x[0])

    # ── Generate markdown notes ──
    all_notes = []

    # Process series videos
    for sname, entries in sorted(series.items()):
        for idx, (snum, v) in enumerate(entries):
            note = generate_note(v, series_name=sname, series_num=snum,
                                 series_entries=entries, current_idx=idx,
                                 vtt_files=vtt_files)
            all_notes.append(note)

    # Process ungrouped videos
    for v in ungrouped:
        note = generate_note(v, series_name=None, vtt_files=vtt_files)
        all_notes.append(note)

    # ── Generate MOC index pages ──
    generate_moc_index(series, ungrouped, videos)
    generate_series_pages(series)
    generate_tag_index(all_notes)
    generate_date_index(videos)

    print(f"\nDone! Generated {len(all_notes)} notes in {OUT}")
    print(f"Open this folder as an Obsidian vault: {OUT}")

def generate_note(v, series_name=None, series_num=None, series_entries=None, current_idx=None, vtt_files=None):
    """Generate a single Obsidian markdown note"""
    vid = v['id']
    title = v['title']
    date_str = v['upload_date']
    date_display = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}" if len(date_str) >= 8 else date_str
    desc = v['description'][:500] if v['description'] else ''
    url = v.get('webpage_url', f'https://www.youtube.com/watch?v={vid}')

    # Tags
    tags = extract_tags(title, desc)
    if series_name:
        tags.append(f"series/{series_name}")
    tags.append("source/youtube")

    # Filename
    safe_title = re.sub(r'[\\/:*?"<>|]', '', title)[:80]
    filename = f"{date_str}_{safe_title}.md"

    # ── Content ──
    lines = []
    lines.append("---")
    lines.append(f'title: "{title}"')
    lines.append(f"date: {date_display}")
    lines.append(f"youtube_id: {vid}")
    lines.append(f"url: {url}")
    if series_name:
        lines.append(f'series: "{series_name}"')
        lines.append(f"series_num: {series_num}")
    if v.get('duration'):
        mins = v['duration'] // 60
        lines.append(f"duration: {mins}min")
    if v.get('view_count'):
        lines.append(f"view_count: {v['view_count']}")
    lines.append("tags:")
    for t in tags:
        lines.append(f"  - {t}")
    lines.append("---")
    lines.append("")
    lines.append(f"# {title}")
    lines.append("")

    # Subtitle content
    if vtt_files and vid in vtt_files:
        subtitle_text = vtt_to_text(vtt_files[vid])
        if subtitle_text:
            lines.append("## 字幕内容")
            lines.append("")
            # Truncate very long subtitles
            if len(subtitle_text) > 15000:
                subtitle_text = subtitle_text[:15000] + "\n\n... (字幕过长，已截断)"
            lines.append(subtitle_text)
            lines.append("")
    else:
        lines.append(f"> 来源：[YouTube]({url})")
        lines.append("")
        if desc:
            lines.append("## 视频简介")
            lines.append("")
            lines.append(desc)
            lines.append("")

    # Series navigation
    if series_name and series_entries and current_idx is not None:
        lines.append("## 系列导航")
        lines.append("")
        links = []
        if current_idx > 0:
            prev_v = series_entries[current_idx - 1][1]
            prev_title = re.sub(r'[\\/:*?"<>|]', '', prev_v['title'])[:60]
            links.append(f"← 上一集：[[{prev_v['upload_date']}_{prev_title}]]")
        if current_idx < len(series_entries) - 1:
            next_v = series_entries[current_idx + 1][1]
            next_title = re.sub(r'[\\/:*?"<>|]', '', next_v['title'])[:60]
            links.append(f"→ 下一集：[[{next_v['upload_date']}_{next_title}]]")
        if links:
            lines.append(" | ".join(links))
            lines.append("")

    # Related links
    lines.append("## 相关链接")
    lines.append("")
    lines.append(f"- [[📊 知识图谱主页|📊 知识图谱主页]]")
    if series_name:
        lines.append(f"- [[{series_name}|📺 {series_name} 系列总览]]")
    lines.append(f"- [[📅 按日期索引|📅 按日期浏览]]")
    lines.append(f"- [[🏷️ 按标签索引|🏷️ 按标签浏览]]")

    # Write file
    filepath = OUT / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    return {'filename': filename, 'title': title, 'tags': tags, 'date': date_display,
            'series': series_name, 'id': vid}

def generate_moc_index(series, ungrouped, videos):
    """Generate the main MOC index page"""
    lines = []
    lines.append("---")
    lines.append("title: 价格行为学知识库")
    lines.append("date: " + datetime.now().strftime("%Y-%m-%d"))
    lines.append("tags: [moc, index]")
    lines.append("---")
    lines.append("")
    lines.append("# 📊 Louie Price Action 知识库")
    lines.append("")
    lines.append(f"> 共 **{len(videos)}** 个视频 | 来源：[@LouiePriceAction](https://www.youtube.com/@LouiePriceAction)")
    lines.append("")

    # Series overview
    lines.append("## 📺 系列")
    lines.append("")
    lines.append("| 系列 | 集数 |")
    lines.append("|------|------|")
    for sname, entries in sorted(series.items()):
        lines.append(f"| [[{sname}\|{sname}]] | {len(entries)} 集 |")
    if ungrouped:
        lines.append(f"| 未分类 | {len(ungrouped)} 个 |")
    lines.append("")

    # Ungrouped videos list
    if ungrouped:
        lines.append("## 📹 未分类视频")
        lines.append("")
        for v in sorted(ungrouped, key=lambda x: x['upload_date'], reverse=True):
            safe_title = re.sub(r'[\\/:*?"<>|]', '', v['title'])[:80]
            date_display = f"{v['upload_date'][:4]}-{v['upload_date'][4:6]}-{v['upload_date'][6:8]}"
            lines.append(f"- [[{v['upload_date']}_{safe_title}|{date_display} {v['title'][:60]}]]")
        lines.append("")

    lines.append("## 🔗 导航")
    lines.append("")
    lines.append("- [[📅 按日期索引|📅 按日期浏览全部视频]]")
    lines.append("- [[🏷️ 按标签索引|🏷️ 按标签浏览]]")
    lines.append("- [[核心概念索引|💡 核心概念]]")

    with open(OUT / "📊 知识图谱主页.md", 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

def generate_series_pages(series):
    """Generate overview pages for each series"""
    for sname, entries in sorted(series.items()):
        lines = []
        lines.append("---")
        lines.append(f"title: {sname}")
        lines.append("tags: [moc, series]")
        lines.append("---")
        lines.append("")
        lines.append(f"# 📺 {sname}")
        lines.append("")
        lines.append(f"共 **{len(entries)}** 集")
        lines.append("")

        for snum, v in sorted(entries, key=lambda x: x[0]):
            safe_title = re.sub(r'[\\/:*?"<>|]', '', v['title'])[:80]
            date_display = f"{v['upload_date'][:4]}-{v['upload_date'][4:6]}-{v['upload_date'][6:8]}"
            lines.append(f"- [[{v['upload_date']}_{safe_title}|第{snum}集：{v['title'][:80]}]]")

        lines.append("")
        lines.append(f"- [[📊 知识图谱主页|← 返回主页]]")

        with open(OUT / f"{sname}.md", 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

def generate_tag_index(notes):
    """Generate tag index page"""
    tag_map = {}
    for n in notes:
        for t in n['tags']:
            if t not in tag_map:
                tag_map[t] = []
            safe_title = re.sub(r'[\\/:*?"<>|]', '', n['title'])[:80]
            tag_map[t].append(f"- [[{n['date'].replace('-','')}_{safe_title}|{n['date']} {n['title'][:60]}]]")

    lines = []
    lines.append("---")
    lines.append("title: 标签索引")
    lines.append("tags: [moc, index]")
    lines.append("---")
    lines.append("")
    lines.append("# 🏷️ 标签索引")
    lines.append("")

    for tag in sorted(tag_map.keys()):
        lines.append(f"## {tag}")
        lines.append("")
        lines.extend(tag_map[tag][:30])  # Max 30 per tag
        lines.append("")

    lines.append("- [[📊 知识图谱主页|← 返回主页]]")

    with open(OUT / "🏷️ 按标签索引.md", 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

def generate_date_index(videos):
    """Generate date-sorted index"""
    lines = []
    lines.append("---")
    lines.append("title: 按日期索引")
    lines.append("tags: [moc, index]")
    lines.append("---")
    lines.append("")
    lines.append("# 📅 按日期浏览")
    lines.append("")

    # Group by year-month
    by_month = {}
    for v in sorted(videos, key=lambda x: x['upload_date']):
        d = v['upload_date']
        if len(d) >= 6:
            month_key = f"{d[:4]}-{d[4:6]}"
            if month_key not in by_month:
                by_month[month_key] = []
            safe_title = re.sub(r'[\\/:*?"<>|]', '', v['title'])[:80]
            by_month[month_key].append((d, safe_title, v['title']))

    for month in sorted(by_month.keys(), reverse=True):
        lines.append(f"## {month}")
        lines.append("")
        for d, safe_title, title in by_month[month]:
            lines.append(f"- [[{d}_{safe_title}|{d[:4]}-{d[4:6]}-{d[6:8]} {title[:80]}]]")
        lines.append("")

    lines.append("- [[📊 知识图谱主页|← 返回主页]]")

    with open(OUT / "📅 按日期索引.md", 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

if __name__ == '__main__':
    build_notes()
