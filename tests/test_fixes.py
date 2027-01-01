import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont
from streamlit.testing.v1 import AppTest

import api
import core.db
from core.coach import INTENTS, analyze, compose
from core.date_engine import SEASONAL_LIBRARY, build_plan, starting_price
from core.ocr import extract_text
from core.rag import browse
from core.safety import has_refusal

APP = str(Path(__file__).resolve().parents[1] / "app.py")


@pytest.mark.parametrize("text", [
    "I love that you asked, you are sweet, but no thanks, I have a boyfriend",
    "Them: please stop texting me",
    "Them: don\u2019t message me again",
    "I'm not interested",
    "I think we should just be friends",
    "mujhe message mat karo",
])
def test_refusal_means_give_space(text):
    result = analyze(text)
    assert result["boundary"] is True
    assert result["decision"] == "RESPECT THEIR ANSWER"


@pytest.mark.parametrize("text", [
    "haha definitely, how about saturday?",
    "don't stop texting me",
    "no problem, see you then",
    "Me: no thanks, I'm full\nThem: haha more for me",
])
def test_ordinary_messages_are_not_refusals(text):
    assert has_refusal(text) is False


def test_decision_mode_respects_refusal():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.switch_page("pages/decision_mode.py").run()
    at.text_area[0].input("Them: that's sweet, but no thanks")
    at.selectbox[0].select("Should I ask them out?")
    at.button[0].click().run()
    assert at.session_state["decision_result"]["recommendation"] == "NO \u00b7 RESPECT THEIR ANSWER"


def test_reply_lab_adds_nothing_bold_after_refusal():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.switch_page("pages/reply_lab.py")
    at.session_state["last_analysis"] = analyze("Them: no thanks")
    at.run()
    at.selectbox[1].select("Flirty")
    at.slider[0].set_value(10)
    next(b for b in at.button if b.label.startswith("BUILD")).click().run()
    assert at.session_state["reply_lab_result"]["reply"] == analyze("no thanks")["replies"]["flirty"]


def _png():
    image = Image.new("RGB", (600, 120), "white")
    ImageDraw.Draw(image).text((20, 30), "see you saturday", fill="black",
                               font=ImageFont.load_default(size=36))
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def test_screenshot_api_accepts_a_valid_image():
    if extract_text(_png())[1] and "not found" in extract_text(_png())[1]:
        pytest.skip("Tesseract is not installed")
    response = TestClient(api.app).post(
        "/analyze-screenshot", files={"file": ("a.png", _png(), "image/png")})
    assert response.status_code == 200
    assert "saturday" in response.json()["extracted_text"].lower()


@pytest.mark.parametrize("season", ["Summer", "Monsoon", "Winter"])
def test_seasonal_ideas_respect_budget(season):
    ideas = build_plan("Playful", 6, season, "Under ₹500")
    assert ideas
    assert all(starting_price(price) < 500 for _, _, price in ideas)
    assert all(idea in SEASONAL_LIBRARY[season] for idea in ideas)


def test_year_round_ideas_respect_budget():
    ideas = build_plan("Playful", 6, "Any season", "Under ₹500")
    assert len(ideas) == 3
    assert all(starting_price(price) < 500 for _, _, price in ideas)


def test_settings_needs_confirmation_before_deleting():
    core.db.save_history("Text", "hello", "x", 50)
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.switch_page("pages/settings.py").run()
    assert at.button[0].disabled
    at.checkbox[0].check().run()
    at.button[0].click().run()
    assert core.db.get_history() == []


def test_reply_lab_accepts_a_pasted_message():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.switch_page("pages/reply_lab.py").run()
    at.text_area[0].set_value("A: that was fun\nB: haha yes, when again?")
    next(b for b in at.button if b.label.startswith("Generate")).click().run()
    assert not at.exception
    assert at.session_state["last_analysis"]["replies"]


@pytest.mark.parametrize("page,label", [
    ("date_ideas", "Plan it"),
    ("date_ideas", "Birthday"),
    ("date_ideas", "Movie Night"),
    ("dating_tips", "Show openers"),
    ("dating_tips", "Show ideas"),
    ("dating_tips", "Weekend Getaways"),
])
def test_card_buttons_show_something(page, label):
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.switch_page(f"pages/{page}.py").run()
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception
    key = "date_plan" if page == "date_ideas" else "explore_list"
    assert key in at.session_state


def test_blank_text_is_rejected_by_the_api():
    response = TestClient(api.app).post("/analyze", json={"conversation": "   \n "})
    assert response.status_code == 422


def test_after_the_date_shows_its_own_advice():
    assert browse("After the date")[0]["category"] == "After the date"


@pytest.mark.parametrize("tone", ["Confident", "Flirty", "Funny", "Sweet", "Chill"])
def test_every_intent_gives_a_different_draft(tone):
    chat = analyze("Alex: haha that was fun, I love it\nMe: same, what are you up to?")
    assert len({compose(chat, intent, tone) for intent in INTENTS}) == len(INTENTS)


def test_intent_never_overrides_a_clear_no():
    chat = analyze("Them: please stop texting me")
    assert compose(chat, "Ask them out", "Flirty", 10) == chat["replies"]["flirty"]


def test_cautious_chat_is_not_pushed_to_a_date():
    chat = analyze("Them: busy\nThem: whatever, later")
    assert chat["vibe_type"] == "caution"
    assert compose(chat, "Ask them out", "Confident", 10) == chat["replies"]["confident"]


def test_stretched_affection_is_read_as_warm():
    from core.coach import analyze
    a = analyze("I looove youuu so much\nLove youuu babbbbyyyyyyy\nMy cutiee patootice")
    assert a["vibe_type"] == "positive"
    assert a["decision"] == "MATCH THE WARMTH"
    assert a["vibe_type"] != "caution"


def test_playful_nooo_is_not_a_refusal():
    from core.coach import analyze
    a = analyze("Love youuu babe\nNoooo 😭😭 stop it you\nlove you more")
    assert a["vibe_type"] == "positive"


def test_ocr_cleaner_drops_times_and_app_noise():
    from core.ocr import clean_chat_text
    out = clean_chat_text("looove youuu so much 12:28 am\nType a message\n12:29 am\nsee you at 8")
    assert out.splitlines() == ["looove youuu so much", "see you at 8"]


def test_dark_theme_green_bubbles_are_read():
    """Dark chat themes (light text on dark/green bubbles) must not lose messages."""
    from PIL import Image, ImageDraw, ImageFont
    from core.ocr import extract_text
    img = Image.new("RGB", (1000, 360), (11, 20, 26))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 34)
    except OSError:
        font = ImageFont.load_default()
    d.rounded_rectangle((30, 20, 560, 90), 14, fill=(32, 44, 51))
    d.text((50, 38), "that was so fun last night", fill=(233, 237, 239), font=font)
    d.rounded_rectangle((420, 130, 970, 200), 14, fill=(0, 92, 75))
    d.text((440, 148), "You were unreal tonight", fill=(233, 237, 239), font=font)
    d.rounded_rectangle((30, 240, 600, 310), 14, fill=(32, 44, 51))
    d.text((50, 258), "Definitely, see you Saturday", fill=(233, 237, 239), font=font)
    text, _ = extract_text(img)
    assert "unreal" in text.lower() and "saturday" in text.lower()


def test_cant_wait_is_excitement_and_okay_is_not_negative():
    from core import coach
    assert coach.analyze("Okay. I can't wait to see you!")["vibe_type"] == "positive"
    assert coach.analyze("Okay sure, sounds good")["vibe_type"] == "positive"
    assert coach.analyze("no i cant make it, busy, leave me alone")["vibe_type"] != "positive"
