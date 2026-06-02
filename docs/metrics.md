# Metrics / 指标设计

默认中文语境：本文件定义 Sci Icon Studio 的产品指标、质量指标与 demo 中的模拟展示方式。

Sci Icon Studio is a demo, so it does not claim real commercial metrics. This document defines what should be measured in a productized version and how the demo simulates the measurement surface.

## Product Metrics

| Metric | Definition | Calculation | Product Meaning |
| --- | --- | --- | --- |
| Activation | User completes first core value action | New users with at least one `generation_success` in first session / new users | Measures whether users experience prompt-to-icon value |
| Generation Success Rate | Generation workflow succeeds | `generation_success / generation_started` | Measures generation reliability |
| Download Rate | User downloads output | `download_clicked / generation_success` | Measures whether output is useful enough to save |
| Style Consistency | Output matches selected style | Outputs with score >= threshold / evaluated outputs | Measures style-control value |
| Time Saved | Manual time minus product time | `manual_baseline_minutes - minutes_to_download` | Measures productivity value |

## Quality Metrics

| Metric | Definition | Evaluation Method |
| --- | --- | --- |
| Prompt Adherence | Output matches the scientific concept | Human score, model score, or template proxy in demo |
| Style Consistency | Output follows visual style constraints | Visual embedding, palette/stroke checks, or template proxy |
| Format Validity | Output file is valid and usable | SVG parse check, PNG/WebP open check, size constraints |

## Event Design

| Event | Trigger | Example Fields |
| --- | --- | --- |
| `session_started` | User enters product | `session_id`, `source`, `timestamp` |
| `prompt_edited` | Prompt changes | `prompt_length`, `domain`, `style` |
| `generation_started` | User clicks generate | `prompt`, `domain`, `style`, `format_requested` |
| `generation_success` | Asset generated | `request_id`, `latency_ms`, `style_score` |
| `generation_failed` | Generation fails | `error_type`, `latency_ms` |
| `download_clicked` | User downloads asset | `request_id`, `format` |
| `quality_evaluated` | Quality score computed | `prompt_adherence`, `style_consistency`, `format_valid` |

## Demo Simulation

Current demo computes:

- `style_score`: template/domain/style alignment proxy.
- `prompt_adherence`: overlap between user prompt and rewritten prompt.
- `format validity`: SVG file exists and is written to `data/generated/`.

Example analytics panel for future UI:

```text
Activation: 68%
Generation Success Rate: 94%
Download Rate: 41%
Style Consistency: 87%
Avg Time Saved: 24.6 min
```

These numbers should remain mock/demo examples unless connected to real event data.
