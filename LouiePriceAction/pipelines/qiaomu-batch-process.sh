#!/usr/bin/env bash
# ├─ Pipeline 2: qiaomu-anything-to-notebooklm
# │  将字幕文本批量上传到 NotebookLM，生成播客/思维导图/PPT
# │
# │  前置条件：
# │    1. 安装 qiaomu skill: ~/.claude/skills/qiaomu-anything-to-notebooklm/
# │    2. notebooklm login（Google 账号认证）
# │    3. pip install markitdown
# │
# │  用法：
# │    交互模式: 在 Claude Code 中说 "把 xxx.vtt 生成播客"
# │    批量模式: bash pipelines/qiaomu-batch-process.sh [format]
# │              format = podcast | mindmap | ppt | quiz | report
# └──────────────────────────────────────────────────────────────────

DIR="$(dirname "$0")/.."
FORMAT="${1:-podcast}"

echo "=== qiaomu → NotebookLM 批量处理 ==="
echo "源目录: $DIR"
echo "目标格式: $FORMAT"
echo ""

# 找到有字幕的视频笔记
NOTES_DIR="$DIR/obsidian-vault"

# 列出有字幕内容的笔记（标题行数 > 3）
echo "=== 含字幕的视频 ==="
for md in "$NOTES_DIR"/*.md; do
  basename=$(basename "$md")
  # 跳过索引文件
  [[ "$basename" =~ ^[📊📅🏷] ]] && continue
  [[ "$basename" =~ ^(边做边讲|踏上交易之路|突破专题|答疑|止盈目标位|订单类型和应用) ]] && continue

  # 检查是否有"## 字幕内容"章节（表示有字幕）
  if grep -q "## 字幕内容" "$md" 2>/dev/null; then
    title=$(head -3 "$md" | grep "^title:" | sed 's/title: //; s/"//g')
    echo "  📹 ${title:0:80}"
  fi
done

echo ""
echo "=== 使用方式 ==="
echo ""
echo "在 Claude Code 中（安装 qiaomu skill 后）直接说："
echo ""
echo "  # 单个视频 → 播客"
echo "  /qiaomu-anything-to-notebooklm 把 \$DIR/obsidian-vault/20231021_【价格行为学】10月20日ES复盘.md 生成播客"
echo ""
echo "  # 系列视频 → 思维导图"
echo "  /qiaomu-anything-to-notebooklm 把这个系列的内容画个思维导图："
echo "  1. $NOTES_DIR/20231021_xxx.md"
echo "  2. $NOTES_DIR/20231023_xxx.md"
echo ""
echo "  # 深度分析"
echo "  /qiaomu-anything-to-notebooklm 深度分析这篇文章 \$DIR/obsidian-vault/xxx.md"
echo ""
echo "支持的输出格式: 播客(podcast) | PPT | 思维导图(mindmap) | Quiz | 报告 | 信息图 | 闪卡"
