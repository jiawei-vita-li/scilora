# Agent Tool Schema / Agent 工具调用协议

默认中文语境：该 schema 展示 Dify / LangChain / 自研 Agent 如何通过结构化 JSON 调用 Sci Icon Studio。

## Tool Name

`generate_scientific_icon`

## Description

Generate a clean scientific icon asset from a text prompt, scientific domain, and visual style. The public demo returns deterministic placeholder SVG assets and metadata.

## Input Schema

```json
{
  "type": "object",
  "required": ["prompt", "domain", "style"],
  "properties": {
    "prompt": {
      "type": "string",
      "description": "Scientific concept to visualize, e.g. CRISPR gene editing mechanism."
    },
    "domain": {
      "type": "string",
      "enum": ["biology", "chemistry", "physics", "medicine", "computer science"]
    },
    "style": {
      "type": "string",
      "enum": ["line-art", "flat-icon", "monochrome", "paper-figure"]
    },
    "output_format": {
      "type": "string",
      "enum": ["svg", "webp"],
      "default": "svg"
    }
  }
}
```

## Example Request

```json
{
  "prompt": "protein folding with molecular ribbon",
  "domain": "biology",
  "style": "paper-figure",
  "output_format": "svg"
}
```

## Example Response

```json
{
  "request_id": "0f9d1e2a7c8b",
  "icon_url": "/static/0f9d1e2a7c8b.svg",
  "rewritten_prompt": "Scientific icon for biology...",
  "negative_prompt": "cartoon mascot, decorative background...",
  "style_score": 84.5,
  "prompt_adherence": 76.0,
  "metadata": {
    "demo_mode": "placeholder_svg_no_model_call"
  }
}
```

## Agent Usage Pattern

1. Research agent writes a report section.
2. Agent identifies scientific concepts that need visual support.
3. Agent calls `generate_scientific_icon`.
4. Agent inserts returned SVG into Markdown, HTML, PPT, or a generated slide deck.
5. Agent stores metadata for provenance and future regeneration.

## Failure Handling

Recommended agent fallback:

1. If generation fails, simplify the prompt.
2. If style score is low, switch to `line-art` or `monochrome`.
3. If prompt adherence is low, add explicit scientific object terms.
4. If output format is not supported, request SVG.
