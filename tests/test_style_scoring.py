from backend.style_scoring import estimate_prompt_adherence, score_style_consistency


def test_style_consistency_score_is_bounded():
    result = score_style_consistency(
        prompt="CRISPR gene editing with DNA and protein",
        rewritten_prompt="Scientific icon for biology: CRISPR gene editing with DNA and protein. Use cellular structure. Render as thin outline, minimal line-art, scientific icon. Keep consistent style.",
        domain="biology",
        style="line-art",
    )
    assert 0 <= result.score <= 100
    assert result.score >= 70
    assert result.notes


def test_prompt_adherence_detects_prompt_terms():
    score = estimate_prompt_adherence(
        "AI agent workflow with evaluator",
        "Scientific icon showing AI agent workflow with planner and evaluator nodes.",
    )
    assert score >= 50

