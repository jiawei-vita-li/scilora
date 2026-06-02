from __future__ import annotations

from dataclasses import dataclass


STYLE_KEYWORDS = {
    "line-art": ["line", "outline", "stroke", "minimal", "thin"],
    "flat-icon": ["flat", "solid", "rounded", "simple", "vector"],
    "monochrome": ["monochrome", "single color", "black", "white", "gray"],
    "paper-figure": ["paper", "figure", "publication", "diagram", "label"],
}

DOMAIN_KEYWORDS = {
    "biology": ["cell", "dna", "protein", "gene", "microscope", "tissue"],
    "chemistry": ["molecule", "reaction", "bond", "flask", "compound"],
    "physics": ["wave", "particle", "field", "optics", "quantum"],
    "medicine": ["heart", "clinical", "scan", "patient", "drug"],
    "computer science": ["network", "model", "agent", "chip", "database"],
}


@dataclass(frozen=True)
class StyleScoreBreakdown:
    score: float
    style_match: float
    domain_match: float
    structure_bonus: float
    notes: list[str]


def _keyword_score(text: str, keywords: list[str]) -> float:
    if not keywords:
        return 0.0
    lowered = text.lower()
    hits = sum(1 for keyword in keywords if keyword in lowered)
    return min(1.0, hits / 2)


def score_style_consistency(prompt: str, rewritten_prompt: str, domain: str, style: str) -> StyleScoreBreakdown:
    """Return a lightweight deterministic score for demo purposes.

    This is not a perceptual model. It estimates whether the rewritten prompt
    carries the requested domain/style constraints so the product demo can show
    how scoring would appear in a real workflow.
    """
    combined = f"{prompt} {rewritten_prompt}".lower()
    style_match = _keyword_score(combined, STYLE_KEYWORDS.get(style, []))
    domain_match = _keyword_score(combined, DOMAIN_KEYWORDS.get(domain, []))
    structure_bonus = 1.0 if all(token in rewritten_prompt.lower() for token in ["scientific icon", "consistent style"]) else 0.45

    score = round(100 * (0.45 * style_match + 0.35 * domain_match + 0.20 * structure_bonus), 1)
    notes = [
        f"Style template match: {style_match:.2f}",
        f"Domain terminology match: {domain_match:.2f}",
        f"Prompt structure bonus: {structure_bonus:.2f}",
    ]
    return StyleScoreBreakdown(score=score, style_match=style_match, domain_match=domain_match, structure_bonus=structure_bonus, notes=notes)


def estimate_prompt_adherence(prompt: str, rewritten_prompt: str) -> float:
    prompt_terms = {term.strip(".,;:()[]{}").lower() for term in prompt.split() if len(term) > 3}
    if not prompt_terms:
        return 0.0
    rewritten = rewritten_prompt.lower()
    hits = sum(1 for term in prompt_terms if term in rewritten)
    return round(100 * hits / len(prompt_terms), 1)

