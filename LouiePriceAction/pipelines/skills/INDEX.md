---
name: louie-priceaction-skills
description: Louie Price Action Trading Skills 索引
---

# Louie Price Action 交易技能索引

## 技能地图

```mermaid
graph TD
    PA01[PA-01 裸K分析<br/>市场阶段识别] --> PA02[PA-02 突破-回撤-反转<br/>入场模式]
    PA01 --> PA03[PA-03 剥头皮<br/>震荡市执行]
    PA01 --> PA04[PA-04 波段交易<br/>趋势市执行]
    PA01 --> PA05[PA-05 风险管理<br/>交易前必修]
    PA02 --> PA03
    PA02 --> PA04
    PA05 --> PA03
    PA05 --> PA04
    PA06[PA-06 复盘方法论<br/>持续改进] --> PA01
    PA06 --> PA05
```

## 依赖关系

| 技能 | 依赖 | 被依赖 |
|------|------|--------|
| PA-01 | — | PA-02, PA-03, PA-04, PA-05, PA-06 |
| PA-02 | PA-01 | PA-03, PA-04 |
| PA-03 | PA-01, PA-02, PA-05 | — |
| PA-04 | PA-01, PA-02, PA-05 | — |
| PA-05 | PA-01 | PA-03, PA-04, PA-06 |
| PA-06 | PA-01, PA-05 | — |

## 安装

将这些技能复制到 Claude Code skills 目录：

```bash
# 用户级安装
cp -r pipelines/skills/pa-* ~/.claude/skills/
cp pipelines/skills/SKILL.md ~/.claude/skills/louie-priceaction.md
cp pipelines/skills/INDEX.md ~/.claude/skills/louie-priceaction-index.md
```

## 测试

每个技能包含 `test-prompts.json`（标准 darwin-skill 格式），验证 trigger 精确度。
