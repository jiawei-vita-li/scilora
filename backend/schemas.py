from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Domain = Literal["biology", "chemistry", "physics", "medicine", "computer science"]
Style = Literal["line-art", "flat-icon", "monochrome", "paper-figure"]


class GenerateIconRequest(BaseModel):
    prompt: str = Field(..., min_length=3, examples=["CRISPR gene editing mechanism"])
    domain: Domain = "biology"
    style: Style = "line-art"
    output_format: Literal["svg", "webp"] = "svg"


class GenerateIconResponse(BaseModel):
    request_id: str
    icon_url: str
    placeholder_path: str
    rewritten_prompt: str
    negative_prompt: str
    style_score: float
    prompt_adherence: float
    format_options: list[str]
    metadata: dict
    scoring_notes: list[str]


class HealthResponse(BaseModel):
    status: str
    service: str
    demo_mode: str

