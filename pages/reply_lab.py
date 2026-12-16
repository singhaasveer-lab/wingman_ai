import streamlit as st

from core import chrome
from core.assets import data_uri
from core.coach import analyze
from core.db import save_history, save_item
from core.ui import inject_css

inject_css()

chrome.topbar("craft")
chrome.hero("Reply", "Crafting Lab",
            "Paste a message or bring a screenshot read, then shape a reply in the tone you want.",
            "hero_craft.jpg")

for column, (key, icon, title, copy, target) in zip(st.columns(4), [
    ("smart", "spark", "Smart Reply", "A reply that fits how the chat reads", "try"),
    ("tone", "mask", "Tone Switch", "Confident, Flirty, Funny, Sweet or Chill", "compose"),
    ("rework", "cycle", "Rework", "Change boldness or length and build again", "compose"),
    ("options", "layers", "Multiple Options", "See five reply styles side by side", "options"),
]):
    with column, chrome.card(key, icon, title, copy):
        chrome.jump(target, title)

chrome.anchor("try")
panel, art = st.columns([4, 1], vertical_alignment="bottom")

with panel, st.container(key="panel_try"):
    st.markdown('<div class="panel-title">Try It Now</div>', unsafe_allow_html=True)
    message = st.text_area(
        "Message", placeholder="Paste the message here…", label_visibility="collapsed", height=90,
    )
    if st.button("Generate Replies ✨", type="primary"):
        if message.strip():
            result = analyze(message)
            st.session_state.last_conversation = message.strip()
            st.session_state.last_analysis = result
            st.session_state.pop("reply_lab_result", None)
            save_history("Text", message.strip(), result["vibe"], result["confidence"])
        else:
            st.warning("Paste a message first.")

with art:
    st.markdown(f'<img class="decor" alt="" src="{data_uri("decor_craft.jpg")}">', unsafe_allow_html=True)

analysis = st.session_state.get(
    "last_analysis"
)

if not analysis:
    chrome.anchor("compose")
    chrome.anchor("options")
    st.page_link("pages/screenshot.py", label="Or start from a screenshot", icon=":material/upload:")
    st.stop()


st.markdown(
    f"""
<div class="lab-preview">

<div class="lab-preview-label">
CURRENT SIGNAL
</div>

<div class="lab-message"
style="font-size:1rem;">
{analysis["vibe"]}
</div>

<p>
{analysis["summary"]}
</p>

</div>
""",
    unsafe_allow_html=True,
)

chrome.anchor("compose")
st.markdown(
    '<div class="section-head">Compose your strategy</div>',
    unsafe_allow_html=True,
)

a, b = st.columns(2)

with a:

    intent = st.selectbox(
        "Intent",
        [
            "Keep the conversation going",
            "Flirt without overdoing it",
            "Ask them out",
            "Recover from an awkward moment",
            "Be confident without chasing",
            "End the conversation gracefully",
        ],
    )

with b:

    tone = st.selectbox(
        "Communication style",
        [
            "Confident",
            "Flirty",
            "Funny",
            "Sweet",
            "Chill",
        ],
    )


a, b = st.columns(2)

with a:

    boldness = st.slider(
        "Boldness",
        1,
        10,
        6,
    )

with b:

    length = st.select_slider(
        "Length",
        [
            "Short",
            "Natural",
            "Detailed",
        ],
        value="Natural",
    )


if st.button(
    "BUILD RESPONSE →",
    use_container_width=True,
    type="primary",
):

    reply = analysis["replies"][
        tone.lower()
    ]

    if analysis.get("boundary"):

        pass

    elif tone == "Flirty" and boldness >= 8:

        reply = (
            reply.rstrip(".")
            + " I think you know exactly what you're doing 😏"
        )

    elif tone == "Confident" and boldness >= 8:

        reply = (
            reply.rstrip(".")
            + " So when are we fixing that?"
        )

    elif tone == "Funny" and boldness >= 8:

        reply = (
            reply.rstrip(".")
            + " I'm starting to think this was your plan all along 😂"
        )

    elif tone == "Sweet" and boldness <= 3:

        reply = (
            "No pressure 😊 "
            + reply
        )

    if length == "Short" and not analysis.get("boundary"):

        reply = (
            reply.split(".")[0]
            .strip()
        )

    st.session_state.reply_lab_result = {
        "reply": reply,
        "tone": tone,
        "intent": intent,
        "boldness": boldness,
    }


response = st.session_state.get("reply_lab_result")

if response:

    st.markdown('<div class="section-head">Draft</div>', unsafe_allow_html=True)

    with st.container(border=True):

        st.markdown(
            f'<div class="lab-preview"><div class="lab-preview-label">{response["tone"].upper()}</div>'
            f'<div class="lab-message">{response["reply"]}</div>'
            f'<p>{response["intent"]} · boldness {response["boldness"]}/10</p></div>',
            unsafe_allow_html=True,
        )

        a, b = st.columns(2)

        with a:
            if st.button("❤️ Save", width="stretch"):
                save_item("Reply Lab", f'{response["tone"]} · {response["intent"]}', response["reply"])
                st.toast("Saved.")

        with b:
            if st.button("↻ Rework", width="stretch"):
                st.session_state.pop("reply_lab_result", None)
                st.rerun()


chrome.anchor("options")
st.markdown(
    '<div class="section-head">Strategy matrix</div>',
    unsafe_allow_html=True,
)

for label, key in [
    ("CONFIDENT", "confident"),
    ("FLIRTY", "flirty"),
    ("FUNNY", "funny"),
    ("SWEET", "sweet"),
    ("CHILL", "chill"),
]:

    with st.container(border=True):

        st.markdown(
            f'<div class="reply-label">{label}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="reply-text">{analysis["replies"][key]}</div>',
            unsafe_allow_html=True,
        )