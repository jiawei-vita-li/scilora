# Competitive Analysis / 竞品分析

默认中文语境：对比 BioRender、Canva、Figma 插件、通用生图工具和 SVG 图标库，明确 Sci Icon Studio 的差异化定位。

Sci Icon Studio is not a full design suite. It is a lightweight, agent-friendly scientific visual asset generator.

## Compared Products

| Product | Strength | Limitation | Sci Icon Studio Angle |
| --- | --- | --- | --- |
| BioRender | Professional scientific illustration | Heavier manual editing, less API/agent-first | Lightweight prompt-to-icon workflow |
| Canva | Easy templates and presentation assets | Scientific semantics are shallow | Domain-specific scientific prompts |
| Figma icon plugins | Strong design workflow | Not optimized for automated research reports | Agent-callable API and metadata |
| Noun Project | Large icon library | Scientific accuracy and style consistency vary | Scientific motif and style consistency focus |
| Midjourney / DALL-E / Stable Diffusion | Strong image generation | Harder to guarantee SVG, consistency, and batch workflow | Controlled icon-level asset generation |
| Generic SVG libraries | Clean vectors | Static assets, no prompt workflow | Prompt-to-asset product experience |

## Positioning

```text
For research creators who need reusable scientific visual assets,
Sci Icon Studio provides prompt-to-icon workflow, style controls, metadata export, and agent-callable API.
Unlike generic image generators, it focuses on scientific icon building blocks and style consistency.
```

## Differentiation

- Scientific semantics first.
- Icon-level generation rather than full figure generation.
- SVG/vector workflow first.
- API/agent-callable interface first.
- Product metrics and quality evaluation included.
- Public demo boundary is explicit and safe.

## Product Risks

- Scientific structures may be oversimplified.
- Style consistency is hard when using real generative models.
- Users may expect full figure generation.
- SVG/WebP conversion requires robust post-processing in a real product.

## Mitigation

- Start with icon-level motifs.
- Keep style presets narrow.
- Show prompt/negative prompt and metadata.
- Add human review and quality scores.
- Clearly separate public placeholder demo from historical model-backed work.
