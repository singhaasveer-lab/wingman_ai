import hashlib

import streamlit as st
from PIL import Image

from core import chrome
from core.coach import analyze
from core.db import get_history, save_history, save_item
from core.assets import data_uri
from core.ocr import extract_text
from core.ui import inject_css


inject_css()


# ============================================================
# PAGE STYLES
# ============================================================

# ============================================================
# HEADER AND CARDS
# ============================================================

chrome.topbar("analyse")
chrome.hero("Conversation", "Analyse",
            "Turn your chats into insights. Read tone, questions, reciprocity and next steps.",
            "hero_analyse.jpg")

first, second, third, fourth = st.columns(4)

with first, chrome.card("upload", "upload", "Upload Chat", "Analyse a conversation screenshot"):
    uploaded = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        label_visibility="collapsed",
    )

with second, chrome.card("insights", "bars", "Get Insights", "Tone, signals and a suggested move"):
    chrome.jump("results", "Go to your results")

with third, chrome.card("patterns", "nodes", "Spot Patterns", "Look back over your past reads"):
    st.page_link("pages/history.py", label="→")

with fourth, chrome.card("moves", "target", "Next Moves", "Decide what to do next"):
    st.page_link("pages/decision_mode.py", label="→")

chrome.anchor("results")


def recent_panel():
    rows = get_history(3)
    names = {"Screenshot": "Screenshot chat", "Text": "Pasted message", "Decision": "Decision"}
    listing, art = st.columns([4, 1], vertical_alignment="bottom")

    with listing, st.container(key="panel_recent"):
        st.markdown('<div class="panel-title">Recent Analyses</div>', unsafe_allow_html=True)
        st.markdown(
            "".join(
                f'<div class="row"><span>💬 {names.get(row["input_type"], "Analysis")}</span>'
                f'<span class="badge">{row["vibe"]}</span>'
                f'<small>{row["created_at"][:16].replace("T", " ")}</small></div>'
                for row in rows
            ) or '<div class="row"><span>Nothing analysed yet. Upload a chat to start.</span></div>',
            unsafe_allow_html=True,
        )
        st.page_link("pages/history.py", label="View all", icon=":material/arrow_forward:")

    with art:
        st.markdown(f'<img class="decor" alt="" src="{data_uri("decor_analyse.jpg")}">', unsafe_allow_html=True)


if not uploaded:
    recent_panel()
    st.stop()


# ============================================================
# VALIDATE FILE
# ============================================================

image_hash = hashlib.sha256(uploaded.getvalue()).hexdigest()

# A different image must never sit above an older result.
if st.session_state.get("analysis_image_hash") != image_hash:
    st.session_state.pop("analysis_image_hash", None)
    st.session_state.pop("last_analysis", None)
    st.session_state.pop("last_conversation", None)
    st.session_state.pop("reply_lab_result", None)

try:
    with Image.open(uploaded) as probe:
        probe.verify()
    uploaded.seek(0)

except Exception:
    st.error(
        "This file could not be read as an image. "
        "Upload a valid PNG, JPG or WEBP screenshot."
    )
    st.stop()


# ============================================================
# SOURCE IMAGE
# ============================================================

with st.container(border=True):

    st.markdown(
        '<div class="card-tag">SOURCE IMAGE</div>',
        unsafe_allow_html=True,
    )

    st.image(
        uploaded,
        width="stretch",
    )


# ============================================================
# INTELLIGENCE SCAN
# ============================================================

if st.button(
    "RUN FULL INTELLIGENCE SCAN →",
    width="stretch",
    type="primary",
):

    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    with st.spinner("Extracting visible conversation..."):

        try:
            ocr_result = extract_text(uploaded)

        except Exception as exc:
            st.error(f"OCR failed: {exc}")
            st.stop()


    # --------------------------------------------------------
    # NORMALIZE OCR RESULT
    # --------------------------------------------------------

    if isinstance(ocr_result, tuple):

        text = (
            ocr_result[0]
            if len(ocr_result) > 0
            else ""
        )

        message = (
            ocr_result[1]
            if len(ocr_result) > 1
            else None
        )

    else:

        text = str(
            ocr_result or ""
        )

        message = None


    # --------------------------------------------------------
    # VALIDATE OCR
    # --------------------------------------------------------

    text = text.strip()

    if not text:

        st.error(
            message
            or "No readable conversation text was detected."
        )

        st.stop()


    # --------------------------------------------------------
    # SHOW OCR RESULT
    # --------------------------------------------------------

    with st.expander("OCR result", expanded=False):

        st.text(text)


    # --------------------------------------------------------
    # ANALYSIS
    # --------------------------------------------------------

    with st.spinner(
        "Analyzing conversational signals..."
    ):

        try:
            result = analyze(text)

        except Exception as exc:
            st.error(
                f"Conversation analysis failed: {exc}"
            )
            st.stop()


    # --------------------------------------------------------
    # SAVE SESSION STATE
    # --------------------------------------------------------

    st.session_state.last_conversation = text
    st.session_state.last_analysis = result
    st.session_state.analysis_image_hash = image_hash
    st.session_state.pop("reply_lab_result", None)


    # --------------------------------------------------------
    # SAVE HISTORY
    # --------------------------------------------------------

    save_history(
        "Screenshot",
        text,
        result["vibe"],
        result["confidence"],
    )


# ============================================================
# LOAD LATEST RESULT
# ============================================================

result = st.session_state.get(
    "last_analysis"
)


if not result:
    st.stop()


# ============================================================
# SIGNAL OVERVIEW
# ============================================================

st.markdown(
    '<div class="section-head">Signal overview</div>',
    unsafe_allow_html=True,
)

a, b, c, d = st.columns(4)


overview = [
    (
        a,
        result["confidence"],
        "CONFIDENCE",
    ),
    (
        b,
        result["decision"],
        "DECISION",
    ),
    (
        c,
        result["vibe"],
        "VIBE",
    ),
    (
        d,
        result["archetype"],
        "ARCHETYPE",
    ),
]


for col, value, label in overview:

    with col:

        st.markdown(
            f"""
<div class="evidence">

<div class="evidence-label">
{label}
</div>

<div class="evidence-value">
{value}
</div>

</div>
""",
            unsafe_allow_html=True,
        )


# ============================================================
# EXECUTIVE INTERPRETATION
# ============================================================

st.markdown(
    '<div class="section-head">Executive interpretation</div>',
    unsafe_allow_html=True,
)

st.info(
    result["summary"]
)


# ============================================================
# CONVERSATION DNA
# ============================================================

st.markdown(
    '<div class="section-head">Conversation DNA</div>',
    unsafe_allow_html=True,
)


for signal in result["signals"]:

    value = int(
        signal["value"] * 100
    )

    left, right = st.columns(
        [5, 1]
    )

    with left:

        st.write(
            f'**{signal["label"]}**'
        )

        st.progress(
            value
        )

        st.caption(
            signal["detail"]
        )

    with right:

        st.markdown(
            f"""
<div class="signal-number">
{value}%
</div>

<div class="signal-caption">
signal
</div>
""",
            unsafe_allow_html=True,
        )


# ============================================================
# DECISION BRIEF
# ============================================================

st.markdown(
    '<div class="section-head">Decision brief</div>',
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="soft-panel">

<div class="card-tag">
NEXT BEST MOVE
</div>

<h3>
{result["next_move"]}
</h3>

<p>
{result["reasoning"]}
</p>

</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# RAG EVIDENCE
# ============================================================

st.markdown(
    '<div class="section-head">RAG evidence</div>',
    unsafe_allow_html=True,
)


for item in result["rag_results"]:

    with st.container(border=True):

        st.caption(
            item["category"].upper()
        )

        st.subheader(
            item["title"]
        )

        st.write(
            item["content"]
        )

        st.caption(
            "Retrieval relevance: "
            f'{round(item["retrieval_score"] * 100)}%'
        )


# ============================================================
# RESPONSE MATRIX
# ============================================================

st.markdown(
    '<div class="section-head">Response matrix</div>',
    unsafe_allow_html=True,
)


styles = [
    (
        "😎 CONFIDENT",
        "confident",
    ),
    (
        "🔥 FLIRTY",
        "flirty",
    ),
    (
        "😂 FUNNY",
        "funny",
    ),
    (
        "💜 SWEET",
        "sweet",
    ),
    (
        "🧊 CHILL",
        "chill",
    ),
]


for label, key in styles:

    with st.container(border=True):

        st.markdown(
            f'<div class="reply-label">{label}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="reply-text">{result["replies"][key]}</div>',
            unsafe_allow_html=True,
        )

        if st.button(
            f"Save {key}",
            key=f"save_reply_{key}",
            width="stretch",
        ):

            save_item(
                "Screenshot Reply",
                label,
                result["replies"][key],
            )

            st.toast(
                "Saved."
            )


# ============================================================
# CONTINUE
# ============================================================

if st.button(
    "✍️ Continue in Reply Lab →",
    width="stretch",
):

    st.switch_page(
        "pages/reply_lab.py"
    )


# ============================================================
# WARNING
# ============================================================

st.warning(
    result["warning"]
)