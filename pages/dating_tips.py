import streamlit as st

from core import chrome
from core.explore import EXPLORE, GIFTS, STARTERS
from core.rag import retrieve_context
from core.ui import inject_css

inject_css()

chrome.topbar("explore")
chrome.hero("Explore", "Ideas & Inspirations",
            "Date ideas, conversation openers, relationship tips and gift ideas.",
            "hero_explore.jpg")


def show(title, items):
    st.session_state.explore_list = (title, items)


first, second, third, fourth = st.columns(4)

with first, chrome.card("ideas", "balloon", "Date Ideas", "Plans by vibe, season and budget"):
    st.page_link("pages/date_ideas.py", label="→")

with second, chrome.card("starters", "chat", "Conversation Starters", "Break the ice with natural openers"):
    if st.button("Show openers", key="show_starters"):
        show("Conversation Starters", STARTERS)

with third, chrome.card("tips", "leaf", "Relationship Tips", "Build stronger, healthier connections"):
    chrome.jump("library", "Relationship tips")

with fourth, chrome.card("gifts", "gift", "Gift Ideas", "Thoughtful suggestions for someone special"):
    if st.button("Show ideas", key="show_gifts"):
        show("Gift Ideas", GIFTS)

with st.container(key="panel_try_these"):
    st.markdown('<div class="panel-title">Ideas To Try ✨</div>', unsafe_allow_html=True)
    for index, (column, name) in enumerate(zip(st.columns(4), EXPLORE)):
        with column:
            if chrome.tile(f"idea{index}", f"idea_{index}.jpg", name):
                show(name, EXPLORE[name])

if "explore_list" in st.session_state:
    title, items = st.session_state.explore_list
    with st.container(key="panel_list"):
        st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)
        st.markdown("\n".join(f"- {item}" for item in items))

chrome.anchor("library")
st.markdown('<div class="section-head">Ask the knowledge layer</div>', unsafe_allow_html=True)

question = st.text_input(
    "Search",
    value=st.session_state.pop("search_query", ""),
    placeholder="What should I do if the conversation suddenly goes quiet?",
)

if question:
    st.markdown('<div class="section-sub">Top retrieved guidance</div>', unsafe_allow_html=True)
    for item in retrieve_context(question, top_k=4):
        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.caption(item["category"].upper())
                st.subheader(item["title"])
                st.write(item["content"])
            with right:
                st.metric("Relevance", f'{round(item["retrieval_score"] * 100)}%')

selected = st.selectbox(
    "Browse a category",
    ["First date", "Texting", "Flirting", "Conversation", "Confidence", "After the date", "Common mistakes"],
)

for item in retrieve_context(selected, top_k=5):
    st.markdown(
        f'<div class="article-card"><div class="article-category">{item["category"].upper()}</div>'
        f'<div class="article-title">{item["title"]}</div>'
        f'<div class="article-copy">{item["content"]}</div></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="soft-panel"><div class="card-tag">Wingman principle</div><h3>Patterns beat guesses.</h3>'
    '<p>One message rarely explains an entire interaction. Consistency, reciprocity, effort and context '
    'are stronger evidence.</p></div>',
    unsafe_allow_html=True,
)
