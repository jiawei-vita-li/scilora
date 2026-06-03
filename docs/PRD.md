# PRD: SciLoRA — Agent-callable Scientific Icon Generator

> 概要（精简版）。完整双语17章PRD见 [`PRD_full.md`](PRD_full.md)。

## Value boundary (read first) / 价值边界（先读）

This project proves **end-to-end generative AI productization** (data → LoRA → eval → API → agent workflow).
本项目证明**端到端generative AI产品化能力**（数据 → LoRA → 评估 → API → Agent workflow）。

It is **not** positioning against BioRender or Midjourney as a mass-market competitor. It targets a focused, self-deployable, agent-callable use case.
它**不是** BioRender / Midjourney这类大众设计竞品，而是面向科研场景、可自部署、支持Agent调用的垂直图标生成工具。

## MVP (this repo) / MVP（本仓库）

- Free-form prompt + domain + style → SVG (placeholder, Phase 1) or PNG (LoRA, Phase 2) / 自由prompt + domain + style → SVG（占位）或PNG（LoRA）
- 3-endpoint FastAPI · OpenAI function-calling schema · Dify import example · explicit error fallback chain / FastAPI + OpenAI函数调用 + Dify示例 + 显式降级链
- Deterministic style-consistency + prompt-adherence proxy scores · 6 pytest cases · mandatory `metadata.demo_mode` tag / 确定性代理分 + 6测试 + 强制demo_mode

## Phase 2 (designed)

SD 1.5 + LoRA (rank=8, α=16) gated by `USE_MODEL=1` · real CLIPScore + CLIP style-anchor similarity + FID vs SD 1.5 baseline · p99 latency at GPU bs=1 · optional WebP / PNG post · optional Dify workflow JSON → `outputs/EVAL_RESULTS.md`.

See [`TECH_REPORT.md`](TECH_REPORT.md) for the engineering plan and [`agent_tool_schema.md`](agent_tool_schema.md) for the agent contract.
工程计划见 [`TECH_REPORT.md`](TECH_REPORT.md)；Agent契约见 [`agent_tool_schema.md`](agent_tool_schema.md)。
