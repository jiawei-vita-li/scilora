# SciLoRA — Agent-callable Scientific Icon Generator

> One-line prompt → slide-ready scientific icon, controlled by **domain × style**, scored by **style consistency + prompt adherence**, callable by an LLM agent through a stable tool schema.
>
> 一行 prompt → 可直接放幻灯片的科研图标，由 **domain × style** 控制，附带**风格一致性 + prompt adherence** 自评分，并通过稳定的工具 schema 被 LLM Agent 调用。

**Value boundary**: this is a niche, self-deployable, agent-callable tool. It is **not** a BioRender replacement and **not** a mass-market design suite.
**价值边界**：定位是 niche 自部署 + agent-callable 工具，**不**做 BioRender 替代，**不**做大众设计工具。

---

## What you get / 仓库里有什么

| Layer / 层 | Content / 内容 |
| --- | --- |
| Algorithm / 算法 | Deterministic SVG renderer over 5 domains × 4 styles × 8 motifs · bilingual motif detection (EN + ZH keywords) · prompt rewriter · per-style negative prompts · deterministic style-consistency + prompt-adherence proxy scores |
| Product / 产品 | 3-endpoint FastAPI · documented agent tool schema with OpenAI function-calling + Dify import examples · explicit error fallback chain · bilingual Streamlit (ZH/EN) |
| Engineering / 工程 | 6 pytest cases pinning bilingual motif detection, rewriter, score ranges, unknown-motif fallback, and the `demo_mode` honesty tag · pydantic v2 with closed enums |

---

## Quick start / 快速开始

```bash
pip install -r requirements.txt

# Streamlit UI (placeholder mode, no GPU):
streamlit run app/streamlit_app.py

# Or run the FastAPI directly:
uvicorn backend.main:app --reload

# Phase 2: real SD 1.5 + LoRA generation (requires GPU):
USE_MODEL=1 streamlit run app/streamlit_app.py
```

### Try the API / 试一下 API

```bash
curl -X POST http://localhost:8000/generate_icon \
  -H "Content-Type: application/json" \
  -d '{"prompt":"DNA helix, biology, minimal-lineart","style":"minimal-lineart","domain":"biology"}'
```

### Run tests / 跑测试

```bash
pytest -q
```

6 tests cover: bilingual motif detection (EN + ZH), prompt rewriter, per-style negative prompt, score ranges (`[0,1]` deterministic), unknown-motif fallback, and the mandatory `demo_mode` metadata tag.
6 个测试覆盖：中英 motif 识别、prompt 重写、风格负向 prompt、分数范围（确定性 `[0,1]`）、未知 motif 降级、强制 `demo_mode` 标记。

### Sample outputs / 样例输出

`data/sample_outputs/*.svg` contains a few placeholder icons you can preview directly on GitHub.
`data/sample_outputs/*.svg` 含若干占位 icon，可直接在 GitHub 上预览。

---

## Documentation / 文档

- **[docs/PRD_full.md](docs/PRD_full.md)** — Full bilingual PRD (17 sections) / 完整双语 PRD（17 章）
- **[docs/TECH_REPORT.md](docs/TECH_REPORT.md)** — Technical report + verified results + Phase 2 plan / 技术报告 + 已验证成果 + Phase 2 计划
- [docs/PRD.md](docs/PRD.md) — TL;DR entry / 入口
- [docs/agent_tool_schema.md](docs/agent_tool_schema.md) — Agent tool contract (OpenAI + Dify examples + fallback chain) / Agent 工具契约
- [docs/metrics.md](docs/metrics.md) · [docs/competitive_analysis.md](docs/competitive_analysis.md) · [docs/roadmap.md](docs/roadmap.md)
- [outputs/EVAL_RESULTS.md](outputs/EVAL_RESULTS.md) — FID / CLIPScore / latency (Phase 2 fill-in template) / Phase 2 填写模板

---

## Phase split / 阶段划分

The repo is honest about what is verified today vs what is planned.
仓库对「今天已验证」和「计划中」严格区分。

| Phase | What runs today / 当前能跑 | Notes / 备注 |
| --- | --- | --- |
| **Phase 1** (this repo) | Placeholder SVG renderer · bilingual motif detection · prompt rewriter · per-style negative prompts · deterministic proxy scores · 3-endpoint FastAPI · agent tool schema doc · bilingual Streamlit · 6 pytest cases | Every response is hard-tagged `metadata.demo_mode = "placeholder_svg_no_model_call"` so reviewers cannot mistake placeholder for real model output |
| **Phase 2** (designed, GPU-ready) | SD 1.5 + LoRA (rank=8, α=16) gated by `USE_MODEL=1` · real CLIPScore (prompt × image) · CLIP style-anchor similarity · FID vs SD 1.5 baseline · p99 latency at GPU bs=1 · optional WebP / PNG post-processing · optional Dify workflow JSON | API surface and agent schema unchanged when switching modes / 切换模式时 API 与 Agent schema 不变 |

Phase 2 numbers not yet executed are labeled `TBD` in `outputs/EVAL_RESULTS.md`.
所有 Phase 2 尚未执行的指标在 `outputs/EVAL_RESULTS.md` 中显式标 `TBD`。

---

## Responsible AI / 负责任 AI

- **Icons are not facts.** Output must not be used for diagnosis, forensics, or to claim scientific truth. / 输出不可用于诊断、法证、声称科学真值。
- **No medical or forensic claims.** / 不用于医疗或法证。
- **No human face training data.** Phase 2 LoRA training set uses only CC0 / self-drawn / curated-prompt samples; identifiable individuals are excluded. / Phase 2 训练集排除可识别个体。
- **Honesty tag.** Every response carries `metadata.demo_mode`; in Phase 1 the value is hard-pinned to `"placeholder_svg_no_model_call"` and a unit test enforces it. / 每条响应必含 `demo_mode`，Phase 1 由单元测试钉住。

---

## License

MIT — see [LICENSE](LICENSE).
