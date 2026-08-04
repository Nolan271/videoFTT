---
name: louie-priceaction-trading
description: |
  Louie Price Action 交易方法技能包 —— 从 @LouiePriceAction YouTube 频道 182 个视频蒸馏。
  当用户询问价格行为交易、裸K分析、剥头皮、波段交易、止损管理、突破识别、交易心理等问题时调用。
  不适用于：基本面分析、量化策略编程、非技术面交易建议。
source: "@LouiePriceAction YouTube Channel (182 videos, 2023-2026)"
tags: [trading, price-action, scalping, swing-trading, risk-management]
---

# Louie Price Action 交易技能包

本技能包从 Louie Price Action 182 个实盘交易视频中蒸馏出 6 个可独立调用的 AI Skills。
来源：https://www.youtube.com/@LouiePriceAction

## 技能总览

| 编号 | 技能 | 类型 | 适用场景 |
|------|------|------|----------|
| PA-01 | 裸K价格行为分析 | framework | 任何技术分析场景的基础框架 |
| PA-02 | 突破-回撤-反转识别 | pattern | 判断市场阶段和入场时机 |
| PA-03 | 剥头皮策略执行 | execution | 小利润快速进出，震荡/窄幅市场 |
| PA-04 | 波段交易与盈利加仓 | execution | 趋势市场中的持仓管理 |
| PA-05 | 止损与风险管理 | principle | 任何交易之前的必修课 |
| PA-06 | 交易复盘方法论 | process | 每日/每周系统复盘 |

## 使用方式

在 Claude Code 中安装后，AI 会根据用户的问题自动调用对应技能。
例如：用户说"帮我分析这个K线图"→ 触发 PA-01；"我现在该止盈吗"→ 触发 PA-03 或 PA-04。

## 与生态的衔接

- 可用 darwin-skill 自动进化这些技能
- 可与 nuwa-skill 搭配（蒸馏本人交易风格）
- 输出 test-prompts.json 保证调用精确度
