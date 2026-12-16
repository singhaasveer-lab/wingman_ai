"""Desktop home screen: the design artwork with live text and real links on top.

The stage fills the window. In a window wider than 16:9 it first trims up to the
bottom strip of desk, then stretches the rest sideways.

All coordinates are pixels on the 1600 x 900 artwork in assets/lab.jpg.
"""
import os
from html import escape

import streamlit as st

from core.art import signal_map_uri
from core.assets import data_uri

W, H = 1600, 900

# key: (x, y, width, height, page, accessible label)
LINKS = {
    "nav_home": (32, 170, 214, 48, "home", "Home"),
    "nav_screenshot": (32, 224, 214, 48, "screenshot", "Screenshot Intelligence"),
    "nav_reply": (32, 275, 214, 48, "reply_lab", "Reply Lab"),
    "nav_date": (32, 325, 214, 48, "date_ideas", "Date Ideas"),
    "nav_tips": (32, 375, 214, 48, "dating_tips", "Dating Intelligence"),
    "nav_saved": (32, 442, 214, 45, "saved", "Saved"),
    "nav_history": (32, 488, 214, 45, "history", "History"),
    "nav_settings": (32, 534, 214, 45, "settings", "Settings"),
    "tab_analyse": (474, 22, 74, 36, "screenshot", "Analyse"),
    "tab_craft": (560, 22, 56, 36, "reply_lab", "Craft"),
    "tab_plan": (628, 22, 50, 36, "date_ideas", "Plan"),
    "tab_explore": (692, 22, 70, 36, "dating_tips", "Explore"),
    "search": (1094, 22, 366, 36, "dating_tips", "Search the dating guidance"),
    "bell": (1482, 19, 40, 40, "history", "Recent analyses"),
    "avatar": (1540, 18, 42, 42, "settings", "Your settings and data"),
    "hot_screenshot": (317, 380, 226, 188, "screenshot", "Open Screenshot Intelligence"),
    "hot_reply": (558, 380, 222, 188, "reply_lab", "Open Reply Lab"),
    "hot_date": (797, 380, 223, 188, "date_ideas", "Open Date Ideas"),
    "hot_tips": (1035, 380, 210, 188, "dating_tips", "Open Dating Intelligence"),
    "view_all": (1484, 334, 90, 30, "history", "View all"),
    "quick_scan": (987, 641, 292, 41, "screenshot", "Analyse a chat screenshot"),
    "quick_reply": (987, 693, 292, 41, "reply_lab", "Get a better reply"),
    "quick_date": (987, 745, 292, 41, "date_ideas", "Plan a date"),
}

LAB_MODE = (312, 21, 137, 38)

ICONS = {"Screenshot": "🖼️", "Decision": "🧭", "Text": "💬"}


def box(x, y, width, height):
    return (f"left:{x / W:.4%};top:{y / H:.4%};"
            f"width:{width / W:.4%};height:{height / H:.4%};")


def _css():
    rules = "".join(
        f".st-key-stage .st-key-hs_{key}{{{box(*spot[:4])}}}" for key, spot in LINKS.items()
    )
    # each folder card shows its own slice of the artwork, so it can lift on hover
    lifts = "".join(
        f".st-key-stage .st-key-hs_{key} a{{background-size:{W / w:.4%} {H / h:.4%};"
        f"background-position:{x / (W - w):.4%} {y / (H - h):.4%};}}"
        for key, (x, y, w, h, *_) in LINKS.items() if key.startswith("hot_")
    )
    return f"""<style>
.st-key-compact{{display:none}}
.st-key-stage{{position:relative;flex:none;width:min(100vw,232vh);margin:0 auto;gap:0;
  height:clamp(100vh,56.25vw,108.4vh);
  container-type:inline-size;background:url({data_uri('lab.jpg')}) center/100% 100% no-repeat}}
.st-key-stage div:is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]){{position:static}}
.st-key-stage [class*="st-key-hs_"],.st-key-stage .st-key-lab_mode{{position:absolute!important;z-index:2;overflow:hidden;min-height:0;gap:0}}
.st-key-stage [data-testid="stPageLink"],.st-key-stage [data-testid="stPageLink"] a{{
  position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;background-color:transparent;
  border-radius:10px;opacity:1}}
.st-key-stage [data-testid="stPageLink"] a *{{opacity:0}}
.st-key-stage [data-testid="stPageLink"] a:hover,.st-key-stage [data-testid="stPageLink"] a:focus-visible{{
  background-color:rgba(255,226,196,.16);box-shadow:0 0 0 2px rgba(255,205,160,.55)}}
.st-key-stage .st-key-lab_mode{{{box(*LAB_MODE)}}}
.st-key-stage{{--art:url({data_uri('lab.jpg')});animation:wm-fade .6s ease backwards}}
.st-key-stage [class*="st-key-hs_hot_"]{{overflow:visible}}
.st-key-stage [class*="st-key-hs_hot_"] a{{transition:translate .25s ease,box-shadow .25s ease}}
{lifts}
.st-key-stage [class*="st-key-hs_hot_"] a:is(:hover,:focus-visible){{translate:0 -8px;background-image:var(--art);
  box-shadow:0 18px 26px rgba(0,0,0,.45),0 0 22px rgba(255,190,130,.45)}}
.stage-glow{{position:absolute;pointer-events:none;border-radius:50%;mix-blend-mode:screen;
  background:radial-gradient(closest-side,rgba(255,170,90,.55),transparent);animation:wm-pulse 3.6s ease-in-out infinite}}
@keyframes wm-pulse{{0%,100%{{opacity:.25;scale:.92}}50%{{opacity:.8;scale:1.06}}}}
.stage-text{{animation:wm-rise .7s ease .15s backwards}}
.act{{animation:wm-rise .5s ease backwards}}
.st-key-lab_mode [data-testid="stPopover"],.st-key-lab_mode button{{position:absolute;inset:0;width:100%;height:100%;min-height:0;
  background:transparent!important;border:0!important;border-radius:20px}}
.st-key-lab_mode button *{{opacity:0}}
.stage-text{{position:absolute;z-index:1;color:#f3e8da;white-space:nowrap;overflow:hidden;
  font-family:"Inter","Segoe UI",system-ui,sans-serif;line-height:1.2}}
.act{{position:absolute;display:flex;align-items:center;color:#2b1d16;font-size:.95cqw}}
.act i{{position:absolute;left:0;display:flex;align-items:center;justify-content:center;width:12.3%;
  height:100%;border-radius:22%;background:#d9a9a4;font-style:normal}}
.act span{{position:absolute;left:18%}}
.act small{{position:absolute;right:0;font-size:.8cqw;color:#5d4a3e}}
.sr-only{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
.act-rule{{position:absolute;background:rgba(43,29,22,.16)}}
.stage-map{{position:absolute;z-index:1;object-fit:fill;border-radius:10px}}
@media (min-width:1000px){{
  section[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],
  [data-testid="stExpandSidebarButton"],header[data-testid="stHeader"]{{display:none}}
  [data-testid="stMainBlockContainer"]{{max-width:none;padding:0}}
  [data-testid="stMain"]{{overflow:hidden}}
  [data-testid="stMainBlockContainer"]>[data-testid="stVerticalBlock"]{{gap:0}}
}}
@media (max-width:999px){{.st-key-stage{{display:none}}.st-key-compact{{display:flex}}}}
{rules}
</style>"""


def _text(x, y, width, height, size, content, colour="#f3e8da"):
    return (f'<div class="stage-text" style="{box(x, y, width, height)}'
            f'font-size:{size / W * 100:.3f}cqw;color:{colour}">{content}</div>')


def render(greeting, activity, analysis):
    """activity is a list of (input_type, name, age) from the real history."""
    name = escape(os.getenv("WINGMAN_NAME", "Aasveer"))
    live = _text(322, 96, 330, 24, 16, f"{greeting}, {name} 👋")
    live += f'<div class="stage-glow" style="{box(62, 600, 180, 210)}"></div>'
    live += f'<div class="stage-glow" style="{box(890, -55, 220, 150)}animation-delay:-1.8s;"></div>'
    live += '<h1 class="sr-only">The Conversation Lab</h1>'

    if activity:
        for index, (kind, label, age) in enumerate(activity[:3]):
            live += (f'<div class="act" style="{box(1284, 379 + index * 50, 290, 38)}animation-delay:{.25 + index * .12:.2f}s;">'
                     f'<i>{ICONS.get(kind, "✨")}</i><span>{label}</span><small>{age}</small></div>')
            if index:
                live += (f'<div class="act-rule" style="{box(1340, 374 + index * 50, 230, 1)}"></div>')
    else:
        live += _text(1284, 392, 290, 60, 15, "Nothing yet. Your analyses show up here.", "#5d4a3e")

    signals = analysis["signals"] if analysis else []
    if signals:
        caption = "Signals measured in your latest screenshot."
        live += (f'<img class="stage-map" alt="Measured conversation signals" '
                 f'style="{box(320, 645, 616, 160)}" src="{signal_map_uri(signals)}">')
    elif analysis:
        caption = "Latest chat has a clear boundary, so nothing is scored."
    else:
        caption = "Sample view. Analyse a screenshot to map your own."
    live += _text(391, 624, 470, 20, 13, caption, "#cdbfb2")

    with st.container(key="stage"):
        st.markdown(_css() + live, unsafe_allow_html=True)

        for key, (_, _, _, _, page, label) in LINKS.items():
            with st.container(key=f"hs_{key}"):
                st.page_link(f"pages/{page}.py", label=label)

        with st.container(key="lab_mode"):
            with st.popover("Lab Mode"):
                st.page_link("pages/decision_mode.py", label="Decision Mode", icon=":material/alt_route:")
                st.page_link("pages/how_it_works.py", label="How It Works", icon=":material/info:")
