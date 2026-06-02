from __future__ import annotations


TEXT = {
    "zh": {
        "language_label": "界面语言 / Language",
        "language_option": "中文（默认）",
        "title": "Sci Icon Studio",
        "caption": "面向科研内容创作者与 Agent workflow builder 的 AI 科学图标生成产品 demo。",
        "controls": "生成控制",
        "prompt": "科学图标需求",
        "domain": "科研领域",
        "style": "视觉风格",
        "generate": "生成 mock 图标",
        "demo_mode": "**Demo 模式：** 本应用不会调用 Stable Diffusion、LoRA 权重或大模型。它用 deterministic placeholder SVG 模拟产品流程，包括 prompt rewrite、negative prompt、评分、API 输出和 Agent tool schema。",
        "generated_icon": "生成图标占位结果",
        "download_svg": "下载 SVG 占位图",
        "download_metadata": "下载 metadata JSON",
        "signals": "Prompt 与产品信号",
        "style_score": "风格一致性评分",
        "prompt_adherence": "Prompt 匹配度",
        "rewritten_prompt": "改写后的 prompt",
        "negative_prompt": "Negative prompt",
        "format_options": "格式选项",
        "api_response": "类 API 响应",
        "gallery": "样例库",
        "no_gallery": "未找到样例库。",
        "metadata_help": "metadata 可用于 Agent 工作流、报告生成或后续复现。",
    },
    "en": {
        "language_label": "Interface Language / 界面语言",
        "language_option": "English",
        "title": "Sci Icon Studio",
        "caption": "AI scientific icon generation workflow demo for research creators and agent builders.",
        "controls": "Generation Controls",
        "prompt": "Scientific prompt",
        "domain": "Scientific domain",
        "style": "Visual style",
        "generate": "Generate mock icon",
        "demo_mode": "**Demo mode:** This app does not call Stable Diffusion, LoRA weights, or large models. It simulates the product workflow with deterministic placeholder SVGs, prompt rewriting, negative prompts, scoring, API output, and agent tool schema.",
        "generated_icon": "Generated Icon Placeholder",
        "download_svg": "Download SVG placeholder",
        "download_metadata": "Download metadata JSON",
        "signals": "Prompt & Product Signals",
        "style_score": "Style consistency score",
        "prompt_adherence": "Prompt adherence",
        "rewritten_prompt": "Rewritten prompt",
        "negative_prompt": "Negative prompt",
        "format_options": "Format options",
        "api_response": "API-like response",
        "gallery": "Sample Gallery",
        "no_gallery": "No sample gallery found.",
        "metadata_help": "Metadata can be used by agent workflows, report generation, or reproducibility.",
    },
}


DOMAIN_LABELS = {
    "zh": {
        "biology": "生物学 biology",
        "chemistry": "化学 chemistry",
        "physics": "物理 physics",
        "medicine": "医学 medicine",
        "computer science": "计算机科学 computer science",
    },
    "en": {
        "biology": "biology",
        "chemistry": "chemistry",
        "physics": "physics",
        "medicine": "medicine",
        "computer science": "computer science",
    },
}


STYLE_LABELS = {
    "zh": {
        "line-art": "线稿 line-art",
        "flat-icon": "扁平图标 flat-icon",
        "monochrome": "单色 monochrome",
        "paper-figure": "论文图示 paper-figure",
    },
    "en": {
        "line-art": "line-art",
        "flat-icon": "flat-icon",
        "monochrome": "monochrome",
        "paper-figure": "paper-figure",
    },
}


def t(lang: str, key: str) -> str:
    return TEXT.get(lang, TEXT["zh"]).get(key, key)

