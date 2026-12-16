"""Detect explicit refusals and boundaries before any scoring happens.

This is deliberately a small list of clear phrases. It errs on the side of
caution and cannot catch every indirect way of saying no.
"""
import re

_PATTERNS = [
    r"\bno,? (thanks|thank you)\b",
    r"\b(i'?m |i am )?not interested\b",
    r"(?<!don't )(?<!dont )(?<!never )\bstop (texting|messaging|calling|contacting)\b",
    r"\bleave me alone\b",
    r"\b(don't|dont|do not) (text|message|contact|call|dm) me\b",
    r"\b(don't|dont|do not) contact me\b",
    r"\bi (have|already have|ve got) a (boyfriend|girlfriend|partner)\b",
    r"\bi'?ve got a (boyfriend|girlfriend|partner)\b",
    r"\bi'?m (already )?(seeing|dating) (someone|somebody)\b",
    r"\b(just|only) ((want to )?(be|stay) )?friends\b",
    r"\b(i'?m |i am )?not looking for (anything|a relationship|that)\b",
    r"\bi'?d rather not\b",
    r"\b(i'?m|i am|i will|i'?ll) block(ing)? you\b",
    r"\b(mujhe )?(message|msg|call) mat (karo|karna|kar)\b",
    r"\bmat (message|msg|call) (karo|karna|kar)\b",
]
_REFUSAL = re.compile("|".join(_PATTERNS))
_OWN_LINE = re.compile(r"^\s*(me|i)\s*:", re.IGNORECASE)


def has_refusal(text):
    """True if any line not labelled as the user's own contains a refusal."""
    for line in str(text).splitlines():
        if _OWN_LINE.match(line):
            continue
        if _REFUSAL.search(line.lower().replace("\u2019", "'")):
            return True
    return False
