import pytest

from calc.stats import mean, rolling_mean


def test_mean_basic():
    assert mean([2, 4, 6]) == 4.0


def test_mean_empty_raises():
    with pytest.raises(ValueError):
        mean([])


def test_rolling_first_window():
    assert rolling_mean([2, 4, 6, 8], 2)[0] == 3.0


def test_rolling_slides_by_one():
    result = rolling_mean([1, 2, 3, 4, 5, 6], 3)
    assert result[0] == 2.0
    assert result[1] == 3.0


def test_rolling_constant_sequence():
    result = rolling_mean([5, 5, 5, 5], 2)
    assert result
    assert all(x == 5.0 for x in result)


def test_rolling_window_larger_than_seq():
    assert rolling_mean([1, 2], 5) == []


def test_rolling_invalid_window_raises():
    with pytest.raises(ValueError):
        rolling_mean([1, 2, 3], 0)
    with pytest.raises(ValueError):
        rolling_mean([1, 2, 3], -2)


def test_rolling_includes_last_window():
    # [1,2] [2,3] [3,4] [4,5] -> four windows
    assert rolling_mean([1, 2, 3, 4, 5], 2) == [1.5, 2.5, 3.5, 4.5]
