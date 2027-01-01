import re
from collections import Counter

from core.rag import retrieve_context
from core.safety import has_refusal


POSITIVE_WORDS = {
    "love", "like", "liked", "fun", "funny", "cute",
    "sweet", "haha", "lol", "great", "amazing", "perfect",
    "nice", "yes", "sure", "definitely", "excited",
    "miss", "missed", "good", "glad",
    "best", "thanks", "thank", "thx", "laughing", "laugh", "rematch",
    "happy", "enjoyed", "awesome", "wonderful", "curious", "works",
    "😊", "😍", "😘", "😂", "❤️", "😉", "😏", "🔥"
}

NEGATIVE_WORDS = {
    "no", "nah", "nope", "busy", "stop", "leave",
    "whatever", "fine", "annoyed", "tired",
    "sorry", "don't", "dont", "can't", "cant", "later"
}

FLIRTY_WORDS = {
    "cute", "handsome", "beautiful", "pretty", "miss",
    "date", "kiss", "trouble", "dangerous", "love",
    "😉", "😏", "😘", "❤️"
}

# Warm words people really use, including the short forms and pet names.
AFFECTION_WORDS = {
    "love", "luv", "loved", "loving", "adore", "baby", "babe", "babu", "bae",
    "cutie", "cutiee", "darling", "sweetheart", "jaan", "miss", "missing",
    "hug", "hugs", "kiss", "kisses", "handsome", "gorgeous", "mine",
}
AFFECTION_PHRASES = ("love you", "love u", "miss you", "miss u", "love ya")

QUESTION_WORDS = {
    "who", "what", "when", "where",
    "why", "how", "which"
}


def _canon(word):
    """People stretch words when they feel something: looove, youuu, babbyyy.
    Map them back to the plain word so they are not missed."""
    if word in POSITIVE_WORDS or word in AFFECTION_WORDS or word in NEGATIVE_WORDS:
        return word
    for pattern in (r"(.)\1{2,}", r"(.)\1+"):
        short = re.sub(pattern, r"\1", word)
        if short in POSITIVE_WORDS or short in AFFECTION_WORDS or short in NEGATIVE_WORDS:
            return short
    return re.sub(r"(.)\1{2,}", r"\1", word)


# "can't wait" is excitement, even though "can't" alone is a refusal word
_EXCITED = re.compile(r"\b(?:can\s?not|can'?t|cant)\s+wait\b")


def _words(text):
    tokens = re.findall(
        r"[A-Za-z']+|[😂🤣😊😍😘😏😉❤️🔥]",
        _EXCITED.sub(" excited ", str(text).lower()),
    )
    out = []
    for token in tokens:
        # a stretched "nooo" next to laughing or crying emoji is play, not refusal
        if re.fullmatch(r"no{3,}", token):
            continue
        out.append(_canon(token))
    return out


def _lines(text):
    return [
        line.strip()
        for line in str(text).splitlines()
        if line.strip()
    ]


def _sentiment(text):
    tokens = _words(text)

    positive = sum(
        token in POSITIVE_WORDS
        for token in tokens
    )

    negative = sum(
        token in NEGATIVE_WORDS
        for token in tokens
    )

    total = positive + negative

    if total == 0:
        return 0.0

    return (positive - negative) / total


def _question_score(text):
    tokens = _words(text)

    score = (
        sum(
            token in QUESTION_WORDS
            for token in tokens
        ) * 0.45
        + str(text).count("?") * 0.55
    )

    return min(
        score / 4,
        1.0,
    )


def _affection_score(text):
    tokens = _words(text)
    hits = sum(token in AFFECTION_WORDS for token in tokens)
    flat = re.sub(r"(.)\1{2,}", r"\1", str(text).lower())
    hits += 2 * sum(flat.count(phrase) for phrase in AFFECTION_PHRASES)
    return min(hits / 4, 1.0)


def _flirt_score(text):
    tokens = _words(text)

    return max(
        min(
            sum(
                token in FLIRTY_WORDS
                for token in tokens
            ) / 3,
            1.0,
        ),
        _affection_score(text) * 0.8,
    )


def _reciprocity_score(text):
    sender_counts = Counter()

    for line in _lines(text):

        if ":" not in line:
            continue

        sender = line.split(
            ":",
            1,
        )[0].strip()

        if sender:
            sender_counts[sender] += 1

    if len(sender_counts) < 2:
        return 0.5

    values = sorted(
        sender_counts.values(),
        reverse=True,
    )[:2]

    return min(
        values[1] /
        max(values[0], 1)
        + 0.15,
        1.0,
    )


def _energy_score(text):
    message_lines = _lines(text)

    if not message_lines:
        return 0.0

    average_length = (
        sum(len(line) for line in message_lines)
        / len(message_lines)
    )

    return min(
        average_length / 70,
        1.0,
    )


def _classify(
    sentiment,
    reciprocity,
    flirt,
    questions,
    affection=0.0,
):

    # open affection with nothing negative beside it is positive on its own
    if affection >= 0.5 and sentiment >= 0:
        return (
            "🟢 Positive momentum",
            "positive",
        )

    score = (
        sentiment * 0.35
        + reciprocity * 0.30
        + flirt * 0.20
        + questions * 0.15
    )

    if score >= 0.50:
        return (
            "🟢 Positive momentum",
            "positive",
        )

    if score >= 0.25:
        return (
            "🟡 Mixed but workable",
            "neutral",
        )

    return (
        "🔴 Low / cautious energy",
        "caution",
    )


def _confidence(
    sentiment,
    reciprocity,
    flirt,
    questions,
    message_count,
):

    score = (
        abs(sentiment) * 25
        + reciprocity * 25
        + flirt * 15
        + questions * 10
        + min(
            message_count / 12,
            1,
        ) * 25
    )

    return int(
        max(
            50,
            min(
                95,
                round(score),
            ),
        )
    )


def _build_summary(
    vibe_type,
    reciprocity,
    questions,
):

    if vibe_type == "positive":

        return (
            "The conversation shows enough positive participation "
            "to justify staying engaged. The strongest signal is not "
            "one emoji or one fast reply. It is the repeated evidence "
            "that both people are contributing to the interaction."
        )

    if vibe_type == "neutral":

        return (
            "There is some usable momentum, but the evidence is mixed. "
            "The right move is neither aggressive escalation nor "
            "prematurely assuming the conversation is dead."
        )

    return (
        "The visible conversation contains caution signals. "
        "Trying to increase message volume is unlikely to solve that. "
        "Give the interaction space and watch for voluntary effort."
    )


def _build_next_move(
    vibe_type,
    reciprocity,
    questions,
):

    if vibe_type == "positive":

        return (
            "Move from conversation to direction.",
            (
                "Keep the playful energy, then create a concrete opening. "
                "A specific plan is more useful than several additional "
                "messages that simply keep the chat alive."
            ),
        )

    if vibe_type == "neutral":

        if questions < 0.25:

            return (
                "Change the rhythm, not the message volume.",
                (
                    "Give them one specific, easy-to-answer hook. "
                    "Then let their level of participation tell you "
                    "whether there is genuine momentum."
                ),
            )

        return (
            "Match the energy and test for reciprocity.",
            (
                "There is some engagement, but not enough evidence to "
                "over-invest. Give them an opening and see whether they "
                "choose to carry part of the conversation."
            ),
        )

    return (
        "Back off and let reciprocity reveal itself.",
        (
            "More messages cannot manufacture interest. Give the "
            "interaction room and look for voluntary re-engagement."
        ),
    )


_WARM_REPLIES = {
    "confident": "I love you too. Properly. Let’s plan something just for us this week.",
    "flirty": "Come here, you. I’ve been thinking about you all day 😘",
    "funny": "You love me? Good, because you’re stuck with me now 😂❤️",
    "sweet": "I love you too, so much. You make my day better every time.",
    "chill": "Love you too 🥰 Talk properly tonight?",
}


def _build_replies(vibe_type):

    if vibe_type == "positive":

        return {
            "confident":
                "You’re making this way too easy for me 😏",

            "flirty":
                "Careful, keep talking like that and I’m actually taking you out.",

            "funny":
                "Okay, this conversation is getting suspiciously entertaining 😂",

            "sweet":
                "Not gonna lie, I actually like talking to you.",

            "chill":
                "Alright, your turn. Tell me something I wouldn’t guess about you.",
        }

    if vibe_type == "neutral":

        return {
            "confident":
                "Okay, I’m curious now. What’s your most controversial opinion?",

            "flirty":
                "I was going to behave, but you’re making that difficult 😌",

            "funny":
                "Important question: are you always this difficult or am I special? 😂",

            "sweet":
                "Honestly, I like hearing what’s going on in your head. Tell me more.",

            "chill":
                "Fair enough 😌 What are you getting up to today?",
        }

    return {
        "confident":
            "No pressure. I’ll let you do your thing and we can pick this up later.",

        "flirty":
            "I’ll stop being a menace for now 😌",

        "funny":
            "Alright, I’m retiring from my professional texting career 😂",

        "sweet":
            "No worries. Take your time and have a good one.",

        "chill":
            "All good. Catch you later.",
    }


def _boundary_result(text):
    """Fixed response for a clear refusal. Positive words never outweigh it."""

    respectful = "Understood. Thanks for being honest with me. Take care."

    return {
        "boundary": True,
        "vibe": "🛑 Clear boundary",
        "vibe_type": "caution",
        "confidence": 95,
        "archetype": "Explicit refusal or boundary",
        "decision": "RESPECT THEIR ANSWER",
        "summary": (
            "The conversation contains a clear refusal or a request to stop. "
            "Friendly words around it do not change that answer."
        ),
        "signals": [],
        "next_move": "Accept it and do not push.",
        "reasoning": (
            "Do not ask again or try to change their mind. If they asked you "
            "not to contact them, send nothing."
        ),
        "replies": {
            "confident": respectful,
            "flirty": respectful,
            "funny": respectful,
            "sweet": "No worries at all. I appreciate you telling me. Wishing you well.",
            "chill": "All good, I understand. Take care.",
        },
        "rag_results": [],
        "rag_note": "A clear no is an answer. Respect it.",
        "warning": (
            "If they asked you to stop messaging, the right reply is no reply. "
            "Wingman detects only clear phrases, so trust what they actually said."
        ),
    }


INTENTS = [
    "Keep the conversation going",
    "Flirt without overdoing it",
    "Ask them out",
    "Recover from an awkward moment",
    "Be confident without chasing",
    "End the conversation gracefully",
]

_INTENT_REPLIES = {
    "Flirt without overdoing it": {
        "confident": "I’ll admit it, you’re fun to talk to 😏",
        "flirty": "You’re a little distracting, you know that? 😌",
        "funny": "I had a smooth line ready and you made me forget it 😂",
        "sweet": "You have a really nice way of making a chat fun.",
        "chill": "Not bad. I might have to keep talking to you 😌",
    },
    "Ask them out": {
        "confident": "I’d like to continue this in person. Coffee this weekend?",
        "flirty": "I think you’d be even more fun in person. Coffee sometime? 😌",
        "funny": "My thumbs need a break. Want to do this over coffee instead? 😂",
        "sweet": "I’ve liked talking with you. Would you like to get coffee sometime? No pressure.",
        "chill": "Want to grab a coffee sometime? Totally fine if not.",
    },
    "Recover from an awkward moment": {
        "confident": "That came out wrong, so let me try again. How’s your day going?",
        "flirty": "Okay, that was not my smoothest moment. Can I get a retry? 😌",
        "funny": "Let’s pretend my last message never happened 😂",
        "sweet": "Sorry if that sounded odd, I didn’t mean it that way.",
        "chill": "That was a bit awkward, my bad. Anyway, what’s new?",
    },
    "Be confident without chasing": {
        "confident": "I’m up for carrying this on whenever you are.",
        "flirty": "I’ll leave you with that thought. Your move 😌",
        "funny": "I’ll be here, pretending I’m very busy and important 😂",
        "sweet": "I enjoyed this. Message me whenever you feel like it.",
        "chill": "Catch up whenever you’re free.",
    },
    "End the conversation gracefully": {
        "confident": "I’m going to head off now, but this was fun. Take care.",
        "flirty": "I’ll head off before you get too used to me 😌 Bye for now.",
        "funny": "My phone says it needs a nap, so I’m off 😂 Bye!",
        "sweet": "I’m heading off now, but I liked chatting with you. Have a lovely day.",
        "chill": "Heading off now. Take it easy.",
    },
}

# Pushing harder is the wrong move when the chat reads cautious.
_ESCALATING = {"Flirt without overdoing it", "Ask them out"}


def compose(analysis, intent, tone, boldness=6, length="Natural"):
    """One draft for the chosen intent and tone. A clear no is never argued with."""
    key = tone.lower()
    cautious = analysis.get("vibe_type") == "caution" and intent in _ESCALATING
    own = _INTENT_REPLIES.get(intent)
    reply = analysis["replies"][key] if analysis.get("boundary") or cautious or not own else own[key]

    if analysis.get("boundary") or cautious:
        return reply

    if intent in ("Keep the conversation going", "Flirt without overdoing it") and boldness >= 8:
        extra = {
            "Flirty": " I think you know exactly what you’re doing 😏",
            "Confident": " So when are we fixing that?",
            "Funny": " I’m starting to think this was your plan all along 😂",
        }.get(tone)
        if extra:
            reply = reply.rstrip(".") + extra
    elif tone == "Sweet" and boldness <= 3:
        reply = "No pressure 😊 " + reply.replace(" No pressure.", "")

    if length == "Short":
        # first sentence, keeping its ? or !
        reply = re.split(r"(?<=[.?!])\s", reply)[0].rstrip(".")

    return reply


def analyze(text):

    text = str(text).strip()

    if not text:
        return None

    if has_refusal(text):
        return _boundary_result(text)

    sentiment = _sentiment(text)

    questions = _question_score(text)

    flirt = _flirt_score(text)

    reciprocity = _reciprocity_score(text)

    energy = _energy_score(text)

    message_lines = _lines(text)

    affection = _affection_score(text)

    vibe, vibe_type = _classify(
        sentiment,
        reciprocity,
        flirt,
        questions,
        affection,
    )

    confidence = _confidence(
        sentiment,
        reciprocity,
        flirt,
        questions,
        len(message_lines),
    )

    rag_results = retrieve_context(
        text,
        top_k=3,
    )

    next_move, reasoning = _build_next_move(
        vibe_type,
        reciprocity,
        questions,
    )

    warm = vibe_type == "positive" and affection >= 0.5

    if warm:
        next_move = "Meet the warmth with warmth."
        reasoning = (
            "Affection is going both ways here. Answer it with something "
            "just as real, then make time together a plan, not only messages."
        )

    signals = [

        {
            "label": "Warmth",
            "value": max(
                0,
                min(
                    1,
                    0.5
                    + sentiment * 0.35,
                ),
            ),
            "detail":
                "Balance of positive and negative language.",
        },

        {
            "label": "Reciprocity",
            "value": reciprocity,
            "detail":
                "Balance of visible participation between speakers.",
        },

        {
            "label": "Engagement",
            "value": questions,
            "detail":
                "Presence of questions and conversational hooks.",
        },

        {
            "label": "Flirt energy",
            "value": flirt,
            "detail":
                "Playful or explicitly flirt-coded language.",
        },

        {
            "label": "Message energy",
            "value": energy,
            "detail":
                "Approximate richness of the visible messages.",
        },

    ]

    if warm:

        archetype = (
            "Openly affectionate + comfortable + close"
        )

    elif vibe_type == "positive":

        archetype = (
            "Playful + reciprocal + ready for direction"
        )

    elif vibe_type == "neutral":

        archetype = (
            "Mixed energy + moderate engagement"
        )

    else:

        archetype = (
            "Low momentum + caution required"
        )

    if warm:

        decision = (
            "MATCH THE WARMTH"
        )

    elif vibe_type == "positive":

        decision = (
            "MOVE FORWARD"
        )

    elif vibe_type == "neutral":

        decision = (
            "TEST THE ENERGY"
        )

    else:

        decision = (
            "GIVE SPACE"
        )

    return {

        "vibe":
            vibe,

        "vibe_type":
            vibe_type,

        "confidence":
            confidence,

        "archetype":
            archetype,

        "decision":
            decision,

        "summary":
            (
                "This chat is openly affectionate. Warm words like love "
                "and pet names are being said freely, and nothing in it "
                "points to distance. This is a comfortable, close "
                "conversation, not a tentative one."
                if warm
                else _build_summary(
                    vibe_type,
                    reciprocity,
                    questions,
                )
            ),

        "signals":
            signals,

        "next_move":
            next_move,

        "reasoning":
            reasoning,

        "replies":
            (
                _WARM_REPLIES
                if warm
                else _build_replies(
                    vibe_type,
                )
            ),

        "rag_results":
            rag_results,

        "rag_note":
            (
                rag_results[0]["content"]
                if rag_results
                else
                "Focus on consistency, reciprocity and observable effort."
            ),

        "warning":
            (
                "Wingman cannot know another person's private thoughts. "
                "Use patterns of consistency, reciprocity and effort "
                "instead of treating one message as proof."
            ),

    }