from datetime import datetime

import streamlit as st

from core import stage
from core.art import signal_map_uri
from core.assets import data_uri
from core.db import get_history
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


rows = get_history(3)
names = {"Screenshot": "Chat analysis", "Decision": "Decision", "Text": "Conversation read"}

stage.render(
    greeting(datetime.now().hour).title(),
    [(r["input_type"], names.get(r["input_type"], "Analysis"), ago(r["created_at"])) for r in rows],
    st.session_state.get("last_analysis"),
)

# Narrow screens get a stacked layout instead of the artwork.
with st.container(key="compact"):

    main, side = st.columns([3.2, 1.15], gap="medium")

    with main:

        intro, board = st.columns([1.15, 1.45], vertical_alignment="center")

        with intro:
            st.markdown(
                f'<div>{greeting(datetime.now().hour)} 👋</div>'
                '<div class="lab-title">The<br>Conversation<br>Lab</div>'
                '<div class="lab-underline"></div>'
                '<div class="page-copy">Decode conversations, uncover context, and craft '
                'better connections with Wingman AI.</div>',
                unsafe_allow_html=True,
            )

        with board:
            st.markdown(
                f'<div class="board"><img alt="Pinned notes: context, emotion, intent, next move" src="{data_uri("board.jpg")}"></div>',
                unsafe_allow_html=True,
            )

        folders = [
            ("pink", "🔍", "Screenshot Intelligence", "Extract · Analyse · Understand", "screenshot"),
            ("cream", "✒️", "Reply Lab", "Pick a tone and shape your response", "reply_lab"),
            ("blue", "🎈", "Date Ideas", "By season, vibe and budget", "date_ideas"),
            ("green", "♞", "Dating Intelligence", "Guidance from the knowledge base", "dating_tips"),
        ]

        for column, (colour, icon, name, copy, page) in zip(st.columns(4), folders):
            with column, st.container(key=f"folder_{colour}"):
                st.markdown(
                    f'<div class="folder-icon">{icon}</div><div class="folder-name">{name}</div>'
                    f'<div class="folder-copy">{copy}</div>',
                    unsafe_allow_html=True,
                )
                st.page_link(f"pages/{page}.py", label="Open", icon=":material/arrow_forward:")

        st.markdown('<div class="section-head">Your Conversation Map</div>', unsafe_allow_html=True)

        analysis = st.session_state.get("last_analysis")

        if analysis and analysis["signals"]:
            st.markdown('<div class="section-sub">Signals measured in your latest screenshot.</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="board"><img alt="Signal map" src="{signal_map_uri(analysis["signals"])}"></div>',
                unsafe_allow_html=True,
            )
        elif analysis:
            st.info("Your latest screenshot contains a clear boundary, so no signals are scored.")
        else:
            st.info("Analyse a screenshot and its measured signals will be mapped here.")

    with side:

        st.markdown(
            '<div class="thought"><b>Today’s Thought</b>“It’s not just what they say, '
            'but how, when and why they say it.”</div>',
            unsafe_allow_html=True,
        )
        st.write("")

        activity = "".join(
            f'<div class="activity"><span>{names.get(row["input_type"], "Analysis")}</span>'
            f'<span>{ago(row["created_at"])}</span></div>'
            for row in rows
        ) or "<p>Nothing yet. Your analyses will show up here.</p>"

        st.markdown(
            f'<div class="soft-panel"><div class="card-tag">Recent activity</div>{activity}</div>',
            unsafe_allow_html=True,
        )
        st.page_link("pages/history.py", label="View all", icon=":material/arrow_forward:")

        st.markdown('<div class="section-head">Quick Actions</div>', unsafe_allow_html=True)
        st.page_link("pages/screenshot.py", label="Analyse a chat screenshot", icon=":material/upload:")
        st.page_link("pages/reply_lab.py", label="Get a better reply", icon=":material/auto_awesome:")
        st.page_link("pages/date_ideas.py", label="Plan a date", icon=":material/calendar_month:")
