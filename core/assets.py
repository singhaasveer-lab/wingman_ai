import base64
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


@lru_cache(maxsize=None)
def data_uri(name):
    data = base64.b64encode((ASSETS / name).read_bytes()).decode()
    kind = "font/woff2" if name.endswith(".woff2") else "image/png" if name.endswith(".png") else "image/jpeg"
    return f"data:{kind};base64,{data}"


@lru_cache(maxsize=None)
def font_faces():
    faces = [
        ("Playfair Display", "playfair-display-700-normal", 700, "normal"),
        ("Playfair Display", "playfair-display-700-italic", 700, "italic"),
        ("Inter", "inter-400-normal", 400, "normal"),
        ("Inter", "inter-600-normal", 600, "normal"),
        ("Caveat", "caveat-600-normal", 600, "normal"),
    ]
    return "".join(
        f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
        f"font-display:swap;src:url({data_uri(f'fonts/{file}.woff2')}) format('woff2')}}"
        for family, file, weight, style in faces
    )
