"""Small curated lists behind the Plan and Explore cards. Written by hand, not live data."""

THEMES = {
    "Café & Conversations": [
        ("Café + bookstore", "Talk over coffee, then browse and compare favourites.", "₹300–₹900"),
        ("Chai and a long walk", "Cheap, easy and as long as you both like.", "₹100–₹300"),
        ("Dessert stop", "A short second act if the talk is going well.", "₹300–₹900"),
    ],
    "Sunset Walk": [
        ("Lake or park at sunset", "Unhurried, with something pretty to look at.", "₹0–₹300"),
        ("Old-city evening walk", "Streets and snacks give you plenty to react to.", "₹150–₹600"),
        ("Rooftop drink after", "Stay on once the sky goes dark.", "₹500–₹1,500"),
    ],
    "Movie Night": [
        ("Cinema and a snack after", "The film gives you something to talk about.", "₹500–₹1,500"),
        ("Home movie with popcorn", "For people who are already comfortable together.", "₹150–₹500"),
        ("Open-air or cine-café screening", "Check what is running near you.", "₹300–₹1,200"),
    ],
    "Day Out": [
        ("Heritage site morning", "See something together and take your time.", "₹0–₹400"),
        ("Picnic in a park", "Bring food you both like.", "₹200–₹800"),
        ("Short hill or nature trip", "A full day, better once you know each other.", "₹1,500–₹4,000"),
    ],
}

STARTERS = [
    "What has been the best part of your week?",
    "Which place in your city would you show a visitor first?",
    "What is something you could talk about for an hour?",
    "Which song have you had on repeat lately?",
    "What did you want to be when you were little?",
]

GIFTS = [
    "A book by an author they have mentioned",
    "Their favourite snack, with a short handwritten note",
    "A small plant for their desk",
    "A printed photo from a day you both enjoyed",
    "Tickets to something they already wanted to see",
]

GESTURES = [
    "Remember a small detail and ask about it later",
    "Send a message before something important to them",
    "Bring their usual order without being asked",
    "Thank them for something specific",
]

EXPLORE = {
    "Cozy Café Dates": [f"{t}: {why}" for t, why, _ in THEMES["Café & Conversations"]],
    "Weekend Getaways": [
        "Pick somewhere you can both return from the same day",
        "Agree the budget and who books what before you go",
        "Share the plan and timings with someone you trust",
    ],
    "Movie Night Ideas": [f"{t}: {why}" for t, why, _ in THEMES["Movie Night"]],
    "Thoughtful Gestures": GESTURES,
}
