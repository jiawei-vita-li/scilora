# PRD — SciLoRA: Agent-callable Scientific Icon Generator / 可被 Agent 调用的科研图标生成器

| Field / 字段 | Value / 值 |
| --- | --- |
| Version / 版本 | v1.0 |
| Status / 状态 | Phase 1 reference implementation shipped (placeholder SVG + FastAPI + agent schema + bilingual UI) · Phase 2 (SD 1.5 + LoRA + CLIP/FID eval) designed, GPU-ready / Phase 1 参考实现已上线（占位 SVG + FastAPI + Agent schema + 双语 UI）；Phase 2（SD 1.5 + LoRA + CLIP/FID 评估）已设计，GPU 环境就绪 |
| Last updated / 更新于 | 2026-05-28 |
| Related docs / 相关文档 | [PRD.md](PRD.md) (TL;DR) · [agent_tool_schema.md](agent_tool_schema.md) · [metrics.md](metrics.md) · [competitive_analysis.md](competitive_analysis.md) · [roadmap.md](roadmap.md) · [TECH_REPORT.md](TECH_REPORT.md) |

---

## 1. TL;DR / 概要

研究 / 科研团队每天需要轻量风格统一的科研图标（实验流程、产品架构、教学幻灯片、组会 demo）。**通用 SD / Midjourney 风格漂、prompt 重写要写半天；BioRender / Biorender-likes 样式贵且 API 不开放、不能被 LLM Agent 直接调用。**
Research and product teams use lightweight, style-consistent scientific icons every day (experiment workflows, product architectures, lecture slides, weekly-meeting demos). **Generic SD / Midjourney drift in style and need long prompt rewrites; BioRender-like tools are expensive, closed-API, and not callable from an LLM agent.**

**SciLoRA** 用于展示端到端生成式 AI 产品化能力：
**SciLoRA** demonstrates end-to-end generative AI productization:

- 5 domain × 4 style × 8 motif（生物 / 化学 / 物理 / AI / 工程）的**确定性 SVG renderer** + bilingual motif detection（中文 `移液枪 / 双螺旋 / 智能体` 也识别）+ prompt rewriter + per-style negative prompt + 风格一致性 / prompt adherence 代理评分；
- A deterministic SVG renderer over 5 domains × 4 styles × 8 motifs (biology / chemistry / physics / AI / engineering) + bilingual motif detection (including Chinese keywords) + prompt rewriter + per-style negative prompt + style-consistency / prompt-adherence proxy scoring;

- **FastAPI 3 端点 + Agent 工具 schema（含失败降级链）+ Streamlit ZH/EN**；
- A **3-endpoint FastAPI + agent tool schema with explicit fallback chain + bilingual Streamlit UI**;

- 每条响应强制 `demo_mode = "placeholder_svg_no_model_call"` 诚实标记，避免被误认为真模型输出；
- Every response is hard-tagged `demo_mode = "placeholder_svg_no_model_call"` so reviewers cannot mistake the placeholder for a real model output;

- 6 条 pytest 全部通过。
- 6 pytest cases, all passing.

**Phase 2** 已设计：SD 1.5 + LoRA（rank=8, α=16），用 `USE_MODEL=1` gate；CLIPScore + CLIP 风格锚相似度 + FID vs baseline；GPU bs=1 p99 延迟；可选 Dify workflow JSON。
**Phase 2** is designed: SD 1.5 + LoRA (rank=8, α=16) gated by `USE_MODEL=1`; CLIPScore + CLIP style-anchor similarity + FID vs baseline; p99 latency at GPU batch=1; optional Dify workflow JSON.

**产品边界 / Product boundary**：面向科研场景、**可自部署、支持 Agent 调用的垂直图标生成工具**；**不是** BioRender 替代品，**也不是**大众设计套件。
Positioning: a focused, self-deployable, agent-callable scientific-icon tool; **not** a BioRender replacement or a mass-market design suite.

---

## 2. Problem statement / 问题陈述

### 2.1 The job we observed / 观察到的工作

研究生 / 工程师做组会幻灯片时，要么花 30 分钟在 PPT 里手画"实验流程图标"，要么用 SD/Midjourney 输出后再人工裁剪到合适风格。痛点 / Pain points:
A grad student or engineer producing weekly-meeting slides either hand-draws "experiment workflow icons" in PPT for 30 minutes, or runs SD/Midjourney and then hand-edits the output to fit a slide style. Pain points:

- **风格漂 / Style drift**：通用模型每次输出风格不一致，PPT 视觉混乱。General models produce inconsistent style across icons.
- **Prompt 长 / Long prompts**：生成"分子结构 + 极简线稿"要写一长串 prompt，新人不会。Producing "molecule + minimal lineart" needs a long prompt that new users can't write.
- **不可调 / Closed API**：BioRender 美但贵且不开放 API，无法被 LLM Agent 集成。BioRender is closed and not callable by an LLM agent.
- **质量门槛 / Quality bar invisible**：生成完不知道"是否符合 brand 风格" — 没有可量化的反馈环。No quantitative feedback on whether the output matches your brand style.

### 2.2 Why current tools don't solve it / 为什么现有工具不行

| Tool / 工具 | Gap / 缺口 |
| --- | --- |
| SD / Midjourney (general) | Style drift + long prompt + closed-output quality / 风格漂 + prompt 长 + 输出质量无量化 |
| BioRender / Biorender-likes | Expensive, closed API, not agent-callable / 贵、API 封闭、不能被 Agent 调用 |
| Designer tools (Figma + manual) / 设计工具 | No automation; doesn't fit a research-velocity loop / 无自动化，不适合研究速率 |
| Off-the-shelf SD LoRA repos / 现成 LoRA 仓库 | Code, not product; no scoring, no agent contract, no API / 是代码不是产品，无评分/契约/API |

### 2.3 Hypothesis / 核心假设

一个 (a) **域 + 风格**双轴可控、(b) **一行 prompt → 一张 icon**、(c) **API + Agent schema** 可被 LLM 调用、(d) **风格一致性 + prompt adherence** 自评分的工具，会比通用 SD 更适合科研图标场景，并能作为「end-to-end generative AI 产品化」的简历证据。
A tool that is (a) controllable by domain × style, (b) one-line-prompt → one icon, (c) callable by an agent via a documented schema, and (d) self-scores style-consistency + prompt-adherence will outperform generic SD for the science-icon scenario and demonstrate end-to-end generative AI productization in a self-deployable form.

---

## 3. Target users / 目标用户

| Persona / 用户画像 | Job to be done / 待办任务 | Success criterion / 成功标准 |
| --- | --- | --- |
| **Researcher / grad student / 研究生** | Slide-ready icons in seconds / 几秒出可放进幻灯片的 icon | Single endpoint call returns icon + style score / 单次调用返回 icon + 风格分 |
| **Product/eng team building agent demos / 做 agent demo 的产品/工程** | Tool the agent can call with structured args / 给 agent 用的结构化工具 | Tool schema in their LLM stack works on first try / 工具 schema 直接装上能跑 |
| **Educator / 教师 / 培训** | Consistent visuals across 50-slide deck / 50 页幻灯片视觉统一 | Style consistency score ≥ threshold / 风格一致性 ≥ 阈值 |
| **Self-host SMB team / 自部署中小团队** | Deployable behind firewall / 私有部署 | Single `docker run` deploy / 一行 docker 部署 |

非目标用户（明确排除）：
Non-users (deliberately):

- BioRender / Canva 风格的大众设计师。Mass-market designers using BioRender / Canva.
- 需要 100+ 风格库的 enterprise creative team。Enterprise creative teams needing 100+ styles.
- 任何需要照片级真实的应用。Any photo-realism use case.

---

## 4. User stories / 用户故事

### 4.1 Researcher — "Slide-ready icon" / 研究生 — 即用 icon

> *作为研究生，我希望在 chat 里写"organic chemistry, retrosynthesis arrow, lab notebook sketch style"，3 秒内拿到一张可贴幻灯片的 icon + 一个风格分数，让我决定"够了 / 再试一个"。*
> *As a grad student, I type "organic chemistry, retrosynthesis arrow, lab notebook sketch style" in chat and within 3 seconds get a slide-ready icon plus a style score so I can decide "good enough / regenerate".*

Acceptance / 验收：
- 端到端 latency 目标 ≤ 3 s（Phase 2）。End-to-end latency target ≤ 3 s in Phase 2.
- 响应含 `style_consistency_score` 与 `prompt_adherence_score`。Response carries the two proxy scores.
- 风格切换 selector 立即重渲（Phase 1 已有）。Style switch re-renders instantly (already in Phase 1).

### 4.2 Agent-stack PM — "LLM-callable tool" / Agent 产品 PM — 给 LLM 用的工具

> *作为给 LLM 加工具的产品 PM，我希望一个稳定的 schema（参数名、值集合、错误降级链），让我可以在 prompt 里直接放，不用每次跟一份口头说明。*
> *As a PM giving an LLM new tools, I want a stable schema (param names, value enums, error fallback chain) I can paste into a prompt — no verbal hand-off needed.*

Acceptance / 验收：
- `docs/agent_tool_schema.md` 文档化 `generate_scientific_icon(prompt, domain, style, motif?)`。`docs/agent_tool_schema.md` documents the function signature.
- 错误降级链显式：`unknown_motif → placeholder_motif + warning`、`api_timeout → cached_icon_or_null`。Fallback chain is explicit.
- OpenAI function-calling 风格示例 + Dify 工具 import 示例。Examples for OpenAI function-calling + Dify import.

### 4.3 Educator — "50-slide consistency" / 教师 — 50 页统一

> *作为讲师，我做 50 页幻灯片，希望同一 style 下生成的所有 icon 视觉一致，不会一张细线稿、一张水彩。*
> *As a lecturer producing 50 slides, I want every icon generated under the same `style` to be visually consistent — no mix of thin lineart and watercolor.*

Acceptance / 验收：
- per-style negative prompt 屏蔽不一致 motif。Per-style negative prompts block off-style motifs.
- Phase 2 引入 CLIP 风格锚相似度（同 style 同 anchor）。Phase 2 adds CLIP style-anchor similarity.

### 4.4 SMB PM — "Behind firewall" / 中小团队 PM — 私有部署

> *作为内网项目 PM，希望一键 docker run 把它装在内网，agent 在内网调用，避免数据出网。*
> *As a PM running an internal project, I want a single `docker run` to put it behind the firewall, agent calls stay internal, no data egress.*

Acceptance / 验收：
- 提供 `Dockerfile`（Phase 2 交付）。Dockerfile in Phase 2.
- 不外发任何 telemetry（仅本地日志）。No outbound telemetry; local logs only.

---

## 5. Use scenarios / 使用场景

### 5.1 Scenario A — "Streamlit demo" (Phase 1 shipped) / 场景 A — Streamlit demo（已上线）

1. 用户打开 Streamlit，选 domain × style，输入 motif（"pipette"、"双螺旋"、"agent" 等）。User picks domain × style + types a motif.
2. UI 调用 `generate_icon(...)` → 渲染占位 SVG + 风格一致性分 + prompt adherence 分。UI calls `generate_icon(...)` → renders placeholder SVG + the two proxy scores.
3. 响应卡上 `demo_mode = "placeholder_svg_no_model_call"` 明确写在角标。Card surfaces `demo_mode`.
4. 中英可切。Bilingual.

### 5.2 Scenario B — "FastAPI from curl / agent" (Phase 1 shipped) / 场景 B — FastAPI 直接调用（已上线）

```bash
curl -X POST http://localhost:8000/generate_icon \
  -H "Content-Type: application/json" \
  -d '{"prompt":"DNA helix, biology, minimal-lineart","style":"minimal-lineart","domain":"biology"}'
```
返回 JSON 含 `svg`、`rewritten_prompt`、`scores`、`metadata.demo_mode`。
Returns JSON with `svg`, `rewritten_prompt`, `scores`, `metadata.demo_mode`.

### 5.3 Scenario C — "Phase 2: real LoRA generation" (planned) / 场景 C — Phase 2 真 LoRA 生成（计划）

1. 设环境变量 `USE_MODEL=1`。Set `USE_MODEL=1`.
2. 后端切换到 SD 1.5 + LoRA（rank=8, α=16）；返回 PNG / WebP。Backend switches to SD 1.5 + LoRA.
3. 响应含真 CLIPScore + 真 CLIP 风格锚相似度（替代 Phase 1 代理分）。Response carries real CLIPScore + real anchor similarity.
4. Optional Dify workflow JSON 让 PM 一键 import。Optional Dify workflow JSON.

---

## 6. Product principles / 产品原则

1. **诚实标 demo_mode / Honest `demo_mode` tag.** 用户永远知道现在拿到的是 placeholder 还是真生成。Reviewers always know whether they are looking at placeholder or real output.
2. **API 优先 / API-first.** Streamlit 是 UI，FastAPI 是产品 — 任何 UI 操作背后都是稳定 API。Streamlit is a UI; FastAPI is the product.
3. **Agent 可调用 / Agent-callable as a constraint.** schema 不变才能被 LLM 复用；schema 改 = 破坏调用方。Schema stability is a product invariant.
4. **风格一致性可量化 / Style consistency is measurable.** Phase 1 用代理分，Phase 2 用 CLIP 风格锚 — 都暴露到响应字段。Phase 1 proxy scores; Phase 2 CLIP anchor — both surfaced.
5. **域明确不溢 / Stay vertical.** 5 域 + 4 风格已经够支撑产品叙事，**不**扩成大众设计。Five domains × four styles is enough; refuse to become a mass-market design suite.

---

## 7. MVP scope / MVP 范围

### 7.1 In scope (Phase 1 — shipped) / Phase 1 已上线

- 5 域 × 4 风格 × 8 motif 的确定性 SVG renderer。Deterministic SVG renderer over the 5×4×8 grid.
- 双语 motif 识别（含中文 `移液枪 / 双螺旋 / 智能体 / 神经网络 / 齿轮 / 化学瓶 / 原子 / 卫星`）。Bilingual motif detection.
- Prompt rewriter（接受自由 prompt → 拆解 domain + style + motif → 输出规范化 prompt）。Prompt rewriter.
- Per-style negative prompt（数据驱动，写在 generator 里）。Per-style negative prompt baked into the generator.
- 风格一致性代理分 + prompt adherence 代理分（确定性，可单测）。Deterministic proxy scores.
- FastAPI 3 端点：`POST /generate_icon`、`GET /list_styles`、`GET /list_domains`。Three FastAPI endpoints.
- Agent 工具 schema（OpenAI function-calling + Dify 兼容），含失败降级链。Agent tool schema with explicit fallback chain.
- Streamlit ZH/EN UI。Bilingual UI.
- 6 条 pytest，覆盖：未知 motif 降级、风格切换重渲、scores 范围、metadata `demo_mode` 强制、双语 motif、API 入参校验。Six pytest cases covering the above.

### 7.2 In scope (Phase 2 — designed, GPU-ready) / Phase 2 已设计，GPU 环境就绪

- SD 1.5 base + LoRA adapters（rank=8, α=16），gated by `USE_MODEL=1`。SD 1.5 + LoRA gated by env var.
- 真 CLIPScore（prompt × image）+ 真 CLIP 风格锚相似度 + FID vs SD-1.5 baseline。Real CLIPScore + anchor similarity + FID baseline.
- GPU bs=1 p99 延迟。p99 latency at bs=1.
- 可选 WebP / PNG 后处理。Optional WebP / PNG post.
- 可选 Dify workflow JSON（PM 一键 import）。Optional Dify JSON.

### 7.3 Out of scope (explicit non-goals) / 明确非目标

- 替代 BioRender。BioRender replacement.
- 大众设计工具（Canva / Figma）。Mass-market design.
- 照片级真实。Photorealism.
- 视频生成。Video generation.
- 多用户 SaaS 计费。Multi-tenant SaaS billing.

---

## 8. Functional requirements / 功能需求

| # | Requirement / 需求 | Priority / 优先级 | Phase |
| --- | --- | --- | --- |
| FR-1 | `POST /generate_icon(prompt, domain, style, motif?)` returns SVG + scores + demo_mode / 三端点之一返回上述字段 | P0 | 1 ✓ |
| FR-2 | `GET /list_styles` and `GET /list_domains` return enums / 列举端点 | P0 | 1 ✓ |
| FR-3 | Bilingual motif detection (EN + ZH keywords) / 中英 motif 识别 | P0 | 1 ✓ |
| FR-4 | Prompt rewriter normalizes free-form input / Prompt rewriter | P0 | 1 ✓ |
| FR-5 | Per-style negative prompt baked-in / 每风格的 negative prompt | P0 | 1 ✓ |
| FR-6 | Deterministic style-consistency + prompt-adherence proxy scores / 代理分 | P0 | 1 ✓ |
| FR-7 | Every response carries `metadata.demo_mode` / 每条响应带 demo_mode | P0 | 1 ✓ |
| FR-8 | Unknown motif → placeholder_motif + warning, never crash / 未知 motif 不崩溃 | P0 | 1 ✓ |
| FR-9 | Streamlit ZH/EN UI / 中英 UI | P2 | 1 ✓ |
| FR-10 | Agent tool schema doc with OpenAI + Dify examples / Agent 工具 schema 含示例 | P0 | 1 ✓ |
| FR-11 | SD 1.5 + LoRA gated by `USE_MODEL=1` / SD+LoRA 由环境变量 gate | P0 | 2 |
| FR-12 | Real CLIPScore + CLIP anchor similarity / 真 CLIP 分 | P0 | 2 |
| FR-13 | FID vs SD-1.5 baseline / FID 基线对比 | P1 | 2 |
| FR-14 | p99 latency benchmark at bs=1 / p99 延迟基准 | P1 | 2 |
| FR-15 | Dockerfile for behind-firewall deploy / 私有部署 Dockerfile | P2 | 2 |
| FR-16 | Optional Dify workflow JSON / 可选 Dify JSON | P2 | 2 |

---

## 9. UX & interaction flow / 体验与交互

### 9.1 Streamlit layout / Streamlit 布局

```
┌──────────────────────────────────────────────────────────────────────┐
│ Sidebar: language toggle · domain enum · style enum                  │
├──────────────────────────────────────────────────────────────────────┤
│ Header: "SciLoRA — Scientific Icon Generator"                        │
│ Banner: "Phase 1 demo — placeholder SVG, not a real model call"      │
│ Input: free-form prompt · optional motif override                    │
│ Output card:                                                         │
│   - rewritten_prompt (after prompt rewriter)                         │
│   - rendered SVG                                                     │
│   - style_consistency_score / prompt_adherence_score (proxy)         │
│   - metadata.demo_mode = "placeholder_svg_no_model_call"             │
└──────────────────────────────────────────────────────────────────────┘
```

### 9.2 Trust micro-interactions / 信任微交互

- 顶部 banner 永久写明 placeholder。Top banner permanently labels the demo.
- 响应卡上 `demo_mode` 标在角标。`demo_mode` is corner-tagged on the card.
- 未知 motif 时显式提示 `placeholder_motif used`，不让人误以为模型「神奇匹配」。Unknown motif surfaces `placeholder_motif` warning, never silent.

### 9.3 Phase 2 additions / Phase 2 增量

- 真生成模式 banner 切到 "SD 1.5 + LoRA"。Banner switches when `USE_MODEL=1`.
- `metadata.model_id`、`metadata.lora_rank`、`metadata.latency_ms` 写入响应。Real `model_id`, `lora_rank`, `latency_ms` written into metadata.
- 风格锚相似度 visualized 为雷达图（可选）。Optional anchor radar.

---

## 10. Data model / 数据模型

Pydantic（`backend/schemas.py`），见 `agent_tool_schema.md` 为 Agent 视角的契约镜像。
Pydantic in `backend/schemas.py`; `agent_tool_schema.md` mirrors it for agents.

| Type / 类型 | Key fields / 关键字段 | Notes / 备注 |
| --- | --- | --- |
| `IconRequest` | prompt · domain · style · motif? · seed? | Pydantic-validated enums |
| `IconResponse` | svg · rewritten_prompt · scores · metadata | Always returns `demo_mode` |
| `Scores` | style_consistency · prompt_adherence | Bounded [0, 1] in Phase 1 |
| `Metadata` | demo_mode · domain · style · motif · used_negative_prompt | Phase 2 adds `model_id`, `lora_rank`, `latency_ms` |

Phase 2 在 `IconResponse.metadata` 扩展字段（model_id / lora_rank / latency_ms）；旧字段保留，向后兼容。
Phase 2 extends `IconResponse.metadata` without breaking existing fields — backward-compatible.

---

## 11. Success metrics / 成功指标

### 11.1 North star / 北极星

**用户输入 → 拿到 slide-ready icon 的中位时间 ≤ 3 秒**（Phase 2 目标，GPU bs=1）。
**Median time from prompt to slide-ready icon ≤ 3 s** (Phase 2, GPU bs=1).
Phase 1 参考代理：本地 Streamlit 端到端 < 1 秒。Phase 1 proxy: local Streamlit end-to-end < 1 s.

### 11.2 Quality / 质量

| Metric / 指标 | Definition / 定义 | Phase 1 evidence / Phase 1 证据 | Phase 2 target / Phase 2 目标 |
| --- | --- | --- | --- |
| Style consistency score | Phase 1 proxy: dominant-style cue match; Phase 2: CLIP anchor cos sim / Phase 1 主导风格 cue 匹配；Phase 2 CLIP 锚相似度 | Asserted in `test_style_consistency_score_in_range` / 测试断言范围 | ≥ 0.75 mean |
| Prompt adherence | Phase 1 proxy: motif × domain × style coverage; Phase 2: CLIPScore(prompt, image) / Phase 1 motif+domain+style 覆盖；Phase 2 CLIPScore | Asserted in `test_prompt_adherence_score_in_range` / 测试断言范围 | ≥ 0.30 mean (CLIPScore scale) |
| FID vs SD 1.5 baseline | Lower is better in same prompt set / 同 prompt 集 FID 更低 | — | TBD |
| p99 latency (GPU bs=1) | End-to-end / 端到端 | — | ≤ 3 s |

### 11.3 Reliability / 可靠性

- 未知 motif 不崩溃，返回 placeholder + warning（断言）。Unknown motif never crashes — asserted.
- API 入参校验：非法 domain / style 返回 422 + 可读消息。Invalid enum returns 422 + readable message.
- 每条响应必含 `demo_mode`（断言）。Every response has `demo_mode` — asserted.

### 11.4 Adoption / 采用（Phase 2 启动后）

- Time-to-first-icon < 5 min from clone（含模型下载）。Time-to-first-icon < 5 min from clone (including model download).
- Agent 集成成功率（Dify import + 1 次 generate）≥ 90% on first try。Agent-integration first-try success ≥ 90%.

完整公式 / 事件设计：`docs/metrics.md`。Full prose: `docs/metrics.md`.

---

## 12. Competitive analysis (summary) / 竞品分析（摘要）

| Product / category / 产品/品类 | Strength / 优势 | Gap vs us / 与我们的差距 |
| --- | --- | --- |
| BioRender | Beautiful brand-curated icons / 美且统一 | Expensive, closed API, not agent-callable / 贵、API 封闭、不能被 Agent 调用 |
| Generic SD / Midjourney | Strong general generation / 通用生成强 | Style drift, long prompts, no API quality scoring / 风格漂、prompt 长、无质量评分 |
| Off-the-shelf LoRA repos / 现成 LoRA | Adapter idea exists in open-source / 开源里有 adapter 思路 | Code, not product; no API + agent contract + scoring / 是代码不是产品 |
| Canva / Figma plugins / Canva Figma 插件 | Designer-friendly / 设计师友好 | No agent contract; not vertical to science / 无 Agent 契约，非科研垂直 |
| BlueWillow / Lexica | Free SD frontends / 免费 SD 前端 | Same as generic SD / 与通用 SD 同病 |

完整对比与差异化：`docs/competitive_analysis.md`。Full: `docs/competitive_analysis.md`.

---

## 13. Responsible AI / 负责任 AI

- **No medical / forensic claims / 不医疗不法证**：图标不可用于诊断、法证、学术声明真值。Icons must not be used for diagnosis, forensics, or factual scientific claims.
- **No human face training data / 不训练人脸**：LoRA 数据集排除可识别个体。LoRA dataset excludes identifiable individuals.
- **Licensing-clean / 许可证清洁**：Phase 2 LoRA 训练集只用 CC0 / 自绘 / 受控 prompt 生成的样本。Phase 2 LoRA training set uses only CC0 / self-drawn / curated-prompt samples.
- **Demo mode honesty / 诚实标记**：Phase 1 强制 `demo_mode = "placeholder_svg_no_model_call"`。Phase 1 hard-tags `demo_mode`.
- **No misleading provenance / 不冒充作者**：metadata 永远暴露 `model_id` 与 `domain/style/motif`。Metadata always exposes provenance.

---

## 14. Risks & mitigations / 风险与缓解

| Risk / 风险 | Likelihood / 概率 | Impact / 影响 | Mitigation / 缓解 |
| --- | --- | --- | --- |
| Reviewer mistakes placeholder for real model / 评审者可能将占位输出误认为真实模型 | High (Phase 1) / Phase 1 高 | High / 高 | `demo_mode` hard-tag + banner + README "Phase 1/2" 区分 / 响应强制标记 `demo_mode`、界面提示与 README 阶段说明 |
| LoRA training set licensing / LoRA 训练集许可 | Medium / 中 | High / 高 | CC0 / self-drawn / curated; manifest 公开 / 数据清单公开 |
| User uses output to claim scientific truth / 用户拿输出当科学事实 | Medium / 中 | Medium / 中 | "Icons not facts" disclaimer in README + UI / README 与 UI 显示 |
| Style anchor over-fits / 风格锚过拟合 | Medium / 中 | Medium / 中 | Phase 2 multi-anchor + ablation / Phase 2 多锚 + 消融 |
| Confused with BioRender / 与 BioRender 混淆 | Low / 低 | High / 高 | "Not BioRender" stated in PRD + competitive table + README / 多处声明 |
| GPU latency above 3 s / GPU 延迟超 3 s | Medium / 中 | Medium / 中 | int8 / fp16 inference; small image (512²) / 小图 + 半精 |

---

## 15. Roadmap / 路线图

| Version / 版本 | Scope / 范围 | Status / 状态 |
| --- | --- | --- |
| **V0** Reference MVP / 参考实现 | Placeholder SVG · FastAPI · agent schema · Streamlit ZH/EN · 6 tests / 占位 SVG + FastAPI + Agent schema + 双语 UI + 6 测试 | ✅ Shipped (Phase 1) / 已上线 |
| **V1** Real LoRA / 真 LoRA | SD 1.5 + LoRA(rank=8, α=16) gated by `USE_MODEL=1` · CLIPScore · anchor sim · FID | 🛠 Phase 2 (GPU-ready) / 就绪 |
| **V2** Latency + post-processing / 延迟与后处理 | bs=1 p99 · WebP / PNG · int8 / fp16 / bs=1 p99 + 后处理 | Planned / 计划 |
| **V3** Agent ecosystem / 生态 | Dify workflow JSON · LangChain tool wrapper · OpenAI function-calling spec | Planned / 计划 |
| **V4** Self-deploy + governance / 自部署与治理 | Dockerfile · audit log · per-tenant style anchor / Dockerfile + 审计日志 + 租户风格锚 | Planned / 计划 |

完整 roadmap：`docs/roadmap.md`。Full: `docs/roadmap.md`.

---

## 16. Open questions / 开放问题

| # | Question / 问题 | Owner / 负责人 | Target resolution / 解决时点 |
| --- | --- | --- | --- |
| Q1 | Should LoRA be per-style or per-domain? / LoRA 按风格还是按域 | Eng | Phase 2 ablation / Phase 2 消融 |
| Q2 | Is CLIP anchor enough or should we fine-tune a style classifier? / CLIP 锚是否够，还是要单独 finetune 风格分类器 | Eng | Phase 2 |
| Q3 | Do we need WebP / PNG path or stay SVG-first? / 是否需要 WebP/PNG 路径 | PM | Phase 2 user feedback / Phase 2 用户反馈 |
| Q4 | What's the right pricing if commercialized later? / 后续若商业化的定价 | PM | Post-Phase 2 / Phase 2 之后 |

---

## 17. Appendix — glossary / 附录 — 词汇表

| Term / 术语 | Meaning / 含义 |
| --- | --- |
| Motif | Salient object in the icon (`pipette`, `helix`, `agent`, etc.) / icon 的核心物（移液枪、螺旋、智能体等） |
| Domain / 域 | One of `biology / chemistry / physics / ai / engineering` |
| Style / 风格 | One of `minimal-lineart / flat-color / lab-notebook-sketch / blueprint` (or your chosen 4) |
| Anchor / 锚 | A canonical image (or embedding) representing a style in CLIP space (Phase 2) / CLIP 空间中代表某风格的标准图像（Phase 2） |
| Placeholder SVG / 占位 SVG | Deterministic SVG used in Phase 1; always tagged `demo_mode` / Phase 1 用的确定性 SVG，永远带 `demo_mode` |
| LoRA | Low-rank adaptation of SD weights; rank=8, α=16 / SD 权重的低秩适配 |
| `demo_mode` | Mandatory metadata field; `"placeholder_svg_no_model_call"` in Phase 1 / 必填元数据字段，Phase 1 固定为该值 |
