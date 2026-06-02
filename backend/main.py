from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from .generator import GENERATED_DIR, generate_icon
from .schemas import GenerateIconRequest, GenerateIconResponse, HealthResponse


app = FastAPI(
    title="Sci Icon Studio API",
    description="Reference demo API for scientific icon generation workflow. Uses deterministic placeholder SVGs, not a real diffusion model.",
    version="0.1.0",
)

GENERATED_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(GENERATED_DIR)), name="static")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="sci-icon-studio", demo_mode="placeholder_svg_no_model_call")


@app.post("/generate_icon", response_model=GenerateIconResponse)
def generate_icon_endpoint(request: GenerateIconRequest) -> GenerateIconResponse:
    try:
        result = generate_icon(request.prompt, request.domain, request.style)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return GenerateIconResponse(
        request_id=result.request_id,
        icon_url=result.icon_url,
        placeholder_path=result.placeholder_path,
        rewritten_prompt=result.rewritten_prompt,
        negative_prompt=result.negative_prompt,
        style_score=result.style_score,
        prompt_adherence=result.prompt_adherence,
        format_options=result.format_options,
        metadata=result.metadata,
        scoring_notes=result.scoring_notes,
    )


@app.get("/preview/{request_id}.svg")
def preview_svg(request_id: str) -> Response:
    svg_path = GENERATED_DIR / f"{request_id}.svg"
    if not svg_path.exists():
        raise HTTPException(status_code=404, detail="Preview not found")
    return Response(svg_path.read_text(encoding="utf-8"), media_type="image/svg+xml")

