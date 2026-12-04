from __future__ import annotations

import json
import os

import streamlit as st
from dotenv import load_dotenv

from glossary_guard import GlossaryEntry, check_glossary, score_findings
from glossary_guard.llm_review import review_translation

load_dotenv()

st.set_page_config(page_title="GlossaryGuard", page_icon="🛡️", layout="wide")

st.title("🛡️ GlossaryGuard")
st.caption("A small translation QA tool: deterministic glossary checks + optional LLM review.")

with st.sidebar:
    st.header("Glossary")
    st.write("One term per line in the format `source = approved target`.")
    glossary_text = st.text_area(
        "Controlled terminology",
        value="machine learning = apprentissage automatique\nuser interface = interface utilisateur\ntraining data = données d’entraînement",
        height=180,
    )
    st.divider()
    st.write("LLM review uses `OPENAI_API_KEY` from your environment.")
    model_name = os.getenv("OPENAI_MODEL", "gpt-6.2-astra")
    st.code(f"OPENAI_MODEL={model_name}")


def parse_glossary(raw: str) -> tuple[list[GlossaryEntry], list[str]]:
    entries: list[GlossaryEntry] = []
    errors: list[str] = []
    for index, line in enumerate(raw.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        if "=" not in line:
            errors.append(f"Line {index}: expected `source = target`.")
            continue
        source, target = [part.strip() for part in line.split("=", 1)]
        if not source or not target:
            errors.append(f"Line {index}: both source and target are required.")
            continue
        entries.append(GlossaryEntry(source=source, target=target))
    return entries, errors


left, right = st.columns(2)
with left:
    source_text = st.text_area(
        "Source text",
        value=(
            "Our machine learning system uses training data to improve the user interface. "
            "Reviewers should keep product terminology consistent."
        ),
        height=190,
    )
with right:
    translated_text = st.text_area(
        "Translation to review",
        value=(
            "Notre système d’intelligence artificielle utilise les données de formation pour "
            "améliorer l’interface utilisateur. Les réviseurs doivent garder la terminologie cohérente."
        ),
        height=190,
    )

glossary, glossary_errors = parse_glossary(glossary_text)
if glossary_errors:
    for error in glossary_errors:
        st.error(error)

if st.button("Run glossary checks", type="primary", disabled=bool(glossary_errors)):
    st.session_state["findings"] = check_glossary(source_text, translated_text, glossary)

findings = st.session_state.get("findings")
if findings is not None:
    passed, total, score = score_findings(findings)
    c1, c2, c3 = st.columns(3)
    c1.metric("Terminology score", f"{score}%")
    c2.metric("Required terms found", passed)
    c3.metric("Required terms checked", total)

    rows = [f.to_dict() for f in findings if f.source_present]
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("None of the glossary source terms appeared in the source text.")

st.divider()
st.subheader("Optional LLM review")
st.write(
    "The deterministic check handles controlled terms. The LLM review looks for broader meaning, "
    "omissions and fluency issues, so the two checks have different jobs."
)

api_key_available = bool(os.getenv("OPENAI_API_KEY"))
if not api_key_available:
    st.warning("Set OPENAI_API_KEY in your environment to enable the LLM review.")

if st.button("Run LLM review", disabled=not api_key_available or bool(glossary_errors)):
    with st.spinner("Reviewing translation..."):
        try:
            review = review_translation(
                source_text,
                translated_text,
                [{"source": g.source, "target": g.target} for g in glossary],
            )
            st.session_state["review"] = review
            st.session_state.pop("llm_error", None)
        except Exception as exc:
            message = str(exc)
            if "no credits remaining" in message.lower() or "429" in message:
                friendly = (
                    "LLM review is unavailable because the API account has no remaining credits. "
                    "The deterministic glossary checker still works normally."
                )
            elif "incorrect api key" in message.lower() or "401" in message:
                friendly = (
                    "LLM review is unavailable because the API key was rejected. "
                    "Check OPENAI_API_KEY and restart the app."
                )
            else:
                friendly = (
                    "LLM review could not be completed. "
                    "The deterministic glossary checker still works normally."
                )
            st.session_state["llm_error"] = friendly

llm_error = st.session_state.get("llm_error")
if llm_error:
    st.warning(llm_error)

review = st.session_state.get("review")
if review:
    st.write(f"**Overall:** `{review.get('overall', 'review')}`")
    st.write(review.get("summary", ""))
    issues = review.get("issues", [])
    if issues:
        st.dataframe(issues, use_container_width=True, hide_index=True)
    else:
        st.success("No additional issues were reported by the LLM reviewer.")

    with st.expander("Raw JSON"):
        st.code(json.dumps(review, indent=2, ensure_ascii=False), language="json")
