"""Wingman design system: "The Conversation Lab".

All styling lives here so pages share one look. Only system fonts are used,
so no page load calls an external service.
"""
import streamlit as st

from core.assets import data_uri, font_faces

_CSS = """
<style>
:root{
  --ink:#2b1d16; --ink-soft:#5d4a3e; --paper:#efe2cd; --cream:#f3e8da;
  --muted:#b7a596; --coral:#e8776b; --string:#b8322f; --panel:#231a17;
  --line:rgba(243,232,218,.13);
  --serif:"Playfair Display",Georgia,"Times New Roman",serif;
  --hand:"Caveat","Segoe Print",cursive;
  --sans:"Inter","Segoe UI",system-ui,sans-serif;
}
.stApp{
  background:
    radial-gradient(circle at 62% -8%,rgba(255,176,92,.20),transparent 38%),
    radial-gradient(circle at 0% 100%,rgba(232,119,107,.09),transparent 34%),
    #181210;
}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stMainBlockContainer"]{max-width:1240px;padding:2.6rem 2rem 5rem}
/* fit the window: scale the whole page with its width, so a 125% Windows display
   looks like the home screen instead of zoomed in */
@media (min-width:1000px){
  html{font-size:clamp(12px,.83vw,16px)}
  section[data-testid="stSidebar"]{width:17rem!important;min-width:17rem!important}
  [data-testid="stMainBlockContainer"]{max-width:100rem;padding:2rem 2.2rem 4rem}
}

/* sidebar */
section[data-testid="stSidebar"]{
  background:linear-gradient(180deg,#211714,#140e0c);
  border-right:1px solid var(--line);
}
section[data-testid="stSidebar"] a{border-radius:6px;padding:.5rem .7rem;transition:background .15s,transform .15s}
section[data-testid="stSidebar"] a:hover{transform:translateX(2px)}
section[data-testid="stSidebar"] .st-key-nav_active a{background:var(--paper) url(__PAPER__) center/100% 100%;box-shadow:0 5px 14px rgba(0,0,0,.35)}
section[data-testid="stSidebar"] .st-key-nav_active a *{color:var(--ink)!important;font-weight:700}
.brand{text-align:center;padding:0 0 .9rem;border-bottom:1px solid var(--line);margin-bottom:.6rem}
.brand-mark{font:italic 700 2.6rem var(--serif);color:var(--coral);line-height:1}
.brand-name{font:700 1.35rem var(--serif);color:var(--cream)}
.brand-sub{font-size:.75rem;color:var(--muted)}
.brand-logo{width:62px;border-radius:8px}
.side-heart{display:block;width:150px;margin:1rem auto 0;border-radius:14px;opacity:.95;
  mask-image:radial-gradient(closest-side,#000 70%,transparent)}
.side-rule{border-top:1px solid var(--line);margin:.5rem 0}

/* type */
h1,h2,h3{font-family:var(--serif)!important}
.page-kicker{color:var(--coral);font-size:.72rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase}
.page-title,.editorial-hero h1,.date-hero h1,.decision-banner h1,.forensic-head h1{
  font-family:var(--serif)!important;color:var(--cream);font-size:clamp(2.1rem,4.2vw,3.4rem);
  line-height:1.08;font-weight:700;margin:.3rem 0}
.page-title span,.editorial-hero span,.date-hero span,.decision-banner span,.forensic-head span{color:var(--coral)}
.page-copy{color:var(--muted);max-width:720px;line-height:1.7;margin:.6rem 0 1.2rem}
.section-head{font:700 1.4rem var(--serif);color:var(--cream);margin-top:1.8rem}
.section-sub{color:var(--muted);font-size:.85rem;margin:.2rem 0 .9rem}
.date-hero,.decision-banner,.forensic-head,.editorial-hero{
  padding:1.6rem 1.8rem;border:1px solid var(--line);border-radius:14px;margin-bottom:.8rem;
  background:linear-gradient(135deg,rgba(255,176,92,.10),rgba(35,26,23,.9) 45%)}
.date-hero p,.decision-banner p,.forensic-head p,.editorial-hero p{color:var(--muted);max-width:740px}

/* surfaces */
.card,.metric-card,.analysis-band,.dark-panel,.evidence,.decision-result,.search-panel{
  background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:1.1rem 1.2rem}
.decision-result{border-left:4px solid var(--coral)}
.card-tag,.metric-label,.evidence-label,.reply-label,.article-category,.lab-preview-label,.date-num{
  color:var(--coral);font-size:.68rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase}
.card-title,.article-title,.date-title{font:700 1.12rem var(--serif);margin-top:.4rem}
.card-copy,.article-copy,.date-copy{color:var(--muted);font-size:.9rem;line-height:1.6;margin-top:.4rem}
.metric-value,.evidence-value,.signal-number{font:700 1.35rem var(--serif);color:var(--cream);margin-top:.3rem}
.signal-caption{color:var(--muted);font-size:.72rem}
.article-card{padding:1.1rem 0;border-bottom:1px solid var(--line)}
.reply-text{line-height:1.6;margin-top:.35rem}

/* paper */
.soft-panel,.lab-preview,.hero,.date-card{
  background:var(--paper);color:var(--ink);border-radius:6px 12px 8px 14px;padding:1.3rem 1.4rem;
  box-shadow:0 14px 28px rgba(0,0,0,.35)}
.soft-panel *,.lab-preview *,.hero *,.date-card *{color:var(--ink)!important}
.soft-panel .card-tag,.lab-preview-label,.hero .card-tag,.date-card .date-num{color:#9c3428!important}
.lab-message{font:600 1.3rem var(--serif);margin-top:.6rem;line-height:1.5}
.date-card{min-height:230px;margin-bottom:.8rem}
.date-price{margin-top:.9rem;font-weight:700}

/* controls */
.stButton>button{border-radius:8px;min-height:2.7rem;font-weight:600;transition:transform .15s,border-color .15s}
.stButton>button:hover{transform:translateY(-1px);border-color:var(--coral)}
.stButton>button[kind="primary"]{color:#24130f}
[data-testid="stFileUploaderDropzone"]{border:1.5px dashed rgba(232,119,107,.55);border-radius:12px}

/* home */
.lab-title{font:700 clamp(2.2rem,3.1vw,3rem)/1.05 var(--serif);color:var(--cream);margin:.5rem 0 0}
.lab-underline{width:170px;height:4px;border-radius:4px;background:var(--string);transform:rotate(-2deg);margin:.6rem 0 1rem}
.board img{width:100%;border-radius:12px;box-shadow:0 18px 40px rgba(0,0,0,.45)}
.thought{background:var(--paper);color:var(--ink);padding:1.2rem 1.3rem;border-radius:4px 10px 6px 12px;
  transform:rotate(1.2deg);box-shadow:0 14px 28px rgba(0,0,0,.4);font-family:var(--hand);line-height:1.7}
.thought b{display:block;font-size:1.15rem;border-bottom:2px solid var(--ink);margin-bottom:.5rem}
[class*="st-key-folder_"]{border-radius:4px 14px 10px 14px;padding:1.1rem 1.1rem .7rem;position:relative;
  margin-top:1rem;box-shadow:0 14px 26px rgba(0,0,0,.4);transition:transform .18s;min-height:235px}
[class*="st-key-folder_"]:hover{transform:translateY(-6px) rotate(-.6deg)}
[class*="st-key-folder_"]::before{content:"";position:absolute;top:-13px;left:18px;width:42%;height:14px;
  border-radius:9px 9px 0 0;background:inherit}
[class*="st-key-folder_"] *{color:var(--ink)!important}
.st-key-folder_pink{background:#e9bcb6}.st-key-folder_cream{background:#ecdcbb}
.st-key-folder_blue{background:#c5d5da}.st-key-folder_green{background:#d0d9bd}
.folder-icon{font-size:2rem}
.folder-name{font:700 1.25rem/1.2 var(--serif);margin-top:.4rem;min-height:3.1rem}
.folder-copy{font-size:.82rem;min-height:2.6rem}
.activity{display:flex;justify-content:space-between;gap:.6rem;padding:.55rem 0;border-bottom:1px solid rgba(43,29,22,.16);font-size:.9rem}

@media (max-width:640px){[data-testid="stMainBlockContainer"]{padding:3.2rem 1rem 4rem}}
@media (max-width:640px){.hero-title{white-space:normal}.hero-art{display:none}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}

/* type */
.stApp,.stApp p,.stApp input,.stApp textarea,.stApp button,.stApp label,.stApp li,
[data-testid="stPopoverBody"] p{font-family:var(--sans)}
h1,h2,h3{letter-spacing:0}
.pc-title,.panel-title,.hero-title,.brand-name{font-family:var(--serif)}
.thought{font-size:1.25rem}
.stApp{background:
  linear-gradient(rgba(20,13,10,.78),rgba(20,13,10,.90)),
  radial-gradient(circle at 70% 0%,#6b4326,#1a110d 55%)}

/* top bar */
.st-key-topbar{gap:.35rem;margin-bottom:.4rem;flex-wrap:wrap}
.st-key-top_lab button{border-radius:22px;background:rgba(0,0,0,.25);border:1px solid var(--line)}
.st-key-top_lab button p::before{content:"● ";color:#e0483c}
.st-key-topbar [data-testid="stPageLink"] a{border-radius:22px;padding:.35rem .95rem;border:1px solid transparent}
.st-key-tab_on a{background:rgba(184,50,47,.38)!important;border-color:#c25a52!important}
.st-key-top_search_box [data-testid="stTextInputRootElement"]{border-radius:22px;background:rgba(0,0,0,.25)}
.st-key-top_bell a p{display:none}
.st-key-top_avatar a{width:42px;height:42px;justify-content:center;background:#f0b49c;border-radius:50%!important}
.st-key-top_avatar a p{color:#3a1f14!important;font-weight:600}

/* hero */
.hero-title{font:italic 700 clamp(2rem,3.1vw,3.2rem)/1.1 var(--serif)!important;white-space:nowrap;color:#f6ead9;margin:0;padding:0}
.hero-rule{width:120px;height:3px;border-radius:3px;background:var(--string);transform:rotate(-2deg);margin:.5rem 0 .8rem}
.hero-copy{color:#e4d3c2;max-width:430px;line-height:1.6}
.hero-art{width:100%;border-radius:14px;
  mask-image:linear-gradient(90deg,transparent,#000 7%,#000 95%,transparent),linear-gradient(transparent,#000 8%,#000 92%,transparent);
  mask-composite:intersect}

/* paper cards */
[class*="st-key-card_"]{background:url(__CARD__) center/100% 100%;min-height:232px;padding:1.1rem 1rem 3.6rem;
  position:relative;text-align:center;filter:drop-shadow(0 12px 14px rgba(0,0,0,.4));transition:transform .18s;gap:.4rem}
[class*="st-key-card_"]:hover{transform:translateY(-5px)}
[class*="st-key-card_"] :is(p,div,span,label,small){color:var(--ink)}
.pc-icon{width:40px;height:40px;margin:0 auto;background:var(--ink);mask:var(--icon) center/contain no-repeat}
.pc-title{font-weight:700;font-size:1.22rem;margin-top:.55rem;line-height:1.25;text-align:center}
.pc-copy{font-size:.83rem;line-height:1.45;margin:.25rem auto 0;text-align:center;max-width:220px}
[class*="st-key-card_"]>div:last-child:not(:first-child){position:absolute;left:1rem;right:1rem;bottom:.9rem;width:auto}
[class*="st-key-card_"] :is(button,[data-testid="stPageLink"] a,[data-testid="stFileUploaderDropzone"]){
  background:rgba(120,70,40,.10);border:1px solid rgba(43,29,22,.45);border-radius:20px;min-height:2.2rem;
  justify-content:center;width:100%}
[class*="st-key-card_"] [data-testid="stFileUploaderDropzone"]{padding:0;border-style:dashed}
[class*="st-key-card_"] [data-testid="stFileUploaderDropzone"]>div,
[class*="st-key-card_"] [data-testid="stFileUploaderDropzoneInstructions"]{display:none}
[class*="st-key-card_"] [data-testid="stFileUploaderDropzone"] button{border:0;background:transparent}
[class*="st-key-card_"] [data-testid="stFileUploaderFile"]{padding:0}
.pc-go{display:block;text-align:center;border:1px solid rgba(43,29,22,.45);border-radius:20px;line-height:2.1rem;
  color:var(--ink)!important;text-decoration:none!important;font-weight:600;background:rgba(120,70,40,.10)}
.anchor{scroll-margin-top:4rem;height:0}

/* glass panels and photo tiles */
[class*="st-key-panel_"]{background:rgba(36,23,18,.82);border:1px solid rgba(232,170,120,.35);border-radius:16px;
  padding:1.1rem 1.3rem;box-shadow:0 14px 30px rgba(0,0,0,.4)}
.panel-title{font-weight:700;font-size:1.25rem;color:#f6ead9}
.tile-img{width:100%;aspect-ratio:8/3;object-fit:cover;border-radius:12px 12px 0 0;display:block}
[class*="st-key-tile_"]{gap:0}
[class*="st-key-tile_"] button{border-radius:0 0 12px 12px;background:#2a1b16;border-color:rgba(232,170,120,.35)}
.decor{width:100%;border-radius:16px;mask-image:radial-gradient(closest-side,#000 72%,transparent)}

/* rows */
.row{display:grid;grid-template-columns:1.4fr 1.2fr .7fr;gap:.6rem;align-items:center;padding:.6rem 0;
  border-bottom:1px solid var(--line);font-size:.9rem}
.badge{justify-self:start;border-radius:12px;padding:.15rem .7rem;background:rgba(232,170,120,.18);font-size:.78rem}
.row small{color:var(--muted);text-align:right}
/* motion: CSS takes on Motion Primitives (in view, animated group, text reveal, glow).
   Entrances use translate and fill "backwards" so hover transforms still work afterwards. */
@keyframes wm-rise{from{opacity:0;translate:0 18px;filter:blur(8px)}}
@keyframes wm-draw{from{width:0}}
@keyframes wm-fade{from{opacity:0}}
.hero-title{animation:wm-rise .7s cubic-bezier(.2,.7,.2,1) backwards}
.hero-copy{animation:wm-rise .7s cubic-bezier(.2,.7,.2,1) .15s backwards}
.hero-rule{animation:wm-draw .8s ease .3s backwards}
.hero-art{animation:wm-fade .9s ease .1s backwards}
[class*="st-key-card_"],[class*="st-key-tile_"],[class*="st-key-folder_"]{animation:wm-rise .6s cubic-bezier(.2,.7,.2,1) backwards}
[data-testid="stColumn"]:nth-child(2) :is([class*="st-key-card_"],[class*="st-key-tile_"],[class*="st-key-folder_"]){animation-delay:.09s}
[data-testid="stColumn"]:nth-child(3) :is([class*="st-key-card_"],[class*="st-key-tile_"],[class*="st-key-folder_"]){animation-delay:.18s}
[data-testid="stColumn"]:nth-child(4) :is([class*="st-key-card_"],[class*="st-key-tile_"],[class*="st-key-folder_"]){animation-delay:.27s}
[class*="st-key-card_"]:hover{filter:drop-shadow(0 14px 18px rgba(0,0,0,.45)) drop-shadow(0 0 12px rgba(255,190,140,.35))}
.tile-img{transition:scale .35s ease,filter .35s ease}
[class*="st-key-tile_"]:hover .tile-img{scale:1.04;filter:brightness(1.1)}
.st-key-topbar [data-testid="stPageLink"] a{transition:background .25s,border-color .25s}
.st-key-topbar [data-testid="stPageLink"] a:hover{background:rgba(255,226,196,.1)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important}}
</style>
"""


def inject_css():
    st.markdown(f"<style>{font_faces()}</style>" + _CSS.replace("__PAPER__", data_uri("paper.jpg")).replace("__CARD__", data_uri("card.jpg")), unsafe_allow_html=True)
