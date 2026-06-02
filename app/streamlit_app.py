from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.generator import DOMAINS, STYLES, generate_icon, load_gallery, result_to_dict
from app.i18n import DOMAIN_LABELS, STYLE_LABELS, t


st.set_page_config(page_title="Sci Icon Studio", page_icon="🔬", layout="wide")

with st.sidebar:
    lang_choice = st.radio(
        "界面语言 / Interface Language",
        options=["中文（默认）", "English"],
        index=0,
        horizontal=False,
    )
lang = "zh" if lang_choice.startswith("中文") else "en"

st.title(t(lang, "title"))
st.caption(t(lang, "caption"))

with st.sidebar:
    st.header(t(lang, "controls"))
    default_prompt = "CRISPR 基因编辑机制" if lang == "zh" else "CRISPR gene editing mechanism"
    prompt = st.text_area(t(lang, "prompt"), value=default_prompt, height=120)
    domain = st.selectbox(
        t(lang, "domain"),
        DOMAINS,
        format_func=lambda value: DOMAIN_LABELS[lang][value],
    )
    style = st.selectbox(
        t(lang, "style"),
        STYLES,
        format_func=lambda value: STYLE_LABELS[lang][value],
    )
    generate = st.button(t(lang, "generate"), type="primary")

st.markdown(t(lang, "demo_mode"))

if generate:
    try:
        result = generate_icon(prompt, domain, style)
        payload = result_to_dict(result)
    except ValueError as exc:
        st.error(str(exc))
    else:
        col_icon, col_meta = st.columns([1, 1.35])
        with col_icon:
            st.subheader(t(lang, "generated_icon"))
            st.image(result.svg, caption=f"{DOMAIN_LABELS[lang][domain]} · {STYLE_LABELS[lang][style]}", use_container_width=False)
            st.download_button(
                t(lang, "download_svg"),
                data=result.svg,
                file_name=f"{result.request_id}.svg",
                mime="image/svg+xml",
            )
            st.download_button(
                t(lang, "download_metadata"),
                data=json.dumps(result.metadata, ensure_ascii=False, indent=2),
                file_name=f"{result.request_id}_metadata.json",
                mime="application/json",
            )
            st.caption(t(lang, "metadata_help"))

        with col_meta:
            st.subheader(t(lang, "signals"))
            st.metric(t(lang, "style_score"), f"{result.style_score:.1f}/100")
            st.metric(t(lang, "prompt_adherence"), f"{result.prompt_adherence:.1f}/100")
            st.write(f"**{t(lang, 'rewritten_prompt')}**")
            st.code(result.rewritten_prompt, language="text")
            st.write(f"**{t(lang, 'negative_prompt')}**")
            st.code(result.negative_prompt, language="text")
            st.write(f"**{t(lang, 'format_options')}**")
            st.write(", ".join(result.format_options))
            st.write(f"**{t(lang, 'api_response')}**")
            st.json(payload)

st.divider()
st.subheader(t(lang, "gallery"))
gallery = load_gallery()
if not gallery:
    st.info(t(lang, "no_gallery"))
else:
    cols = st.columns(3)
    for index, sample in enumerate(gallery):
        with cols[index % 3]:
            st.markdown(f"**{sample['title']}**")
            st.caption(f"{sample['domain']} · {sample['style']}")
            st.write(sample["prompt"])
