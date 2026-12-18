"""Desktop home screen: the design artwork with live text and real links on top.

The stage fills the window. In a window wider than 16:9 it first trims up to the
bottom strip of desk, then stretches the rest sideways.

All coordinates are pixels on the 1600 x 900 artwork in assets/lab.jpg.
"""
import math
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

# Parts of the artwork that move. key: (x, y, width, height, kind, cursor depth in px)
# Each is cut out of the same picture and drawn on top of it, so the artwork stays whole.
LAYERS = {
    "flower": (636, 62, 92, 200, "flower", 10),
    "photo_couple": (708, 76, 130, 160, "photo", 8),
    "photo_chat": (840, 160, 196, 208, "photo", 6),
    "photo_cafe": (1098, 208, 130, 146, "photo", 8),
    "note_context": (856, 72, 132, 84, "note", 12),
    "note_intent": (1032, 116, 142, 84, "note", 12),
    "note_emotion": (664, 234, 118, 88, "note", 12),
    "note_next": (1039, 286, 142, 90, "note", 12),
    "heart": (100, 626, 116, 150, "heart", 4),
}

# The conversation map panel and its live labels: key: (x, y, width, height, depth)
MAP_PANEL = (316, 590, 624, 222)
MAP_PILLS = {
    "Interest": (358, 708, 70, 28, 16),
    "Engagement": (522, 652, 100, 28, 22),
    "Positivity": (773, 648, 80, 28, 18),
    "Depth": (472, 758, 68, 28, 24),
    "Consistency": (680, 755, 102, 28, 14),
}
MAP_NODES = [(397, 751), (570, 698), (717, 747), (808, 692)]


ICONS = {"Screenshot": "🖼️", "Decision": "🧭", "Text": "💬"}


def box(x, y, width, height):
    return (f"left:{x / W:.4%};top:{y / H:.4%};"
            f"width:{width / W:.4%};height:{height / H:.4%};")


def box_in(panel, x, y, width, height):
    px, py, pw, ph = panel
    return (f"left:{(x - px) / pw:.4%};top:{(y - py) / ph:.4%};"
            f"width:{width / pw:.4%};height:{height / ph:.4%};")


def _wave(amplitude, phase):
    """Two periods of a soft wave, so sliding it half its width loops without a jump."""
    points = [f"{x},{65 + amplitude * math.sin((x / 297.5) * 6.2832 + phase):.1f}"
              for x in range(0, 1191, 17)]
    return "M" + " L".join(points)


def _layer_css():
    css = ""
    for key, (x, y, w, h, kind, depth) in LAYERS.items():
        css += (f".L-{key}{{{box(x, y, w, h)}--d:{depth};background-size:{W / w:.4%} {H / h:.4%};"
                f"background-position:{x / (W - w):.4%} {y / (H - h):.4%};}}")
    return css


def _map_html():
    pills = "".join(
        f'<div class="map-pill" style="{box_in(MAP_PANEL, x, y, w, h)}--d:{d};animation-delay:-{i * 1.3:.1f}s">{name}</div>'
        for i, (name, (x, y, w, h, d)) in enumerate(MAP_PILLS.items())
    )
    halos = "".join(
        f'<div class="map-halo" style="{box_in(MAP_PANEL, x - 17, y - 17, 34, 34)}animation-delay:-{i * .9:.1f}s"></div>'
        for i, (x, y) in enumerate(MAP_NODES)
    )
    waves = "".join(
        f'<svg class="map-wave w{i}" viewBox="0 0 1190 130" preserveAspectRatio="none">'
        f'<path d="{_wave(a, ph)}" fill="none" stroke="{c}" stroke-width="{sw}"/></svg>'
        for i, (a, ph, c, sw) in enumerate([(26, 0.0, "#e6a0e0", 1.6), (18, 2.1, "#ff9fb8", 1.2), (32, 4.0, "#b98cff", 1.0)])
    )
    return (f'<div class="map-live" style="{box(*MAP_PANEL)}">'
            f'<div class="map-waves" style="{box_in(MAP_PANEL, 330, 672, 595, 130)}">{waves}</div>'
            f'{halos}{pills}</div>')


_SCRIPT = """<script>
(function(){
  if (window.__wmMotion) return; window.__wmMotion = true;
  var ev = null, raf = 0;
  function inside(r, e){ return e.clientX>=r.left && e.clientX<=r.right && e.clientY>=r.top && e.clientY<=r.bottom; }
  function frame(){
    raf = 0; var st = document.querySelector('.st-key-stage'); if (!st || !ev) return;
    var r = st.getBoundingClientRect();
    st.style.setProperty('--mx', ((ev.clientX - r.left) / r.width).toFixed(3));
    st.style.setProperty('--my', ((ev.clientY - r.top) / r.height).toFixed(3));
    st.querySelectorAll('.stage-layer').forEach(function(el){
      el.classList.toggle('is-near', inside(el.getBoundingClientRect(), ev));
    });
    var m = st.querySelector('.map-live');
    if (m){
      var b = m.getBoundingClientRect(), on = inside(b, ev);
      m.classList.toggle('is-on', on);
      m.style.setProperty('--gx', on ? ((ev.clientX - b.left) / b.width).toFixed(3) : .5);
      m.style.setProperty('--gy', on ? ((ev.clientY - b.top) / b.height).toFixed(3) : .5);
      m.querySelectorAll('.map-pill').forEach(function(p){
        p.classList.toggle('is-near', inside(p.getBoundingClientRect(), ev));
      });
    }
  }
  document.addEventListener('mousemove', function(e){ ev = e; if (!raf) raf = requestAnimationFrame(frame); }, {passive:true});
})();
</script>"""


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
  container-type:inline-size;background:url({data_uri('lab_clean.jpg')}) center/100% 100% no-repeat}}
.st-key-stage div:is([data-testid="stElementContainer"],[data-testid="stLayoutWrapper"]){{position:static}}
.st-key-stage [class*="st-key-hs_"],.st-key-stage .st-key-lab_mode{{position:absolute!important;z-index:2;overflow:hidden;min-height:0;gap:0}}
.st-key-stage [data-testid="stPageLink"],.st-key-stage [data-testid="stPageLink"] a{{
  position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;background-color:transparent;
  border-radius:10px;opacity:1}}
.st-key-stage [data-testid="stPageLink"] a *{{opacity:0}}
.st-key-stage [data-testid="stPageLink"] a:hover,.st-key-stage [data-testid="stPageLink"] a:focus-visible{{
  background-color:rgba(255,226,196,.16);box-shadow:0 0 0 2px rgba(255,205,160,.55)}}
.st-key-stage .st-key-lab_mode{{{box(*LAB_MODE)}}}
.st-key-stage{{--art:url({data_uri('lab_clean.jpg')});--mx:.5;--my:.5;animation:wm-fade .6s ease backwards}}
.st-key-stage [class*="st-key-hs_hot_"]{{overflow:visible}}
.st-key-stage [class*="st-key-hs_hot_"] a{{transition:translate .25s ease,box-shadow .25s ease}}
{lifts}
.st-key-stage [class*="st-key-hs_hot_"] a:is(:hover,:focus-visible){{translate:0 -8px;background-image:var(--art);
  box-shadow:0 18px 26px rgba(0,0,0,.45),0 0 22px rgba(255,190,130,.45)}}
.stage-glow{{position:absolute;pointer-events:none;border-radius:50%;mix-blend-mode:screen;
  background:radial-gradient(closest-side,rgba(255,170,90,.55),transparent);animation:wm-pulse 3.6s ease-in-out infinite}}
@keyframes wm-pulse{{0%,100%{{opacity:.25;scale:.92}}50%{{opacity:.8;scale:1.06}}}}
.stage-text{{animation:wm-rise .7s ease .15s backwards}}
/* moving parts of the artwork */
.stage-layer{{position:absolute;z-index:1;pointer-events:none;background-image:var(--art);background-repeat:no-repeat;
  transform:translate(calc((var(--mx) - .5) * var(--d) * 1px),calc((var(--my) - .5) * var(--d) * .7px));
  transition:transform .35s ease-out,scale .3s ease,filter .3s ease;
  -webkit-mask-image:linear-gradient(to right,transparent,#000 9px,#000 calc(100% - 9px),transparent),linear-gradient(to bottom,transparent,#000 9px,#000 calc(100% - 9px),transparent);
  -webkit-mask-composite:source-in;
  mask-image:linear-gradient(to right,transparent,#000 9px,#000 calc(100% - 9px),transparent),linear-gradient(to bottom,transparent,#000 9px,#000 calc(100% - 9px),transparent);
  mask-composite:intersect}}
.stage-layer.is-near{{scale:1.045;filter:brightness(1.1) saturate(1.08)}}
.stage-layer.photo,.stage-layer.note{{animation:wm-bob 5.5s ease-in-out infinite}}
.L-photo_chat{{animation-delay:-1.8s!important}}.L-photo_cafe{{animation-delay:-3.4s!important}}
.L-note_context{{animation-delay:-.6s!important}}.L-note_intent{{animation-delay:-2.2s!important}}
.L-note_emotion{{animation-delay:-3.1s!important}}.L-note_next{{animation-delay:-4.4s!important}}
.stage-layer.note{{animation-name:wm-flutter;animation-duration:4.2s}}
@keyframes wm-bob{{0%,100%{{translate:0 0;rotate:-.35deg}}50%{{translate:0 -3.5px;rotate:.35deg}}}}
@keyframes wm-flutter{{0%,100%{{rotate:-.9deg;translate:0 0}}50%{{rotate:.9deg;translate:0 -1.5px}}}}
.stage-layer.flower{{transform-origin:55% 100%;animation:wm-sway 4.8s ease-in-out infinite}}
@keyframes wm-sway{{0%,100%{{rotate:-1.8deg}}50%{{rotate:2deg}}}}
.stage-layer.heart{{transform-origin:50% 52%;animation:wm-beat 1.5s ease-in-out infinite;
  -webkit-mask-image:radial-gradient(ellipse 50% 50% at 50% 50%,#000 58%,transparent 100%);
  mask-image:radial-gradient(ellipse 50% 50% at 50% 50%,#000 58%,transparent 100%)}}
@keyframes wm-beat{{0%,100%{{scale:1;filter:brightness(1)}}14%{{scale:1.09;filter:brightness(1.35)}}
  28%{{scale:1.01;filter:brightness(1.05)}}42%{{scale:1.065;filter:brightness(1.25)}}70%{{scale:1;filter:brightness(1)}}}}
.heart-glow{{position:absolute;z-index:1;pointer-events:none;border-radius:50%;mix-blend-mode:screen;
  background:radial-gradient(closest-side,rgba(255,150,100,.6),transparent);animation:wm-glow 1.5s ease-in-out infinite}}
@keyframes wm-glow{{0%,100%{{opacity:.15;scale:.85}}14%{{opacity:.95;scale:1.12}}28%{{opacity:.3;scale:.95}}42%{{opacity:.8;scale:1.07}}70%{{opacity:.15;scale:.85}}}}
/* conversation map */
.map-live{{position:absolute;z-index:1;pointer-events:none;border-radius:14px;--gx:.5;--gy:.5}}
.map-live::before{{content:"";position:absolute;inset:0;border-radius:14px;opacity:0;transition:opacity .3s;
  background:radial-gradient(circle 8cqw at calc(var(--gx) * 100%) calc(var(--gy) * 100%),rgba(255,170,210,.2),transparent)}}
.map-live.is-on::before{{opacity:1}}
.map-waves{{position:absolute;overflow:hidden;mix-blend-mode:screen;
  -webkit-mask-image:linear-gradient(to right,transparent,#000 12%,#000 88%,transparent);
  mask-image:linear-gradient(to right,transparent,#000 12%,#000 88%,transparent)}}
.map-wave{{position:absolute;left:0;top:0;width:200%;height:100%;opacity:.55;
  transform:scaleY(calc(.75 + var(--gy) * .6));transition:transform .5s ease-out}}
.map-wave.w0{{animation:wm-flow 9s linear infinite}}
.map-wave.w1{{animation:wm-flow 14s linear infinite reverse;opacity:.4}}
.map-wave.w2{{animation:wm-flow 21s linear infinite;opacity:.35}}
@keyframes wm-flow{{to{{translate:-50% 0}}}}
.map-halo{{position:absolute;border-radius:50%;mix-blend-mode:screen;
  background:radial-gradient(closest-side,rgba(255,170,140,.7),transparent);animation:wm-pulse 2.8s ease-in-out infinite}}
.map-pill{{position:absolute;display:flex;align-items:center;justify-content:center;white-space:nowrap;
  border-radius:999px;border:1px solid rgba(214,170,224,.5);background:rgba(38,27,40,.82);color:#f3e8da;
  font-family:"Inter","Segoe UI",system-ui,sans-serif;font-size:.93cqw;
  box-shadow:0 0 0 rgba(255,170,220,0);
  transform:translate(calc((var(--gx) - .5) * var(--d) * 1px),calc((var(--gy) - .5) * var(--d) * .6px));
  transition:transform .3s ease-out,box-shadow .3s,border-color .3s,scale .3s;animation:wm-drift 6s ease-in-out infinite}}
.map-pill.is-near{{scale:1.1;border-color:rgba(255,190,230,.95);box-shadow:0 0 14px rgba(255,150,220,.55)}}
@keyframes wm-drift{{0%,100%{{translate:0 0}}50%{{translate:0 -3px}}}}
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
    live += f'<div class="heart-glow" style="{box(112, 650, 92, 110)}"></div>'
    live += "".join(
        f'<div class="stage-layer {kind} L-{key}" style="animation-delay:{-(i * 1.1) % 5:.1f}s"></div>'
        for i, (key, (_, _, _, _, kind, _)) in enumerate(LAYERS.items())
    )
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
    if not signals:
        live += _map_html()
    live += _text(391, 624, 470, 20, 13, caption, "#cdbfb2")

    with st.container(key="stage"):
        st.markdown(_css() + f"<style>{_layer_css()}</style>" + live, unsafe_allow_html=True)
        st.html(_SCRIPT, unsafe_allow_javascript=True)

        for key, (_, _, _, _, page, label) in LINKS.items():
            with st.container(key=f"hs_{key}"):
                st.page_link(f"pages/{page}.py", label=label)

        with st.container(key="lab_mode"):
            with st.popover("Lab Mode"):
                st.page_link("pages/decision_mode.py", label="Decision Mode", icon=":material/alt_route:")
                st.page_link("pages/how_it_works.py", label="How It Works", icon=":material/info:")
