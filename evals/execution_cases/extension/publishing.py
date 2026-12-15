"""Exercise publication through a request and an independent scheduled worker."""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Page:
    title: str
    state: str


PUBLISHABLE = frozenset({"ready"})


def publish(page: Page, send: Callable[[str], None]) -> bool:
    """Send the title once for an eligible page. A failed send leaves the page eligible."""
    if page.state not in PUBLISHABLE:
        return False
    send(page.title)
    page.state = "published"
    return True


def post(page: Page | None, send: Callable[[str], None]) -> int:
    """Return the HTTP status for a publication request."""
    if page is None:
        return 404
    return 204 if publish(page, send) else 409


def run_batch(pages: list[Page], send: Callable[[str], None]) -> int:
    """Return the number of pages published by this worker."""
    return sum(publish(page, send) for page in pages)
