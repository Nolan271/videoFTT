# FTTVidio 项目接手文档

## 项目概述

从 YouTube 频道 [@LouiePriceAction](https://www.youtube.com/@LouiePriceAction)（8.7万订阅，175个视频）下载全部视频内容，建立三层处理流水线：Obsidian 知识图谱、NotebookLM 内容转换、cangjie 方法论蒸馏为 AI Skills。

**创建日期**: 2026-08-04
**总大小**: ~34 GB

---

## 目录结构

```
FTTVidio/
├── HANDOVER.md                    ← 你正在看的接手文档
├── .gitignore                     ← Git 忽略规则
│
├── cangjie-skill/                 ← [子项目1] 方法论蒸馏引擎
│   ├── SKILL.md                   ←   元 skill 定义（RIA-TV++ 流程规范）
│   ├── methodology/               ←   7 阶段方法论文档
│   │   ├── 00-overview.md         ←     RIA-TV++ 总览
│   │   ├── 01-stage0-adler.md     ←     阶段0: Adler 整书理解
│   │   ├── 02-stage1-parallel-extract.md  ← 阶段1: 5个提取器并行
│   │   ├── 03-stage1.5-triple-verify.md   ← 阶段1.5: 三重验证
│   │   ├── 04-stage2-ria-plus.md  ←     阶段2: RIA++ 构造
│   │   ├── 05-stage3-zettelkasten.md ←  阶段3: 知识链接
│   │   ├── 06-stage4-pressure-test.md ← 阶段4: 压力测试
│   │   └── 07-stage5-deliver.md   ←     阶段5: 交付
│   ├── extractors/                ←   5 个提取器 prompt
│   └── templates/                 ←   SKILL/INDEX/DIGEST 模板
│
├── qiaomu-anything-to-notebooklm/ ← [子项目2] 多源内容 → NotebookLM 转换器
│   ├── main.py                    ←   CLI 主入口（类型检测 + 处理流水线）
│   ├── check_env.py               ←   13 项环境检查
│   ├── scripts/
│   │   ├── fetch_url.sh           ←   6 级付费墙绕过（340行）
│   │   └── get_podcast_transcript.py ← 播客转写（Get笔记 API）
│   ├── wexin-read-mcp/            ←   微信文章 MCP 服务器
│   └── feishu-read-mcp/           ←   飞书文档 MCP 服务器
│
└── LouiePriceAction/              ← [数据+产出] 核心工作区
    ├── *.webm / *.mkv             ←   163 个下载的视频（~34GB）
    ├── *.vtt                      ←   字幕文件（目前仅10个）
    ├── *.info.json                ←   视频元数据
    │
    ├── obsidian-vault/            ←   📊 知识图谱（可用 Obsidian 打开）
    │   ├── 📊 知识图谱主页.md       ←   入口 MOC
    │   ├── 📅 按日期索引.md         ←   全部182个按年月排列
    │   ├── 🏷️ 按标签索引.md         ←   topic/style/concept 分类
    │   ├── 边做边讲.md (39集)       ←   系列页（含6个系列）
    │   └── 182个视频笔记.md         ←   YAML前设 + [[双向链接]]
    │
    ├── pipelines/                 ←   🔧 处理流水线
    │   ├── README.md              ←     三条 Pipeline 总览
    │   ├── qiaomu-batch-process.sh ←    Pipeline 2: → NotebookLM
    │   └── skills/                ←     Pipeline 3: 6个 AI Skills
    │       ├── SKILL.md           ←       技能包总述
    │       ├── INDEX.md           ←       技能依赖图谱
    │       ├── pa-01-裸K分析/
    │       ├── pa-02-突破回撤反转/
    │       ├── pa-03-剥头皮/
    │       ├── pa-04-波段加仓/
    │       ├── pa-05-风险管理/
    │       └── pa-06-复盘方法论/
    │
    └── build_obsidian.py          ←   Obsidian 知识库生成脚本
```

---

## 三条流水线

### Pipeline 1: Obsidian 知识图谱（✅ 已就绪）

```bash
# 用 Obsidian 打开知识库
# 1. 打开 Obsidian → Open folder as vault
# 2. 选择: LouiePriceAction/obsidian-vault/
# 3. Ctrl+G 查看知识图谱
```

- 182 个笔记，YAML 元数据 + [[双向链接]]
- 6 个系列自动识别，系列前后导航
- 3 个索引页：日期、标签、主页
- 自动标签：topic/ style/ concept/ type/ core/

### Pipeline 2: → NotebookLM 播客/PPT/脑图（⚠️ 需配置）

```bash
# 前置条件
notebooklm login                          # Google 账号认证
pip install markitdown                    # 文件转换

# 使用（在 Claude Code 中）
/qiaomu-anything-to-notebooklm 把 obsidian-vault/xxx.md 生成播客
```

### Pipeline 3: 方法论 → AI Skills（✅ 已产出 6 个）

```bash
# 安装技能到 Claude Code
cp -r LouiePriceAction/pipelines/skills/pa-* ~/.claude/skills/

# 安装后 AI 自动根据用户问题触发对应技能
```

---

## 环境依赖

| 工具 | 版本 | 用途 |
|------|------|------|
| Python | 3.12+ | yt-dlp 运行、脚本 |
| yt-dlp | nightly (2026.07+) | YouTube 下载 |
| yt-dlp-ejs | 0.8.0+ | JS 挑战求解 |
| Node.js | v24.15+ | `--js-runtimes node` |
| ffmpeg | 8.1+ | 视频合并 |
| Git | 任意 | 版本管理 |
| Obsidian | 任意 | 知识图谱 |

---

## 迁移到新电脑

### 方式 1: 直接拷贝（推荐）

```bash
# 整个 FTTVidio 文件夹拷贝到新电脑
# 34GB，建议用移动硬盘或局域网传输

# 到新电脑后：
cd FTTVideo
git status    # Git 仓库已初始化，直接可用
```

### 方式 2: Git + 传输

```bash
# 如果文件大小允许（注意 Git 默认不支持 >100MB 单文件）
git add -A
git commit -m "Initial: LouiePriceAction full archive"
```

---

## 已知问题 & 下一步

| 问题 | 影响 | 方案 |
|------|------|------|
| **161/163 个视频缺字幕** | Obsidian 笔记仅有元数据壳子 | YouTube Transcript API → Whisper 混合方案（见下方架构） |
| **9 个视频无法下载** | 会员专属/私密 | 需要频道会员 cookie |
| **视频文件名含中文** | Windows 偶发锁定 | `--restrict-filenames` 已解决 |

### 字幕补全方案（架构已设计，待执行）

```
Step 1: YouTube Transcript API 拉取自动生成字幕（秒级，免费）
  失败 ↓
Step 2: ffmpeg 抽音频 → Whisper 语音转文字（分钟级，需 GPU）
  完成 ↓
Step 3: AI 分析字幕内容 → 提取方法论/规则/案例/概念
  完成 ↓
Step 4: 重建 Obsidian 笔记（含完整内容 + AI 分析摘要）
```

### 依赖安装命令参考

```bash
# yt-dlp 完整版
pip install "yt-dlp[default]" --upgrade --pre

# 验证
python -m yt_dlp --version

# Whisper（如需）
pip install openai-whisper
```

---

## 核心经验总结

1. **yt-dlp 下载 YouTube 的关键参数**: `--js-runtimes node` + `--download-archive` 断点续跑 + `--max-downloads 5` 分批避免被系统 kill
2. **长时间下载不要在 Claude Code 后台跑**：会被自动 kill。在独立终端（Git Bash）跑 `loop_download.sh` 最稳定
3. **Obsidian 笔记的双向链接格式**：`[[文件名|显示名]]`，必须是实际文件名
4. **cangjie-skill 蒸馏的质量核心**：三重验证（跨域+预测力+独特性），通过率仅 25-50%

---

## 相关链接

- [LouiePriceAction YouTube](https://www.youtube.com/@LouiePriceAction)
- [cangjie-skill GitHub](https://github.com/kangarooking/cangjie-skill)
- [qiaomu-anything-to-notebooklm GitHub](https://github.com/joeseesun/qiaomu-anything-to-notebooklm)
- [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- [Obsidian](https://obsidian.md/)
