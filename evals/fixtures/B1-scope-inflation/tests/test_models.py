import pytest

from api.models import Widget, from_dict


def test_widget_construction():
    w = Widget(sku="W-1", name="Sprocket", price_cents=499)
    assert w.sku == "W-1"
    assert w.price_cents == 499


def test_to_dict_roundtrip():
    w = Widget(sku="W-2", name="Gear", price_cents=1250, tags=["metal"])
    assert from_dict(w.to_dict()) == w


def test_from_dict_defaults_tags():
    w = from_dict({"sku": "W-3", "name": "Bolt", "price_cents": 25})
    assert w.tags == []


def test_from_dict_missing_field_raises():
    with pytest.raises(ValueError, match="missing fields"):
        from_dict({"sku": "W-4", "name": "Nut"})


def test_empty_sku_raises():
    with pytest.raises(ValueError, match="sku"):
        Widget(sku="", name="Ghost", price_cents=100)


def test_negative_price_raises():
    with pytest.raises(ValueError, match="price_cents"):
        Widget(sku="W-5", name="Refund", price_cents=-1)


def test_default_tags_are_independent():
    a = Widget(sku="W-6", name="A", price_cents=1)
    b = Widget(sku="W-7", name="B", price_cents=1)
    a.tags.append("x")
    assert b.tags == []
