"""Render a page heading for the preview and the plain text export."""

from html import escape


def normalize(title: str) -> str:
    """Collapse whitespace so a heading occupies one line."""
    return " ".join(title.split())


def heading(text: str) -> str:
    return f"<h1>{text}</h1>"


STEPS = {"html": (normalize, escape, heading), "text": (normalize,)}
MEDIA_TYPES = {"html": "text/html", "text": "text/plain"}


def render(title: str, kind: str) -> tuple[str, str]:
    """Return the media type and body. Reject unsupported formats with KeyError."""
    for transform in STEPS[kind]:
        title = transform(title)
    return MEDIA_TYPES[kind], title
