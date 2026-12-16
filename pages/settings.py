import streamlit as st

from core.db import DB_PATH, clear_history, clear_saved, get_history, get_saved
from core import chrome
from core.ui import inject_css

inject_css()
chrome.topbar()

st.markdown(
    '<div class="page-kicker">Settings</div><div class="page-title">Your <span>data.</span></div>'
    '<div class="page-copy">Analyses and saved replies are stored unencrypted in a local '
    'database. If this folder syncs to a cloud drive, the database syncs with it.</div>',
    unsafe_allow_html=True,
)
st.code(str(DB_PATH), language=None)

for title, count, clear in [
    ("Analysis history", len(get_history(100000)), clear_history),
    ("Saved replies", len(get_saved()), clear_saved),
]:
    with st.container(border=True):
        st.subheader(title)
        st.write(f"{count} stored")
        confirmed = st.checkbox(f"I want to permanently delete all {title.lower()}", key=f"ok_{title}")
        if st.button(f"Delete all {title.lower()}", disabled=not (confirmed and count)):
            clear()
            st.session_state.pop("last_analysis", None)
            st.session_state.pop("last_conversation", None)
            st.rerun()
