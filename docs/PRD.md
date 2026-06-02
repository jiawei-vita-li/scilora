# PRD: SciLoRA — Agent-callable Scientific Icon Generator

> TL;DR entry. For the full bilingual 17-section PRD see [`PRD_full.md`](PRD_full.md).
> 简短入口。完整双语 17 章 PRD 见 [`PRD_full.md`](PRD_full.md)。

## Value boundary (read first) / 价值边界（先读）

This project proves **end-to-end generative AI productization** (data → LoRA → eval → API → agent workflow).
本项目证明**端到端 generative AI 产品化能力**（数据 → LoRA → 评估 → API → Agent workflow）。

It is **not** positioning against BioRender or Midjourney as a mass-market competitor. It is intentionally niche, self-deployable, and agent-callable.
它**不是** BioRender / Midjourney 这类大众设计竞品。定位是 niche 自部署 + agent-callable。

## MVP (this repo) / MVP（本仓库）

- Free-form prompt + domain + style → SVG (placeholder, Phase 1) or PNG (LoRA, Phase 2) / 自由 prompt + domain + style → SVG（占位）或 PNG（LoRA）
- 3-endpoint FastAPI · OpenAI function-calling schema · Dify import example · explicit error fallback chain / FastAPI + OpenAI 函数调用 + Dify 示例 + 显式降级链
- Deterministic style-consistency + prompt-adherence proxy scores · 6 pytest cases · mandatory `metadata.demo_mode` tag / 确定性代理分 + 6 测试 + 强制 demo_mode

## Phase 2 (designed)

SD 1.5 + LoRA (rank=8, α=16) gated by `USE_MODEL=1` · real CLIPScore + CLIP style-anchor similarity + FID vs SD 1.5 baseline · p99 latency at GPU bs=1 · optional WebP / PNG post · optional Dify workflow JSON → `outputs/EVAL_RESULTS.md`.

See [`TECH_REPORT.md`](TECH_REPORT.md) for the engineering plan and [`agent_tool_schema.md`](agent_tool_schema.md) for the agent contract.
工程计划见 [`TECH_REPORT.md`](TECH_REPORT.md)；Agent 契约见 [`agent_tool_schema.md`](agent_tool_schema.md)。
