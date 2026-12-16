"""Top bar, page hero, paper cards and photo tiles shared by the inner pages."""
from html import escape

import streamlit as st

from core.assets import data_uri

TABS = [
    ("analyse", "Analyse", "screenshot"),
    ("craft", "Craft", "reply_lab"),
    ("plan", "Plan", "date_ideas"),
    ("explore", "Explore", "dating_tips"),
]


def _search():
    query = st.session_state.get("top_search", "").strip()
    if query:
        st.session_state.search_query = query
        st.session_state.top_search = ""
        st.session_state.go_search = True


def topbar(active=None):
    if st.session_state.pop("go_search", False):
        st.switch_page("pages/dating_tips.py")

    with st.container(key="topbar", horizontal=True, vertical_alignment="center"):
        with st.container(key="top_lab", width="content"):
            with st.popover("Lab Mode"):
                st.page_link("pages/decision_mode.py", label="Decision Mode", icon=":material/alt_route:")
                st.page_link("pages/how_it_works.py", label="How It Works", icon=":material/info:")
        for key, label, page in TABS:
            with st.container(key="tab_on" if key == active else f"top_{key}", width="content"):
                st.page_link(f"pages/{page}.py", label=label)
        st.space("stretch")
        with st.container(key="top_search_box", width=330):
            st.text_input("Search dating guidance", key="top_search", on_change=_search,
                          placeholder="Search dating guidance…", label_visibility="collapsed",
                          icon=":material/search:")
        with st.container(key="top_bell", width="content"):
            st.page_link("pages/history.py", label="History", icon=":material/notifications:")
        with st.container(key="top_avatar", width="content"):
            st.page_link("pages/settings.py", label="A", help="Your settings and data")


def hero(line1, line2, copy, art):
    left, right = st.columns([1, 1.15], vertical_alignment="center")
    with left:
        st.markdown(
            f'<h1 class="hero-title">{line1}<br>{line2}</h1><div class="hero-rule"></div>'
            f'<p class="hero-copy">{copy}</p>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(f'<img class="hero-art" alt="" src="{data_uri(art)}">', unsafe_allow_html=True)


def card(key, icon, title, copy):
    """A paper card. Put its one control inside the returned container."""
    box = st.container(key=f"card_{key}")
    box.markdown(
        f'<div class="pc-icon" style="--icon:url(\'{_icon(icon)}\')"></div>'
        f'<div class="pc-title">{escape(title)}</div><div class="pc-copy">{escape(copy)}</div>',
        unsafe_allow_html=True,
    )
    return box


def tile(key, image, label):
    """A photo tile with its button. Returns True when pressed."""
    with st.container(key=f"tile_{key}"):
        st.markdown(f'<img class="tile-img" alt="" src="{data_uri(image)}">', unsafe_allow_html=True)
        return st.button(label, key=f"pick_{key}", width="stretch")


def anchor(name):
    st.markdown(f'<div id="{name}" class="anchor"></div>', unsafe_allow_html=True)


def jump(name, label):
    st.markdown(f'<a class="pc-go" href="#{name}" target="_self" aria-label="{escape(label)}">→</a>',
                unsafe_allow_html=True)


_PATHS = {
    "upload": "M12 16V4M7 9l5-5 5 5M4 15v5h16v-5",
    "bars": "M4 20v-6h3v6zM10.5 20V9h3v11zM17 20V4h3v16z",
    "nodes": "M3 5a2 2 0 1 0 4 0 2 2 0 1 0-4 0M17 5a2 2 0 1 0 4 0 2 2 0 1 0-4 0M10 12a2 2 0 1 0 4 0 2 2 0 1 0-4 0M3 19a2 2 0 1 0 4 0 2 2 0 1 0-4 0M17 19a2 2 0 1 0 4 0 2 2 0 1 0-4 0M6.5 6.5l4 4M17.5 6.5l-4 4M6.5 17.5l4-4M17.5 17.5l-4-4",
    "target": "M12 3a9 9 0 1 0 9 9M12 8a4 4 0 1 0 4 4M12 12l8-8M16 4h4v4",
    "spark": "M10 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 3v5M16.500 5.500h5",
    "mask": "M5 4h14v8a7 7 0 0 1-14 0zM9 9h.01M15 9h.01M9 14q3 2 6 0",
    "cycle": "M5 9a7 7 0 0 1 12-3l2 2M19 3v5h-5M19 15a7 7 0 0 1-12 3l-2-2M5 21v-5h5",
    "layers": "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5M3 17l9 5 9-5",
    "bolt": "M13 2L5 13h6l-1 9 9-12h-6z",
    "calendar": "M4 6h16v15H4zM4 10h16M8 3v5M16 3v5M9 15h.01M15 15h.01",
    "peak": "M2 20L9 7l4 7 3-4 6 10z",
    "sliders": "M3 6h11M18 6h3M16 4v4M3 12h3M10 12h11M8 10v4M3 18h11M18 18h3M16 16v4",
    "balloon": "M12 3a6 6 0 0 1 6 6c0 4-4 7-6 8-2-1-6-4-6-8a6 6 0 0 1 6-6zM10 18h4v4h-4zM9 9q0 4 3 8 3-4 3-8",
    "chat": "M3 5h12v9H9l-4 3v-3H3zM15 9h6v8h-2v3l-4-3h-4v-3",
    "leaf": "M12 21V10M12 12C6 12 4 8 4 5c5 0 8 2 8 7zM12 10c0-5 3-7 8-7 0 4-3 7-8 7z",
    "gift": "M4 10h16v11H4zM3 7h18v3H3zM12 7v14M12 7C8 7 6 3 9 3s3 4 3 4 0-4 3-4 1 4-3 4",
}


def _icon(name):
    import base64
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" '
           f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="{_PATHS[name]}"/></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
