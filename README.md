# SciLoRA — Agent-callable Scientific Icon Generator

> One-line prompt → slide-ready scientific icon, controlled by **domain × style**, scored by **style consistency + prompt adherence**, callable by an LLM agent through a stable tool schema.
>
> 输入一行描述 → 生成可直接用于幻灯片的科研图标；通过 **领域 × 风格** 控制样式，并给出**风格一致性**与**prompt 贴合度**评分；提供稳定工具 schema，供 LLM Agent 调用。

**Value boundary**: this is a niche, self-deployable, agent-callable tool. It is **not** a BioRender replacement and **not** a mass-market design suite.

**产品边界**：面向科研场景的自部署、可被 Agent 调用的图标生成工具；**不是** BioRender 的替代品，也**不是**面向大众的设计套件。

---

## What you get

| Layer | Content |
| --- | --- |
| **Algorithm** | Deterministic SVG renderer over 5 domains × 4 styles × 8 motifs · bilingual motif detection (EN + ZH keywords) · prompt rewriter · per-style negative prompts · deterministic style-consistency + prompt-adherence proxy scores |
| **Product** | 3-endpoint FastAPI · documented agent tool schema with OpenAI function-calling + Dify import examples · explicit error fallback chain · bilingual Streamlit (ZH/EN) |
| **Engineering** | 6 pytest cases pinning bilingual motif detection, rewriter, score ranges, unknown-motif fallback, and the `demo_mode` honesty tag · pydantic v2 with closed enums |

| 层次 | 内容 |
| --- | --- |
| **算法** | 5 领域 × 4 风格 × 8 主题的确定性 SVG 渲染 · 中英文 motif 识别 · prompt 改写 · 分风格负向 prompt · 风格一致性与 prompt 贴合度代理评分 |
| **产品** | 三端点 FastAPI · Agent 工具 schema（含 OpenAI function-calling 与 Dify 示例）· 明确错误降级链 · 中英双语 Streamlit |
| **工程** | 6 个 pytest 覆盖中英 motif、改写器、分数区间、未知 motif 降级与 `demo_mode` 诚实标记 · pydantic v2 封闭枚举 |

---

## Quick start

```bash
pip install -r requirements.txt

# Streamlit UI (placeholder mode, no GPU):
streamlit run app/streamlit_app.py

# Or run the FastAPI directly:
uvicorn backend.main:app --reload

# Phase 2: real SD 1.5 + LoRA generation (requires GPU):
USE_MODEL=1 streamlit run app/streamlit_app.py
```

### Try the API

```bash
curl -X POST http://localhost:8000/generate_icon \
  -H "Content-Type: application/json" \
  -d '{"prompt":"DNA helix, biology, minimal-lineart","style":"minimal-lineart","domain":"biology"}'
```

### Run tests

```bash
pytest -q
```

6 tests cover: bilingual motif detection (EN + ZH), prompt rewriter, per-style negative prompt, score ranges (`[0,1]` deterministic), unknown-motif fallback, and the mandatory `demo_mode` metadata tag.

6 个测试覆盖：中英文 motif 识别、prompt 重写、风格负向 prompt、分数区间（确定性 `[0,1]`）、未知 motif 降级、以及必填的 `demo_mode` 元数据标记。

### Sample outputs

`data/sample_outputs/*.svg` contains a few placeholder icons you can preview directly on GitHub.

`data/sample_outputs/*.svg` 中有若干占位图标，可直接在 GitHub 上预览。

---

## Documentation

- **[docs/PRD_full.md](docs/PRD_full.md)** — Full bilingual PRD (17 sections) / 完整双语 PRD（17 章）
- **[docs/TECH_REPORT.md](docs/TECH_REPORT.md)** — Technical report + verified results + Phase 2 plan / 技术报告、已验证成果与 Phase 2 计划
- [docs/PRD.md](docs/PRD.md) — TL;DR / 概要
- [docs/agent_tool_schema.md](docs/agent_tool_schema.md) — Agent tool contract (OpenAI + Dify examples + fallback chain) / Agent 工具契约说明
- [docs/metrics.md](docs/metrics.md) · [docs/competitive_analysis.md](docs/competitive_analysis.md) · [docs/roadmap.md](docs/roadmap.md)
- [outputs/EVAL_RESULTS.md](outputs/EVAL_RESULTS.md) — FID / CLIPScore / latency (Phase 2 fill-in template) / Phase 2 指标（待填写模板）

---

## Phase split

The repo clearly separates what is verified today from what is planned.

本仓库明确区分「当前已验证」与「后续计划」。

| Phase | What runs today | Notes |
| --- | --- | --- |
| **Phase 1** (this repo) | Placeholder SVG renderer · bilingual motif detection · prompt rewriter · per-style negative prompts · deterministic proxy scores · 3-endpoint FastAPI · agent tool schema doc · bilingual Streamlit · 6 pytest cases | Every response is hard-tagged `metadata.demo_mode = "placeholder_svg_no_model_call"` so reviewers cannot mistake placeholder for real model output |
| **Phase 2** (designed, GPU-ready) | SD 1.5 + LoRA (rank=8, α=16) gated by `USE_MODEL=1` · real CLIPScore (prompt × image) · CLIP style-anchor similarity · FID vs SD 1.5 baseline · p99 latency at GPU bs=1 · optional WebP / PNG post-processing · optional Dify workflow JSON | API surface and agent schema unchanged when switching modes |

| 阶段 | 当前可运行 | 说明 |
| --- | --- | --- |
| **Phase 1**（本仓库） | 占位 SVG 渲染 · 中英文 motif 识别 · prompt 改写 · 分风格负向 prompt · 确定性代理评分 · FastAPI 三端点 · Agent schema 文档 · 双语 Streamlit · 6 个 pytest | 每条响应强制标记 `demo_mode = "placeholder_svg_no_model_call"`，避免把占位输出误认为真实模型结果 |
| **Phase 2**（已设计，待 GPU） | SD 1.5 + LoRA（rank=8, α=16），`USE_MODEL=1` 启用 · 真实 CLIPScore · 风格锚点 CLIP 相似度 · 相对 SD 1.5 基线的 FID · GPU bs=1 的 p99 延迟 · 可选 WebP/PNG 后处理 · 可选 Dify 工作流 JSON | 切换模式时 API 与 Agent schema 保持不变 |

Phase 2 numbers not yet executed are labeled `TBD` in `outputs/EVAL_RESULTS.md`.

尚未执行的 Phase 2 指标均在 `outputs/EVAL_RESULTS.md` 中标注为 `TBD`。

---

## Responsible AI

- **Icons are not facts.** Output must not be used for diagnosis, forensics, or to claim scientific truth.  
  **图标不代表事实。** 输出不可用于诊断、取证或声称科学结论。
- **No medical or forensic claims.**  
  **不用于医疗或法证场景。**
- **No human face training data.** Phase 2 LoRA training uses only CC0 / self-drawn / curated-prompt samples; identifiable individuals are excluded.  
  **训练数据不含可识别人脸。** Phase 2 LoRA 仅使用 CC0、自绘或 curated prompt 样本。
- **Honesty tag.** Every response carries `metadata.demo_mode`; in Phase 1 the value is hard-pinned to `"placeholder_svg_no_model_call"` and a unit test enforces it.  
  **诚实标记。** 每条响应含 `demo_mode`；Phase 1 固定为 `"placeholder_svg_no_model_call"`，并由单元测试强制校验。

---

## License

MIT — see [LICENSE](LICENSE).
