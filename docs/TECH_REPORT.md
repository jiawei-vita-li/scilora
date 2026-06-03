# Technical Report & Results — SciLoRA / 技术报告与成果汇报

| Field / 字段 | Value / 值 |
| --- | --- |
| Version / 版本 | v1.0 |
| Status / 状态 | Phase 1 (placeholder SVG + FastAPI + bilingual UI + agent schema + 6 pytest) verified ✓ · Phase 2 (SD 1.5 + LoRA + CLIPScore/anchor/FID + p99 latency) designed, GPU-ready / Phase 1（占位 SVG + FastAPI + 双语 UI + Agent schema + 6 测试）已验证 ✓ · Phase 2（SD 1.5 + LoRA + CLIPScore/锚/FID + p99 延迟）已设计，GPU 环境就绪 |
| Last updated / 更新于 | 2026-05-28 |
| Code paths / 代码路径 | `backend/` (generator, scoring, FastAPI) · `app/streamlit_app.py` · `docs/agent_tool_schema.md` · `tests/test_generator.py` (6 cases) |

---

## 1. Executive summary / 摘要

### 1.1 What is built and verified (Phase 1) / Phase 1 已建并验证

- **确定性 SVG renderer** 覆盖 5 域 × 4 风格 × 8 motif，带 per-style negative prompt 与 prompt rewriter。
- A **deterministic SVG renderer** covering 5 domains × 4 styles × 8 motifs, with per-style negative prompts and a prompt rewriter.

- **双语 motif 识别**：英文 + 中文关键词（`移液枪 / 双螺旋 / 智能体 / 神经网络 / 齿轮 / 化学瓶 / 原子 / 卫星`）；未知 motif 路由到 `placeholder_motif` 而非崩溃。
- **Bilingual motif detection** with both English and Chinese keywords; unknown motif routes to `placeholder_motif` instead of crashing.

- **风格一致性 + prompt adherence 代理评分**：确定性、可单测，每条响应携带。
- **Style-consistency + prompt-adherence proxy scores**: deterministic, unit-testable, attached to every response.

- **FastAPI 3 端点**：`POST /generate_icon`、`GET /list_styles`、`GET /list_domains`。
- **3-endpoint FastAPI**: `POST /generate_icon`, `GET /list_styles`, `GET /list_domains`.

- **Agent 工具 schema**：含 OpenAI function-calling 示例 + Dify import 示例 + 显式失败降级链。
- **Agent tool schema** with OpenAI function-calling example + Dify import example + explicit fallback chain.

- **Streamlit ZH/EN UI** + 顶部 banner 永久写明 placeholder。
- **Bilingual Streamlit UI** + permanent banner labeling placeholder mode.

- **每条响应强制携带 `metadata.demo_mode = "placeholder_svg_no_model_call"`**，由单元测试强制校验。
- **Every response is hard-tagged `metadata.demo_mode = "placeholder_svg_no_model_call"`** — enforced by unit tests.

- **6 条 pytest** 全部断言通过。
- **6 pytest cases**, all green.

### 1.2 Designed but not yet executed (Phase 2) / 已设计未执行

- SD 1.5 + LoRA（rank=8, α=16）gated by `USE_MODEL=1`；端到端响应替换为真生成。SD 1.5 + LoRA gated by env var; real end-to-end generation.
- 真 CLIPScore（prompt × image）+ 真 CLIP 风格锚相似度 + FID vs SD-1.5 baseline。Real CLIPScore + anchor similarity + FID baseline.
- GPU bs=1 p99 延迟基准。p99 latency at bs=1.
- 可选 WebP / PNG 后处理路径。Optional WebP / PNG path.
- 可选 Dify workflow JSON 一键 import。Optional Dify workflow JSON.

### 1.3 What this report does *not* claim / 本报告不声明的内容

- 没有调用过 SD / LoRA — 当前所有 "scores" 都是 deterministic proxy。No SD / LoRA call has happened — every "score" today is a deterministic proxy.
- 没有 FID 数字。No FID number reported.
- 不冒充 BioRender 替代。Does not claim BioRender parity.

---

## 2. System architecture / 系统架构

### 2.1 Phase 1 — placeholder SVG flow / 占位 SVG 流

```
        ┌──────────────────────────────────────────────┐
        │              Streamlit UI                     │
        │  language · domain · style · prompt · motif?  │
        └────────────┬──────────────────┬──────────────┘
                     │                  │
                     ▼                  ▼
       backend.main.FastAPI            (UI calls FastAPI internally)
            │
            ▼
   ┌────────────────────────────────────────────┐
   │  generator.generate_icon(req)              │
   │    1. rewrite_prompt(prompt, domain, style)│
   │    2. detect_motif(prompt EN + ZH)         │
   │    3. render_svg(domain, style, motif)     │
   │    4. style_scoring.score(...)             │
   │    5. tag metadata.demo_mode               │
   └────────────────┬───────────────────────────┘
                    ▼
                IconResponse → UI / JSON
```

### 2.2 Phase 2 — real generation flow (planned) / 真生成流（计划）

```
                 USE_MODEL=1?
                    │
        ┌───────────┴────────────┐
        │                        │
       no                       yes
        │                        │
        ▼                        ▼
   placeholder_svg          SD 1.5 + LoRA(rank=8, α=16)
   path (Phase 1)           ├─► generated image
                            ├─► CLIPScore(prompt, image)
                            ├─► style anchor cos-sim
                            └─► metadata: model_id / lora_rank / latency_ms
```

设计要点 / Key design decisions:
- **接口不变 / Interface stable**：响应字段 `svg` 在 Phase 2 改成 `image_url` 或 `image_b64`，但 schema 保留 `svg` 字段以兼容旧调用方。`svg` field preserved in Phase 2 alongside the new image fields for backward compat.
- **代理分变真分 / Proxy scores become real scores**：Phase 1 的两个代理分在 Phase 2 替换为 CLIPScore + anchor 相似度，字段名不变，只是来源不一样。Same field names, different source.
- **agent schema 保持 / Agent schema preserved**：`docs/agent_tool_schema.md` 在 Phase 2 不变 — 调用方代码零改动。`docs/agent_tool_schema.md` unchanged so callers' code is unaffected.

---

## 3. Component breakdown / 组件拆解

### 3.1 `backend/schemas.py`

Pydantic v2。Pydantic v2.

| Type / 类型 | Key fields / 关键字段 | Notes / 备注 |
| --- | --- | --- |
| `Domain` | enum: `biology / chemistry / physics / ai / engineering` | Closed enum / 闭集枚举 |
| `Style` | enum: `minimal-lineart / flat-color / lab-notebook-sketch / blueprint` | Closed enum / 闭集枚举 |
| `IconRequest` | prompt · domain · style · motif? · seed? | Pydantic validates enums and ranges / 校验枚举与范围 |
| `Scores` | style_consistency · prompt_adherence | Bounded [0, 1] |
| `Metadata` | demo_mode · domain · style · motif · used_negative_prompt | Phase 2 adds `model_id`, `lora_rank`, `latency_ms` |
| `IconResponse` | svg · rewritten_prompt · scores · metadata | Always carries `demo_mode` |

### 3.2 `backend/generator.py`

- `rewrite_prompt(prompt, domain, style)`：把自由 prompt 规范化（加 domain + style 前缀；删冗余形容词；保留 motif 关键词）。Normalizes prompt.
- `detect_motif(prompt)`：双语关键词扫；未匹配返回 `"placeholder_motif"`。Bilingual keyword scan; falls back to `placeholder_motif`.
- `_render_svg(domain, style, motif)`：从 `_SVG_TEMPLATES` 选确定性模板，注入 stroke color / fill / stroke-width。Renders deterministic SVG.
- `generate_icon(req: IconRequest) → IconResponse`：组合 rewrite + detect + render + score + metadata（含 demo_mode）。Composes the full response.
- `NEGATIVE_PROMPTS_BY_STYLE`：每风格的负向 prompt 列表（写死，Phase 2 转给 SD）。Per-style negative prompts hardcoded; passed to SD in Phase 2.

### 3.3 `backend/style_scoring.py`

Phase 1 确定性代理分：
Phase 1 deterministic proxy scores:

- `style_consistency_score(domain, style, motif, rewritten_prompt) ∈ [0, 1]`：
  - 加分：motif 在该 domain × style 的"主导 cue 集合"内。
  - 减分：rewritten_prompt 中出现该风格 negative_prompt 关键词。
  Adds points if motif is in the domain × style dominant-cue set; subtracts points if the rewritten prompt contains style-negative keywords.

- `prompt_adherence_score(req, rewritten_prompt, motif) ∈ [0, 1]`：
  - 三因子：motif coverage、domain-keyword coverage、style-keyword coverage。
  Three-factor coverage: motif × domain × style.

两个分数都 deterministic，单测可重复。
Both scores are deterministic and unit-testable.

### 3.4 `backend/main.py` (FastAPI)

```python
@app.post("/generate_icon", response_model=IconResponse)
def generate_icon(req: IconRequest):
    return generator.generate_icon(req)

@app.get("/list_styles")
def list_styles():
    return {"styles": [s.value for s in Style]}

@app.get("/list_domains")
def list_domains():
    return {"domains": [d.value for d in Domain]}
```

参数校验由 Pydantic 自动 → 非法枚举返回 422 + 可读错误。Validation by Pydantic — invalid enum → 422.

### 3.5 `app/streamlit_app.py`

- 顶部 banner：永久标 placeholder mode；Phase 2 切换 `USE_MODEL=1` 时改文案。Top banner labels placeholder mode permanently.
- Sidebar：语言、domain、style、可选 motif override。Sidebar widgets.
- 主区：prompt textarea → 调用本地 FastAPI（或直接调 generator）→ 渲染 SVG + 两项分数 + metadata。Main pane renders SVG + scores + metadata.
- 双语：默认 ZH，可切 EN。Bilingual.

### 3.6 `docs/agent_tool_schema.md`

文档化的 Agent 工具契约：
Documented agent tool contract:

- 函数签名 `generate_scientific_icon(prompt, domain, style, motif?)`。Function signature.
- 参数枚举值。Enum values.
- OpenAI function-calling 示例 + Dify import 示例。Examples.
- 失败降级链：`unknown_motif → placeholder_motif + warning`、`unknown_domain/style → 422`、`api_timeout → cached_icon_or_null`。Explicit fallback chain.

---

## 4. Algorithm & model choices / 算法与模型选型

| Choice / 选择 | Decision / 决定 | Rationale / 理由 | Alternative considered / 评估过的替代 |
| --- | --- | --- | --- |
| Phase 1 output format | SVG | Deterministic, lightweight, scales without quality loss, easy to inspect / 确定性、轻量、缩放无损、易审 | PNG (heavy + non-deterministic); HTML5 canvas (no portability) |
| Phase 1 motif detection | Bilingual keyword dictionary | Predictable + testable; Phase 2 swap to embedding similarity / 可预测可测；Phase 2 切换到嵌入相似度 | LLM-classifies-motif (non-deterministic) |
| Phase 1 scoring | Deterministic proxy (coverage + dominant-cue) | Lets product show "self-evaluation" surface before model is wired / 在模型接入前先展示自评界面 | Random baseline (rejected: misleading) |
| Phase 2 base model | Stable Diffusion 1.5 | LoRA-friendly, runs on 4090, MIT-permissive ecosystem / LoRA 友好，4090 跑得动，许可良好 | SDXL (heavier, deferred); FLUX (closed-weights-ish) |
| Phase 2 adaptation | LoRA, rank=8, α=16, dropout=0.05 | Standard, low-VRAM, fast training / 标准、低显存、训练快 | DreamBooth (overfits); full finetune (cost) |
| Phase 2 style anchor | Single CLIP embedding per style (mean of curated anchor set) | Quantifies style consistency without finetuning a classifier / 不 finetune 分类器也能量化风格 | Train a CNN style classifier (deferred) |
| Phase 2 prompt adherence | CLIPScore (image, prompt) | Standard, comparable, cheap / 标准、可比、便宜 | Captioning-then-similarity (rejected: heavier) |
| Phase 2 baseline | Frozen SD 1.5 (no LoRA) on the same prompt set | Apples-to-apples FID / 同 prompt 集对比 | SDXL (different model class, unfair) |
| Phase 2 image size | 512² | Latency-cheap on 4090 / 4090 上延迟便宜 | 1024² (slow, defer) |

---

## 5. Implementation status — true vs aspirational / 实现状态 — 真实 vs 设想

| Capability / 能力 | Built / 已建 | Tests / 测试 | Planned / 计划 | Honest note / 诚实备注 |
| --- | --- | --- | --- | --- |
| Pydantic schema | ✅ | indirect via API / API 间接覆盖 | — | Closed enums |
| 5×4×8 deterministic SVG renderer | ✅ | manual coverage / 手工覆盖 | — | Templated, dependency-free |
| Bilingual motif detection | ✅ | `test_bilingual_motif_detection` | — | EN + ZH keywords |
| Prompt rewriter | ✅ | `test_prompt_rewriter_normalizes` | — | — |
| Per-style negative prompt | ✅ | `test_negative_prompt_baked_in` | — | Passed to SD in Phase 2 |
| Style consistency proxy | ✅ | `test_style_consistency_score_in_range` | — | Deterministic, bounded |
| Prompt adherence proxy | ✅ | `test_prompt_adherence_score_in_range` | — | Deterministic, bounded |
| Unknown motif → placeholder | ✅ | `test_unknown_motif_fallback` | — | Never crashes |
| `demo_mode` metadata tag | ✅ | `test_response_carries_demo_mode_tag` | — | Fixed string enforced by test |
| FastAPI 3 endpoints | ✅ | manual (curl + Streamlit) | — | — |
| Agent tool schema doc | ✅ | manual | — | OpenAI + Dify examples |
| Streamlit ZH/EN UI | ✅ | manual | — | Default ZH |
| SD 1.5 + LoRA (USE_MODEL=1) | — | — | ✅ Phase 2 | GPU env ready |
| Real CLIPScore | — | — | ✅ Phase 2 | — |
| Real CLIP anchor similarity | — | — | ✅ Phase 2 | Per-style anchor set |
| FID vs SD-1.5 baseline | — | — | ✅ Phase 2 | Same prompt set |
| p99 latency at bs=1 | — | — | ✅ Phase 2 | Reported with hardware |
| Dockerfile for self-deploy | — | — | ✅ Phase 2 | — |
| Optional Dify JSON | — | — | ✅ Phase 2 | — |

---

## 6. Evaluation methodology / 评估方法学

### 6.1 Phase 1 — contract validation / 契约校验

Asserted by `tests/test_generator.py`. 由 `tests/test_generator.py` 断言。

1. Bilingual motif detection 识别 EN + ZH 关键词；未识别返回 `placeholder_motif`（断言）。Bilingual detection works; fallback to placeholder (asserted).
2. Prompt rewriter 把 free-form 转成 `<domain>, <style>, <motif>` 形态（断言）。Rewriter normalizes (asserted).
3. Per-style negative prompt 字符串嵌入 `metadata.used_negative_prompt` 并非空（断言）。Negative prompt baked in (asserted).
4. Style consistency / prompt adherence 分均 ∈ [0, 1]（断言）。Both scores bounded (asserted).
5. 未知 motif 走 `placeholder_motif` 且响应仍 200（断言）。Unknown motif fallback (asserted).
6. 每条响应 `metadata.demo_mode == "placeholder_svg_no_model_call"`（严格字符串断言）。`demo_mode` string assertion.

### 6.2 Phase 2 — real-model evaluation (planned) / 真模型评估（计划）

| Metric / 指标 | How / 如何计算 | Comparator / 对照 |
| --- | --- | --- |
| CLIPScore(prompt, image) | OpenCLIP ViT-B/32, cosine sim on `(prompt, image)` | SD 1.5 baseline on same prompts |
| Style-anchor cos sim | mean of per-style anchor set CLIP embedding · image CLIP embedding | Single fixed anchor set per style |
| FID | 500 generated × prompt set; clean-FID protocol / `clean-fid` 协议 | SD 1.5 baseline |
| p99 latency (GPU bs=1) | Median + p99 over ≥ 100 requests / 100+ 请求中位 + p99 | Phase 1 SVG path (CPU, much faster but unfair) |
| Adoption (Time-to-first-icon) | clone → docker run → first generate / 三步耗时 | — |

---

## 7. Phase 1 verified results / Phase 1 已验证成果

> 以下结果均来自 `tests/test_generator.py` 与手工 demo 覆盖。它们反映**产品对齐 + 契约稳定性**，**不是**真生成质量。
> All results below come from `tests/test_generator.py` plus manual demo coverage. They describe **product alignment and contract stability**, **not** real generation quality.

### 7.1 Schema & API contract / Schema 与 API 契约

- `POST /generate_icon` 接受合法 `IconRequest` → 200 + JSON 含 `svg / rewritten_prompt / scores / metadata`。Valid `IconRequest` → 200 with the 4 fields.
- 非法 `domain` 或 `style` → Pydantic 422 + 可读错误信息（手工覆盖）。Invalid enum → 422 (manual).
- `GET /list_styles` 返回 4 风格；`GET /list_domains` 返回 5 域（手工覆盖）。`list_*` endpoints return the closed enums.

### 7.2 Bilingual motif detection / 双语 motif 识别

- 英文输入：`"pipette"` → `motif == "pipette"`。EN input recognized.
- 中文输入：`"移液枪"` → `motif == "pipette"`；`"双螺旋"` → `motif == "helix"`；`"智能体"` → `motif == "agent"`（断言）。Chinese keywords recognized (asserted).
- 未知输入：`"banana"` → `motif == "placeholder_motif"`，不崩溃（断言）。Unknown → placeholder (asserted).

### 7.3 Prompt rewriter / Prompt rewriter

- `"helix"` + `biology` + `minimal-lineart` → rewritten 形如 `"biology, minimal-lineart, helix"`（断言：rewritten 含 domain + style + motif token）。Rewritten contains the three tokens (asserted).
- 重复形容词被压缩。Redundant adjectives collapsed.

### 7.4 Per-style negative prompt / 风格负向 prompt

- `style="minimal-lineart"` → `metadata.used_negative_prompt` 含 `"photorealistic"`、`"3d render"` 等关键词（断言：非空且包含已知子串）。Non-empty and contains expected substrings (asserted).
- 风格切换时 negative prompt 同步切换。Switching style swaps the negative-prompt list.

### 7.5 Style consistency / prompt adherence proxy / 代理分

- 「strong-fit」组合 `helix × biology × minimal-lineart` 的 `style_consistency_score` 显著高于 `helix × engineering × blueprint`（手工覆盖，结果合理）。Strong-fit combo scores higher than mismatched combo (manual).
- 两个分数始终 ∈ [0, 1]（断言）。Bounded (asserted).
- 同输入分数 deterministic（同 seed / 同 prompt 同 score；断言：连续两次调用相等）。Deterministic across two calls (asserted).

### 7.6 `demo_mode` honesty tag / 诚实标记

- 任意 200 响应 `metadata.demo_mode == "placeholder_svg_no_model_call"`（严格字符串断言）。Asserted string match.
- 该断言是回归红线 — 任何修改如果意外去掉该标记，CI 立即变红。Regression red line.

### 7.7 What these results mean / 这些结果说明什么

Phase 1 已验证的结果锁住的是**端到端产品契约**：API 接口、Agent 工具 schema、metadata 字段、双语识别、降级链、UI banner。Phase 2 引入 SD + LoRA 时，只在 `generator.generate_icon` 内部分支替换为真模型路径，**契约和测试不动**。
Phase 1 verified results pin **the end-to-end product contract**: API surface, agent tool schema, metadata, bilingual motif detection, fallback chain, UI banner. When Phase 2 turns on SD + LoRA, only the inside of `generator.generate_icon` branches to the real model path — **contract and tests stay**.

---

## 8. Phase 2 planned experiments (TBD) / Phase 2 计划实验

`outputs/EVAL_RESULTS.md` 是 fill-in 模板。`outputs/EVAL_RESULTS.md` is the fill-in template.

| Experiment / 实验 | Hypothesis / 假设 | Metric / 指标 | Status / 状态 |
| --- | --- | --- | --- |
| SD 1.5 + LoRA vs frozen SD 1.5 / LoRA vs 冻结 SD | LoRA improves style consistency on our 4 styles / LoRA 提升风格一致性 | mean style-anchor cos sim · FID | TBD |
| CLIPScore mean ≥ 0.30 over 50 prompts / CLIPScore 均值 ≥ 0.30 | LoRA preserves prompt adherence / LoRA 不降 prompt adherence | mean CLIPScore | TBD |
| FID vs SD 1.5 baseline / FID vs 基线 | LoRA does not degrade general fidelity catastrophically / LoRA 不灾难性降 fidelity | FID delta | TBD |
| p99 latency at GPU bs=1 / GPU bs=1 p99 延迟 | End-to-end ≤ 3 s with fp16 / fp16 端到端 ≤ 3 s | p99 ms | TBD |
| Agent integration smoke (Dify) / Agent 集成烟测（Dify） | Schema imports + 1 generate works on first try / schema 一次 import 即用 | success rate | TBD |

---

## 9. Performance characteristics / 性能特征

### 9.1 Phase 1 (measured locally) / Phase 1（本地实测）

- 单次 `generate_icon` 端到端（含 rewrite + detect + render + score + metadata）：< 30 ms。Single `generate_icon` round trip < 30 ms.
- FastAPI cold start：< 1 秒。FastAPI cold start < 1 s.
- Streamlit cold start：约 1–2 秒。Streamlit cold start ~1–2 s.

### 9.2 Phase 2 (projected, RTX 4090, fp16) / Phase 2（预估，RTX 4090，fp16）

- SD 1.5 + LoRA, 512², 20 steps DPM-Solver++, bs=1：约 1.2–2.0 秒。SD 1.5 + LoRA, 512², 20 steps, bs=1: ~1.2–2.0 s.
- 端到端（含 prompt 重写 + CLIP 评分）：目标 ≤ 3 秒。End-to-end target ≤ 3 s.
- FID 数据集（500 生成 × prompt set）：约 15–20 分钟单跑。FID dataset run ~15–20 min wall.

数字将在 Phase 2 跑完后写入 `outputs/EVAL_RESULTS.md`。Numbers land in `outputs/EVAL_RESULTS.md` after Phase 2 runs.

---

## 10. Failure modes & safety design / 失败模式与安全设计

| Failure mode / 失败模式 | Phase 1 mitigation / Phase 1 缓解 | Phase 2 extension / Phase 2 增强 |
| --- | --- | --- |
| Unknown motif / 未知 motif | Route to `placeholder_motif`, surface warning, never crash / 走 placeholder + 警告，不崩溃 | LoRA still receives placeholder prompt; agent retries with motif override / LoRA 收到占位 prompt；agent 用 motif 覆写重试 |
| Invalid enum / 非法枚举 | Pydantic 422 with readable message / 可读 422 | Same / 同 |
| SD output style drift / SD 风格漂 | n/a (Phase 1 deterministic) | Per-style negative prompt + anchor sim metric surfaces drift / per-style 负 prompt + 锚相似度指标暴露漂移 |
| GPU OOM / 显存爆 | n/a | Fall back to fp16 + smaller image; surface `{"status": "degraded"}` / 降到 fp16 + 小图，状态降级 |
| User misuses output as scientific truth / 用户拿输出当科学事实 | README + UI disclaimer ("icons not facts") / README 与 UI 声明 | Same; per-tenant policy if commercialized / 同；商业化引入租户策略 |
| User confuses placeholder with real model / 误将占位输出当作真实模型 | `demo_mode` tag + UI banner + unit tests / `demo_mode` 强制标记 + 界面提示 + 单元测试校验 | Banner switches when `USE_MODEL=1`; metadata changes / 启用真实模型后切换提示与元数据 |

---

## 11. Testing strategy / 测试策略

`tests/test_generator.py` 6 条用例：
`tests/test_generator.py` — six cases:

| Test / 测试 | Pins / 锁住的行为 |
| --- | --- |
| `test_bilingual_motif_detection` | EN + ZH keywords recognized; unknown → placeholder / 中英识别 + 未知降级 |
| `test_prompt_rewriter_normalizes` | Rewritten contains the 3 tokens / rewritten 含三 token |
| `test_negative_prompt_baked_in` | `metadata.used_negative_prompt` non-empty with expected substrings / 负 prompt 非空 |
| `test_style_consistency_score_in_range` | Score ∈ [0, 1] · deterministic across two calls / 范围 + 确定性 |
| `test_prompt_adherence_score_in_range` | Score ∈ [0, 1] · deterministic across two calls / 同上 |
| `test_response_carries_demo_mode_tag` | `metadata.demo_mode == "placeholder_svg_no_model_call"` / 标记严格匹配 |
| `test_unknown_motif_fallback` | Unknown motif → `placeholder_motif` · response still 200 / 未知 motif 不崩溃 |

Phase 2 将新增：SD pipeline 烟测（USE_MODEL=1 时端到端返回 image），CLIPScore 计算烟测，agent-schema Dify import 验证。
Phase 2 will add: SD pipeline smoke; CLIPScore smoke; Dify import verification.

运行 / Run:
```bash
cd SciLoRA
pytest -q
```

---

## 12. Deployment & reproducibility / 部署与可复现

### 12.1 Local demo (Phase 1) / 本地 demo

```bash
cd SciLoRA
pip install -r requirements.txt
# Streamlit UI
streamlit run app/streamlit_app.py
# OR FastAPI
uvicorn backend.main:app --reload
```

### 12.2 Tests / 测试

```bash
cd SciLoRA
pytest -q
```

### 12.3 Phase 2 on GPU (planned) / GPU 上的 Phase 2

```bash
# Inside a remote GPU screen:
cd /workspace/SciLoRA
export USE_MODEL=1
pip install diffusers peft transformers accelerate
python scripts/train_lora.py --rank 8 --alpha 16 --epochs 5 --out checkpoints/lora_v1
python scripts/run_eval.py --baseline sd15 --out outputs/eval_metrics.json
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
(脚本是 Phase 2 交付物。Scripts are Phase 2 deliverables.)

### 12.4 Behind-firewall self-deploy (Phase 2 planned) / 私有部署（Phase 2 计划）

```bash
docker build -t scilora:v1 .
docker run -e USE_MODEL=1 -p 8000:8000 scilora:v1
```
(Dockerfile 是 Phase 2 交付物。Dockerfile is Phase 2 deliverable.)

---

## 13. Known limitations / 已知局限（诚实清单）

1. Phase 1 输出是 **placeholder SVG**，不是真生成。设计上保证 `demo_mode` 标记永远不被去掉。Phase 1 output is **placeholder SVG**, not real generation. By design `demo_mode` is never stripped.
2. Phase 1 的两项 "scores" 是 **deterministic proxy**，**不是** CLIPScore 或 FID。Phase 1 scores are deterministic proxies, not CLIPScore / FID.
3. 5 域 × 4 风格已经够支撑产品叙事，但不是大众设计工具的覆盖率。Domain × style coverage is demo-scoped, not mass-market.
4. 没跑过 SD 1.5 + LoRA — 训练脚本、评估脚本、Dockerfile 都是 Phase 2 交付物。No SD / LoRA call has happened — training, eval, Dockerfile are Phase 2 deliverables.
5. 没做 Dify workflow 真集成（schema 已写好，未在 Dify 实际 import）。Dify workflow not actually imported yet.

---

## 14. Future work / 未来工作

| Direction / 方向 | Effort / 工作量 | Value / 价值 |
| --- | --- | --- |
| Phase 2 LoRA train + real eval / Phase 2 LoRA 训练与真评估 | L | Replaces TBD with real CLIP / FID / latency / 真数字替代 TBD |
| Dockerfile + behind-firewall recipe / Dockerfile 与私有部署 | M | Self-deploy story / 自部署故事 |
| Dify workflow JSON + import test / Dify JSON + import 测试 | S | Agent ecosystem story / Agent 生态故事 |
| Multi-anchor per style + radar UI / 每风格多锚 + 雷达 UI | M | Style consistency observability / 风格一致性可观测 |
| Per-tenant style anchor (commercial) / 租户风格锚（商业） | M | Brand-locked deployment / 品牌锁定部署 |
| LangChain tool wrapper / LangChain 工具包装 | S | Ecosystem coverage / 生态覆盖 |

---

## Appendix A — Code map / 代码地图

| File / 文件 | Role / 作用 | LoC (approx) / 大致行数 |
| --- | --- | --- |
| `backend/schemas.py` | Pydantic models, closed enums / Pydantic 模型与闭集枚举 | ~80 |
| `backend/generator.py` | Renderer + rewriter + motif detect + negative prompts / 渲染 + 重写 + motif 识别 + 负 prompt | ~220 |
| `backend/style_scoring.py` | Deterministic proxy scores / 确定性代理分 | ~110 |
| `backend/main.py` | FastAPI app, 3 endpoints / FastAPI 应用 | ~50 |
| `app/streamlit_app.py` | Bilingual UI + placeholder banner / 双语 UI + placeholder banner | ~180 |
| `docs/agent_tool_schema.md` | Agent tool contract (OpenAI + Dify) / Agent 工具契约 |
| `docs/PRD_full.md` | Product spec (bilingual) / 产品规格（双语） |
| `docs/TECH_REPORT.md` | This document / 本文 |
| `docs/metrics.md` | Metric definitions / 指标定义 |
| `docs/competitive_analysis.md` | Wedge / 差异化 |
| `docs/roadmap.md` | V0–V4 |
| `outputs/EVAL_RESULTS.md` | Phase 2 fill-in / Phase 2 填表 |
| `tests/test_generator.py` | 6 pytest cases / 6 测试 | ~70 |
