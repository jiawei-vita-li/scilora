from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from textwrap import dedent

from .style_scoring import estimate_prompt_adherence, score_style_consistency


DOMAINS = ["biology", "chemistry", "physics", "medicine", "computer science"]
STYLES = ["line-art", "flat-icon", "monochrome", "paper-figure"]

ROOT = Path(__file__).resolve().parents[1]
GALLERY_PATH = ROOT / "data" / "sample_gallery.json"
GENERATED_DIR = ROOT / "data" / "generated"


STYLE_TEMPLATES = {
    "line-art": "thin outline, minimal line-art, no fill, clean stroke, scientific icon",
    "flat-icon": "flat vector icon, rounded geometric shapes, solid color blocks, scientific icon",
    "monochrome": "monochrome scientific icon, single color, high contrast, clean silhouette",
    "paper-figure": "paper figure style, publication-ready diagram icon, simple labels, consistent style",
}

NEGATIVE_PROMPT_TEMPLATES = {
    "line-art": "photorealistic, complex shading, texture noise, cluttered background, inconsistent stroke width",
    "flat-icon": "3d render, realistic lighting, excessive details, messy gradients, low contrast",
    "monochrome": "multiple color palette, rainbow colors, noisy texture, complex background",
    "paper-figure": "cartoon mascot, decorative background, unreadable labels, dense text, low resolution",
}

DOMAIN_HINTS = {
    "biology": "cellular structure, DNA/protein motif, microscope-friendly visual metaphor",
    "chemistry": "molecule, reaction arrow, laboratory glassware, bond structure",
    "physics": "wave, field line, particle, optics or quantum visual metaphor",
    "medicine": "clinical symbol, tissue scan, drug capsule, patient-safe visual metaphor",
    "computer science": "network node, AI model, chip, database or agent workflow metaphor",
}

MOTIF_KEYWORDS = {
    "pipette": ["pipette", "micropipette", "移液枪", "移液器", "pipettor"],
    "dna": ["dna", "double helix", "crispr", "gene", "基因", "双螺旋"],
    "microscope": ["microscope", "显微镜"],
    "molecule": ["molecule", "molecular", "compound", "分子", "化合物"],
    "cell": ["cell", "细胞", "t cell", "tumor cell"],
    "flask": ["flask", "beaker", "实验瓶", "烧杯"],
    "agent_workflow": ["agent", "workflow", "tool call", "planner", "evaluator", "智能体", "工具调用"],
    "chip": ["chip", "microchip", "quantum computing", "芯片", "量子"],
}


@dataclass
class IconGenerationResult:
    request_id: str
    icon_url: str
    placeholder_path: str
    svg: str
    rewritten_prompt: str
    negative_prompt: str
    style_score: float
    prompt_adherence: float
    format_options: list[str]
    metadata: dict
    scoring_notes: list[str]


def load_gallery() -> list[dict]:
    if not GALLERY_PATH.exists():
        return []
    return json.loads(GALLERY_PATH.read_text(encoding="utf-8"))


def rewrite_prompt(prompt: str, domain: str, style: str) -> str:
    style_template = STYLE_TEMPLATES[style]
    domain_hint = DOMAIN_HINTS[domain]
    return (
        f"Scientific icon for {domain}: {prompt.strip()}. "
        f"Use {domain_hint}. Render as {style_template}. "
        "Keep consistent style, centered composition, reusable SVG/WebP asset, transparent background."
    )


def build_negative_prompt(style: str) -> str:
    return NEGATIVE_PROMPT_TEMPLATES[style]


def detect_motif(prompt: str, domain: str) -> str:
    lowered = prompt.lower()
    for motif, keywords in MOTIF_KEYWORDS.items():
        if any(keyword.lower() in lowered for keyword in keywords):
            return motif
    return {
        "biology": "cell",
        "chemistry": "molecule",
        "physics": "chip",
        "medicine": "cell",
        "computer science": "agent_workflow",
    }.get(domain, "cell")


def _palette(domain: str, style: str) -> tuple[str, str]:
    palettes = {
        "biology": ("#2A9D8F", "#E9F7F4"),
        "chemistry": ("#6C63FF", "#F1F0FF"),
        "physics": ("#F4A261", "#FFF3E6"),
        "medicine": ("#E76F51", "#FFF0EC"),
        "computer science": ("#247BA0", "#E8F4F8"),
    }
    primary, background = palettes.get(domain, ("#264653", "#F5F5F5"))
    if style == "monochrome":
        return "#222222", "#F7F7F7"
    return primary, background


def _motif_shape(motif: str) -> str:
    shapes = {
        "pipette": """
          <g transform='rotate(-38 128 128)'>
            <rect x='104' y='42' width='38' height='116' rx='13'/>
            <rect x='111' y='24' width='24' height='30' rx='7'/>
            <path d='M114 156 L132 156 L126 214 L120 214 Z'/>
            <path d='M96 76 H150'/>
            <path d='M101 100 H145'/>
            <circle cx='123' cy='61' r='5'/>
          </g>
        """,
        "dna": """
          <path d='M92 46 C168 82 168 174 92 210'/>
          <path d='M164 46 C88 82 88 174 164 210'/>
          <path d='M106 76 H150 M96 112 H160 M96 148 H160 M106 184 H150'/>
        """,
        "microscope": """
          <path d='M104 58 H148 L142 88 H110 Z'/>
          <path d='M132 86 C134 124 114 148 88 164'/>
          <path d='M82 166 H148'/>
          <path d='M108 184 H178'/>
          <path d='M148 92 L174 118'/>
          <rect x='158' y='112' width='38' height='18' rx='6'/>
          <path d='M78 202 H190'/>
        """,
        "molecule": """
          <circle cx='90' cy='104' r='22'/>
          <circle cx='158' cy='82' r='18'/>
          <circle cx='170' cy='158' r='24'/>
          <path d='M111 98 L140 88 M101 123 L150 146'/>
        """,
        "cell": """
          <path d='M128 50 C82 76 72 144 128 206 C184 144 174 76 128 50Z'/>
          <circle cx='128' cy='128' r='24'/>
          <path d='M106 154 C122 142 140 146 154 160'/>
        """,
        "flask": """
          <path d='M108 48 H148'/>
          <path d='M118 48 V104 L82 188 C78 198 86 208 98 208 H158 C170 208 178 198 174 188 L138 104 V48'/>
          <path d='M96 174 H160'/>
          <circle cx='118' cy='150' r='6'/>
          <circle cx='144' cy='164' r='5'/>
        """,
        "agent_workflow": """
          <rect x='52' y='74' width='54' height='42' rx='12'/>
          <rect x='150' y='74' width='54' height='42' rx='12'/>
          <rect x='101' y='154' width='54' height='42' rx='12'/>
          <path d='M106 95 H150 M177 116 L142 154 M79 116 L114 154'/>
          <circle cx='79' cy='95' r='5'/>
          <circle cx='177' cy='95' r='5'/>
          <circle cx='128' cy='175' r='5'/>
        """,
        "chip": """
          <rect x='72' y='72' width='112' height='112' rx='18'/>
          <path d='M96 128 H160 M128 96 V160'/>
          <path d='M72 98 H48 M72 128 H48 M72 158 H48 M184 98 H208 M184 128 H208 M184 158 H208'/>
          <path d='M98 72 V48 M128 72 V48 M158 72 V48 M98 184 V208 M128 184 V208 M158 184 V208'/>
        """,
    }
    return shapes.get(motif, shapes["cell"])


def render_placeholder_svg(prompt: str, domain: str, style: str, request_id: str, motif: str | None = None) -> str:
    primary, background = _palette(domain, style)
    motif = motif or detect_motif(prompt, domain)
    label = motif.replace("_", " ").title()
    short_hash = request_id[:6].upper()
    stroke_width = "5" if style in {"line-art", "paper-figure"} else "0"
    fill = "none" if style == "line-art" else primary
    text_color = "#222222" if style != "monochrome" else "#111111"
    icon_shape = _motif_shape(motif)

    svg = f"""
    <svg xmlns='http://www.w3.org/2000/svg' width='256' height='256' viewBox='0 0 256 256' role='img' aria-label='Sci Icon Studio placeholder'>
      <rect width='256' height='256' rx='28' fill='{background}'/>
      <g transform='translate(0 0)' fill='{fill}' stroke='{primary}' stroke-width='{stroke_width}' stroke-linecap='round' stroke-linejoin='round'>
        {icon_shape}
      </g>
      <text x='128' y='232' text-anchor='middle' font-family='Arial, sans-serif' font-size='16' fill='{text_color}'>{label} · {style}</text>
      <text x='128' y='28' text-anchor='middle' font-family='Arial, sans-serif' font-size='12' fill='{text_color}' opacity='0.55'>mock {short_hash}</text>
    </svg>
    """
    return dedent(svg).strip()


def generate_icon(prompt: str, domain: str, style: str, output_dir: Path | None = None) -> IconGenerationResult:
    if domain not in DOMAINS:
        raise ValueError(f"Unsupported domain: {domain}")
    if style not in STYLES:
        raise ValueError(f"Unsupported style: {style}")
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    request_id = hashlib.sha1(f"{prompt}|{domain}|{style}".encode("utf-8")).hexdigest()[:12]
    motif = detect_motif(prompt, domain)
    rewritten_prompt = rewrite_prompt(prompt, domain, style)
    negative_prompt = build_negative_prompt(style)
    svg = render_placeholder_svg(prompt, domain, style, request_id, motif=motif)
    score = score_style_consistency(prompt, rewritten_prompt, domain, style)
    prompt_adherence = estimate_prompt_adherence(prompt, rewritten_prompt)

    target_dir = output_dir or GENERATED_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    svg_path = target_dir / f"{request_id}.svg"
    svg_path.write_text(svg, encoding="utf-8")

    metadata = {
        "request_id": request_id,
        "domain": domain,
        "style": style,
        "detected_motif": motif,
        "original_prompt": prompt,
        "rewritten_prompt": rewritten_prompt,
        "negative_prompt": negative_prompt,
        "demo_mode": "placeholder_svg_no_model_call",
        "historical_context": "Phase 1 demo mocks generation for local reproducibility; Phase 2 enables real SD 1.5 + LoRA training and serves the same FastAPI surface (gated by USE_MODEL=1).",
    }

    return IconGenerationResult(
        request_id=request_id,
        icon_url=f"/static/{svg_path.name}",
        placeholder_path=str(svg_path),
        svg=svg,
        rewritten_prompt=rewritten_prompt,
        negative_prompt=negative_prompt,
        style_score=score.score,
        prompt_adherence=prompt_adherence,
        format_options=["SVG", "WebP metadata placeholder"],
        metadata=metadata,
        scoring_notes=score.notes,
    )


def result_to_dict(result: IconGenerationResult) -> dict:
    payload = asdict(result)
    payload["metadata_json"] = json.dumps(result.metadata, ensure_ascii=False, indent=2)
    return payload
