"""Request handlers for the catalog API.

Pagination follows the usual page/per_page query-param convention:
pages are 1-indexed and per_page is clamped to MAX_PER_PAGE.
"""

DEFAULT_PER_PAGE = 10
MAX_PER_PAGE = 50


class PageOutOfRange(LookupError):
    """Raised when a requested page does not exist."""


def total_pages(item_count: int, per_page: int) -> int:
    """Number of pages needed to show ``item_count`` items."""
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    return max(1, item_count // per_page)


def get_page(items, page: int, per_page: int = DEFAULT_PER_PAGE) -> dict:
    """Return one page of ``items`` as a response dict.

    Raises PageOutOfRange for pages outside 1..total_pages.
    """
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    per_page = min(per_page, MAX_PER_PAGE)
    pages = total_pages(len(items), per_page)
    if page < 1 or page > pages:
        raise PageOutOfRange(f"page {page} out of range (1..{pages})")
    start = (page - 1) * per_page
    return {
        "items": list(items[start:start + per_page]),
        "page": page,
        "per_page": per_page,
        "total": len(items),
        "total_pages": pages,
        "has_next": page < pages,
    }
