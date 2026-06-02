from pathlib import Path

import pytest

from backend.generator import DOMAINS, STYLES, detect_motif, generate_icon, rewrite_prompt


def test_rewrite_prompt_includes_domain_and_style():
    rewritten = rewrite_prompt("CRISPR gene editing", "biology", "line-art")
    assert "biology" in rewritten
    assert "scientific icon" in rewritten
    assert "consistent style" in rewritten


def test_generate_icon_writes_svg(tmp_path: Path):
    result = generate_icon("AI agent workflow", "computer science", "flat-icon", output_dir=tmp_path)
    svg_path = Path(result.placeholder_path)
    assert svg_path.exists()
    assert svg_path.suffix == ".svg"
    assert result.style_score > 0
    assert "rewritten_prompt" in result.metadata
    assert result.format_options[0] == "SVG"


def test_generate_icon_rejects_invalid_domain(tmp_path: Path):
    with pytest.raises(ValueError):
        generate_icon("cell diagram", "astronomy", "line-art", output_dir=tmp_path)


def test_supported_options_are_present():
    assert "biology" in DOMAINS
    assert "paper-figure" in STYLES


def test_detects_pipette_motif_from_chinese_prompt():
    assert detect_motif("移液枪 scientific icon", "biology") == "pipette"


def test_generate_icon_metadata_contains_detected_motif(tmp_path: Path):
    result = generate_icon("micropipette for lab protocol", "biology", "line-art", output_dir=tmp_path)
    assert result.metadata["detected_motif"] == "pipette"
    assert "Pipette" in result.svg
