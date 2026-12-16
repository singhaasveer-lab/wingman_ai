import streamlit as st

from core import chrome
from core.date_engine import build_plan
from core.explore import THEMES
from core.ui import inject_css

inject_css()

chrome.topbar("plan")
chrome.hero("Plan", "The Perfect Date",
            "From casual meetups to special moments: date plans by occasion, vibe, season and budget.",
            "hero_plan.jpg")

VIBES = ["Playful", "Romantic", "Low-key", "Creative", "Foodie", "Adventurous", "Conversation-heavy"]
OCCASIONS = {
    "Birthday": ("Romantic", "Celebrate something"),
    "Anniversary": ("Romantic", "Make it memorable"),
    "Just Because": ("Playful", "Keep it casual"),
}


def show_plan(title, vibe, objective, ideas=None):
    st.session_state.date_plan = {
        "who": title, "vibe": vibe, "budget": "Any budget", "energy": 6,
        "time": "2–3 hours", "objective": objective, "season": "Any season",
        "ideas": ideas or build_plan(vibe, 6),
    }


first, second, third, fourth = st.columns(4)

with first, chrome.card("quick", "bolt", "Quick Plan", "A date plan in one tap"):
    if st.button("Plan it", key="quick_plan"):
        show_plan("Quick plan", "Playful", "Keep it casual")

with second, chrome.card("occasion", "calendar", "By Occasion", "Birthday, Anniversary or Just Because"):
    with st.popover("Choose", width="stretch"):
        for name, (vibe, objective) in OCCASIONS.items():
            if st.button(name, key=f"occasion_{name}", width="stretch"):
                show_plan(name, vibe, objective)

with third, chrome.card("vibe", "peak", "By Vibe", "Cozy, adventurous, romantic and more"):
    with st.popover("Choose", width="stretch"):
        for name in VIBES:
            if st.button(name, key=f"vibe_{name}", width="stretch"):
                show_plan("Your vibe", name, "Get to know them")

with fourth, chrome.card("custom", "sliders", "Custom Plan", "Set budget, season and time yourself"):
    chrome.jump("custom", "Custom plan")

with st.container(key="panel_popular"):
    st.markdown('<div class="panel-title">Date Plan Ideas ✨</div>', unsafe_allow_html=True)
    for index, (column, name) in enumerate(zip(st.columns(4), THEMES)):
        with column:
            if chrome.tile(f"plan{index}", f"plan_{index}.jpg", name):
                show_plan(name, "Curated", "Make it easy", THEMES[name])

plan = st.session_state.get(
    "date_plan"
)

if plan:


    st.markdown(
        f"""
<div class="soft-panel">

<div class="card-tag">
    WINGMAN DATE PROFILE
</div>

<h3>
{plan["who"]} · {plan["vibe"]}
</h3>

<p>
{plan["season"]} · {plan["budget"]} · {plan["time"]} · {plan["objective"]}
</p>

</div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-head">Your date architecture</div>',
        unsafe_allow_html=True,
    )

    if not plan["ideas"]:
        st.info("Nothing in the library starts within this budget. Try a higher one.")

    for start in range(0, len(plan["ideas"]), 3):

        for offset, (col, (title, reason, price)) in enumerate(
            zip(st.columns(3), plan["ideas"][start:start + 3])
        ):

            with col:
                st.markdown(
                    f'<div class="date-card"><div class="date-num">IDEA {start + offset + 1:02d}</div>'
                    f'<div class="date-title">{title}</div><div class="date-copy">{reason}</div>'
                    f'<div class="date-price">{price}</div></div>',
                    unsafe_allow_html=True,
                )

    st.caption("Prices are rough estimates and vary by city and venue.")


    st.markdown(
        '<div class="section-head">How Wingman would run it</div>',
        unsafe_allow_html=True,
    )

    a, b, c = st.columns(3)

    for col, title, copy in [
        (
            a,
            "START EASY",
            "The opening should remove pressure, not create it. Let both people settle into the interaction.",
        ),
        (
            b,
            "CREATE A SHARED MOMENT",
            "An activity gives you something to react to together and keeps the conversation from becoming an interview.",
        ),
        (
            c,
            "READ THE ROOM",
            "The extension is optional. Continue because both people want to, not because the plan says so.",
        ),
    ]:

        with col:

            st.markdown(
                f"""
<div class="card">

<div class="card-tag">
{title}
</div>

<div class="card-copy">
{copy}
</div>

</div>
    """,
                unsafe_allow_html=True,
            )

    st.success(
        "Wingman rule: structure the evening, don't script it."
    )


chrome.anchor("custom")
st.markdown(
    '<div class="section-head">Build your date profile</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):

    a, b, c = st.columns(3)

    with a:

        who = st.selectbox(
            "Situation",
            [
                "First date",
                "New crush",
                "Someone I'm already dating",
                "Partner",
                "Double date",
            ],
        )

    with b:

        vibe = st.selectbox(
            "Vibe",
            [
                "Playful",
                "Romantic",
                "Low-key",
                "Creative",
                "Foodie",
                "Adventurous",
                "Conversation-heavy",
            ],
        )

    with c:

        budget = st.selectbox(
            "Budget",
            [
                "Under ₹500",
                "₹500–₹1,000",
                "₹1,000–₹2,000",
                "₹2,000–₹4,000",
                "₹4,000+",
            ],
        )


    a, b = st.columns(2)

    with a:

        energy = st.slider(
            "Activity level",
            0,
            10,
            6,
        )

    with b:

        time_available = st.selectbox(
            "Time available",
            [
                "60–90 minutes",
                "2–3 hours",
                "Half day",
                "Full evening",
            ],
        )


    season = st.selectbox(
        "Season",
        ["Any season", "Summer", "Monsoon", "Winter"],
        help="Choosing a season shows ideas made for it instead of the vibe list.",
    )

    objective = st.selectbox(
        "What should the date achieve?",
        [
            "Get to know them",
            "Break the awkwardness",
            "Make it memorable",
            "Keep it casual",
            "Celebrate something",
        ],
    )


    build = st.button(
        "BUILD MY DATE →",
        use_container_width=True,
        type="primary",
    )


if build:

    st.session_state.date_plan = {
        "who": who,
        "vibe": vibe,
        "budget": budget,
        "energy": energy,
        "time": time_available,
        "objective": objective,
        "season": season,
        "ideas": build_plan(
            vibe,
            energy,
            season,
            budget,
        ),
    }
    st.rerun()


