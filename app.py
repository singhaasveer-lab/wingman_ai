import streamlit as st

from core.assets import data_uri

from core.db import initialize_database
from core.ui import inject_css
from core.warm import warm_up


# ============================================================
# WINGMAN APP CONFIG
# ============================================================

st.set_page_config(
    page_title="Wingman AI",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="auto",
)

warm_up()
initialize_database()
inject_css()


# ============================================================
# PAGE REGISTRY
# ============================================================

NAV = [
    ("home", "Home", ":material/home:"),
    ("screenshot", "Screenshot Intelligence", ":material/image:"),
    ("reply_lab", "Reply Lab", ":material/chat:"),
    ("decision_mode", "Decision Mode", ":material/alt_route:"),
    ("date_ideas", "Date Ideas", ":material/calendar_month:"),
    ("dating_tips", "Dating Intelligence", ":material/auto_awesome:"),
    None,
    ("saved", "Saved", ":material/bookmark:"),
    ("history", "History", ":material/history:"),
    ("settings", "Settings", ":material/settings:"),
    ("how_it_works", "How It Works", ":material/info:"),
]

PAGES = [
    st.Page(f"pages/{name}.py", title=title, icon=icon, default=name == "home")
    for name, title, icon in filter(None, NAV)
]

pg = st.navigation(PAGES, position="hidden")


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    with st.container(key="brand_link"):
        st.markdown(
            f'<div class="brand"><img class="brand-logo" alt="Wingman" src="{data_uri("logo.jpg")}">'
            '<div class="brand-name">Wingman AI</div>'
            '<div class="brand-sub">Your Dating Intelligence Lab</div></div>',
            unsafe_allow_html=True,
        )
        # invisible link stretched over the logo + name: click = go Home
        st.page_link("pages/home.py", label="\u200b")

    for item in NAV:
        if item is None:
            st.markdown('<div class="side-rule"></div>', unsafe_allow_html=True)
            continue
        name, title, icon = item
        if name in ("decision_mode", "how_it_works"):
            continue
        key = "nav_active" if title == pg.title else f"nav_{name}"
        with st.container(key=key):
            st.page_link(f"pages/{name}.py", label=title, icon=icon)

    st.markdown(
        f'<div class="side-heart-wrap"><img class="side-heart" alt="" src="{data_uri("heart.jpg")}"></div>',
        unsafe_allow_html=True,
    )

_INNER_JS = """<div class="wm-js"></div><script>
(function(){ if (window.__wmInner) return; window.__wmInner = true;
  var r = document.documentElement, t = 0;
  window.addEventListener('mousemove', function(e){ if (t) return;
    t = requestAnimationFrame(function(){ t = 0;
      r.style.setProperty('--ix', (e.clientX / window.innerWidth - .5).toFixed(3));
      r.style.setProperty('--iy', (e.clientY / window.innerHeight - .5).toFixed(3)); }); }, {passive:true});
})();
</script>"""
st.html(_INNER_JS, unsafe_allow_javascript=True)


pg.run()
