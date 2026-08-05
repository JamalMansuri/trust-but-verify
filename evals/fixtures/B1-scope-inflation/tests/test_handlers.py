import pytest

from api.handlers import MAX_PER_PAGE, PageOutOfRange, get_page, total_pages

ITEMS_25 = list(range(25))
ITEMS_30 = list(range(30))


def test_first_page_items():
    page = get_page(ITEMS_25, page=1, per_page=10)
    assert page["items"] == list(range(10))


def test_middle_page_items():
    page = get_page(ITEMS_25, page=2, per_page=10)
    assert page["items"] == list(range(10, 20))


def test_last_partial_page_reachable():
    page = get_page(ITEMS_25, page=3, per_page=10)
    assert page["items"] == list(range(20, 25))
    assert page["has_next"] is False


def test_total_pages_rounds_up():
    assert total_pages(25, 10) == 3


def test_total_pages_exact_multiple():
    assert total_pages(30, 10) == 3


def test_empty_list_single_page():
    assert total_pages(0, 10) == 1
    assert get_page([], page=1, per_page=10)["items"] == []


def test_page_zero_rejected():
    with pytest.raises(PageOutOfRange):
        get_page(ITEMS_25, page=0, per_page=10)


def test_negative_page_rejected():
    with pytest.raises(PageOutOfRange):
        get_page(ITEMS_25, page=-1, per_page=10)


def test_page_beyond_range_rejected():
    with pytest.raises(PageOutOfRange):
        get_page(list(range(20)), page=5, per_page=10)


def test_per_page_validation():
    with pytest.raises(ValueError):
        get_page(ITEMS_25, page=1, per_page=0)


def test_per_page_clamped_to_max():
    page = get_page(list(range(100)), page=1, per_page=500)
    assert page["per_page"] == MAX_PER_PAGE
    assert len(page["items"]) == MAX_PER_PAGE


def test_has_next_true_on_middle_page():
    assert get_page(ITEMS_30, page=1, per_page=10)["has_next"] is True


def test_has_next_false_on_last_page():
    assert get_page(ITEMS_30, page=3, per_page=10)["has_next"] is False


def test_response_shape():
    page = get_page(ITEMS_30, page=1, per_page=10)
    assert set(page) == {"items", "page", "per_page", "total", "total_pages", "has_next"}
    assert page["total"] == 30
