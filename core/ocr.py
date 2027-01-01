import io
import os
import re
from pathlib import Path

import numpy as np

from PIL import Image, ImageOps
import pytesseract


def _configure_tesseract() -> None:
    """
    Configure Tesseract automatically.

    Uses TESSERACT_CMD when provided, then checks common Windows
    installation locations, and finally falls back to PATH.
    """

    env_path = os.getenv("TESSERACT_CMD")

    if env_path and Path(env_path).exists():
        pytesseract.pytesseract.tesseract_cmd = env_path
        return

    common_paths = [
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Users\Public\Tesseract-OCR\tesseract.exe"),
    ]

    for path in common_paths:
        if path.exists():
            pytesseract.pytesseract.tesseract_cmd = str(path)
            return


_configure_tesseract()


def _chat_pane(image):
    """Desktop chat apps (WhatsApp, Telegram...) show a chat list beside the
    open chat. If a clear vertical divider sits in the left part of a wide
    screenshot, keep only what is right of it, and drop the window bar and
    taskbar. Other screenshots are returned unchanged."""
    width, height = image.size
    if width < 1100 or width / height < 1.4:
        return image
    gray = np.asarray(image.convert("L")).astype(int)
    x0, x1 = int(width * 0.18), int(width * 0.50)
    band = gray[int(height * 0.08):int(height * 0.92), x0:x1]
    edge = (np.abs(np.diff(band, axis=1)) > 6).mean(axis=0)
    best = int(edge.argmax())
    if edge[best] < 0.97:
        return image
    left = x0 + best + 3
    return image.crop((left, int(height * 0.05), width, int(height * 0.93)))


def _for_ocr(image):
    """Tesseract reads dark text on a light background best. Dark-theme chats
    (light text on dark or green bubbles) lose whole messages otherwise, so
    dark screenshots are inverted and contrast-stretched first."""
    gray = image.convert("L")
    if float(np.asarray(gray).mean()) < 110:
        return ImageOps.autocontrast(ImageOps.invert(gray))
    return image


_UI_NOISE = re.compile(
    r"^(type a message|search|today|yesterday|unread|favourites|favorites|all|you|"
    r"partly sunny|eng|in|chats|online|typing\.*)$",
    re.I,
)
_TIME_TAIL = re.compile(r"\s*\d{1,2}\s*[:.\-]\s*\d{2}\s*(am|pm)?\b.*$", re.I)


def clean_chat_text(text):
    """Remove clock times, app labels and OCR garbage so the analysis reads
    only what people actually said."""
    kept = []
    for raw in str(text).splitlines():
        line = _TIME_TAIL.sub("", raw).strip(" \t|_~-\u2014\u00a9\u00ae*+=<>")
        letters = sum(ch.isalpha() for ch in line)
        if letters < 3 or letters / max(len(line), 1) < 0.6 or _UI_NOISE.match(line):
            continue
        if "type a message" in line.lower() or not re.search(r"[A-Za-z]{3,}", line):
            continue
        line = re.sub(r"(\s+[^\w\s]+\w?)+$", "", line)
        kept.append(line)
    return "\n".join(kept)


def extract_text(image_source):
    """
    Extract text from an image.

    Returns:
        tuple[str, str | None]:
        (extracted_text, message)

    The second value is None on success and contains a readable
    error message when OCR fails.
    """

    try:
        if isinstance(image_source, Image.Image):
            image = image_source

        elif isinstance(image_source, (bytes, bytearray)):
            image = Image.open(io.BytesIO(image_source))

        elif isinstance(image_source, (str, Path)):
            image = Image.open(image_source)

        elif hasattr(image_source, "read"):
            image_source.seek(0)
            image = Image.open(image_source)

        else:
            return "", "Unsupported image input."

        image = image.convert("RGB")

        image = _chat_pane(image)
        if image.width < 1800:
            image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)

        image = _for_ocr(image)
        text = clean_chat_text(pytesseract.image_to_string(image)).strip()

        if not text:
            return "", "OCR completed, but no readable text was detected."

        return text, None

    except pytesseract.TesseractNotFoundError:
        return (
            "",
            "Tesseract OCR was not found. "
            "Wingman checked the standard Windows installation paths.",
        )

    except Exception as exc:
        return "", f"OCR processing failed: {exc}"