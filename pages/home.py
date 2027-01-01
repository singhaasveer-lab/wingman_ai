import os
from datetime import datetime
from html import escape

import streamlit as st

from core import chrome
from core.art import signal_map_uri
from core.assets import data_uri
from core.db import get_history
from core.stage import _wave
from core.ui import inject_css

inject_css()


def greeting(hour):
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


def ago(stamp):
    seconds = (datetime.now() - datetime.fromisoformat(stamp)).total_seconds()
    if seconds < 3600:
        return f"{max(1, int(seconds // 60))}m ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)}h ago"
    return f"{int(seconds // 86400)}d ago"


NAMES = {"Screenshot": "Chat analysis", "Decision": "Decision", "Text": "Conversation read"}
ICONS = {"Screenshot": "🖼️", "Decision": "⚖️", "Text": "💬"}

# (label, left %, top %, parallax depth)
PILLS = [("Interest", 6, 46, 12), ("Engagement", 26, 6, 16), ("Positivity", 64, 2, 14),
         ("Depth", 30, 76, 10), ("Consistency", 60, 70, 18)]
NODES = [(26, 40), (47, 26), (66, 34), (84, 52), (18, 66)]


def sample_map():
    waves = "".join(
        f'<svg class="hm-wave w{i}" viewBox="0 0 1190 130" preserveAspectRatio="none">'
        f'<path d="{_wave(a, ph)}" fill="none" stroke="{c}" stroke-width="{sw}"/></svg>'
        for i, (a, ph, c, sw) in enumerate([(26, 0.0, "#e6a0e0", 1.6), (18, 2.1, "#ff9fb8", 1.2), (32, 4.0, "#b98cff", 1.0)])
    )
    halos = "".join(f'<i class="hm-halo" style="left:{x}%;top:{y}%;animation-delay:-{i * .9:.1f}s"></i>'
                    for i, (x, y) in enumerate(NODES))
    pills = "".join(f'<b class="hm-pill" style="left:{x}%;top:{y}%;--d:{d};animation-delay:-{i * 1.3:.1f}s">{n}</b>'
                    for i, (n, x, y, d) in enumerate(PILLS))
    return f'<div class="hm-map"><div class="hm-waves">{waves}</div>{halos}{pills}</div>'


rows = get_history(3)
analysis = st.session_state.get("last_analysis")
name = escape(os.getenv("WINGMAN_NAME", "Aasveer"))

chrome.topbar()

left, right = st.columns([1, 1.35], vertical_alignment="center")
with left:
    st.markdown(
        f'<div class="home-hi">{greeting(datetime.now().hour)}, {name} 👋</div>'
        '<h1 class="hero-title">The Conversation<br>Lab</h1><div class="hero-rule"></div>'
        '<p class="hero-copy">Decode conversations, uncover context, and craft better '
        'connections with Wingman AI.</p>',
        unsafe_allow_html=True,
    )
with right:
    st.markdown(f'<img class="hero-art" alt="Pinned notes: context, emotion, intent, next move" '
                f'src="{data_uri("home_board.jpg")}">', unsafe_allow_html=True)

for column, (key, icon, title, copy, page) in zip(st.columns(4), [
    ("shot", "upload", "Screenshot Intelligence", "Extract · Analyse · Understand", "screenshot"),
    ("reply", "chat", "Reply Lab", "Craft contextual and natural responses", "reply_lab"),
    ("date", "balloon", "Date Ideas", "Personalised, practical and thoughtful suggestions", "date_ideas"),
    ("tips", "spark", "Dating Intelligence", "Insights, guidance and relationship advice", "dating_tips"),
]):
    with column, chrome.card(key, icon, title, copy):
        st.page_link(f"pages/{page}.py", label="Open", icon=":material/arrow_forward:")

mapcol, quick, recent, photo = st.columns([1.7, 1.05, 1.05, .62], vertical_alignment="top")

with mapcol, st.container(key="panel_map"):
    st.markdown('<div class="panel-title">Your Conversation Map</div>', unsafe_allow_html=True)
    signals = analysis["signals"] if analysis else []
    if signals:
        st.markdown('<div class="hm-cap">Signals measured in your latest screenshot.</div>'
                    f'<img class="hm-signals" alt="Measured conversation signals" src="{signal_map_uri(signals)}">',
                    unsafe_allow_html=True)
    else:
        caption = ("Latest chat has a clear boundary, so nothing is scored." if analysis
                   else "Sample view. Analyse a screenshot to map your own.")
        st.markdown(f'<div class="hm-cap">{caption}</div>' + sample_map(), unsafe_allow_html=True)

with quick, st.container(key="panel_quick"):
    st.markdown('<div class="panel-title">Quick Actions</div>', unsafe_allow_html=True)
    st.page_link("pages/screenshot.py", label="Analyse a chat screenshot", icon=":material/upload:")
    st.page_link("pages/reply_lab.py", label="Get a better reply", icon=":material/auto_awesome:")
    st.page_link("pages/date_ideas.py", label="Plan a date", icon=":material/calendar_month:")

with recent, st.container(key="panel_recent"):
    st.markdown('<div class="panel-title">Recent Activity</div>', unsafe_allow_html=True)
    if rows:
        st.markdown("".join(
            f'<div class="act-row"><i>{ICONS.get(r["input_type"], "✨")}</i>'
            f'<span>{NAMES.get(r["input_type"], "Analysis")}</span><small>{ago(r["created_at"])}</small></div>'
            for r in rows), unsafe_allow_html=True)
    else:
        st.markdown('<p class="hm-cap">Nothing yet. Your analyses show up here.</p>', unsafe_allow_html=True)
    st.page_link("pages/history.py", label="View all", icon=":material/arrow_forward:")

with photo:
    st.markdown(f'<img class="home-photo" alt="" src="{data_uri("home_photo.jpg")}">', unsafe_allow_html=True)

st.html("""<script>
(function(){ if (window.__wmMap) return; window.__wmMap = true;
  document.addEventListener('mousemove', function(e){
    var m = document.querySelector('.hm-map'); if (!m) return;
    var b = m.getBoundingClientRect();
    var on = e.clientX>=b.left && e.clientX<=b.right && e.clientY>=b.top && e.clientY<=b.bottom;
    m.classList.toggle('is-on', on);
    m.style.setProperty('--gx', on ? ((e.clientX-b.left)/b.width).toFixed(3) : .5);
    m.style.setProperty('--gy', on ? ((e.clientY-b.top)/b.height).toFixed(3) : .5);
  }, {passive:true});
})();
</script>""", unsafe_allow_javascript=True)
