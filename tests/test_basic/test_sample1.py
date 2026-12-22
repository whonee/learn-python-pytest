import pytest

from python_pytest import stats

# test stats.mean


def test_mean_with_empty_list_raise_ValueError():
    nums = []
    with pytest.raises(ValueError, match="empty") as execinfo:
        stats.mean(nums)
    assert "mean" in str(execinfo.value)


def test_mean_with_not_empty_list_return_mean_value():
    nums = [1, 2, 3]
    assert stats.mean(nums) == 2


# ---

# test stats.max


def test_max_with_empty_list_raise_ValueError():
    nums = []
    with pytest.raises(ValueError, match="empty") as execinfo:
        stats.max_value(nums)
    assert "max" in str(execinfo.value)


def test_max_with_not_empty_list_return_max_value():
    nums = [1, 2, 3]
    assert stats.max_value(nums) == 3


# ---

# test stats.normalize


def test_normalize_with_empty_list_raise_ValueError():
    nums = []
    with pytest.raises(ValueError, match="empty") as execinfo:
        stats.normalize(nums)
    assert "normalize" in str(execinfo.value)


def test_normalize_with_max_is_zero_in_list_raise_ZeroDivisonError():
    nums = [-1, -2, -3, 0]
    with pytest.raises(ZeroDivisionError, match="zero") as execinfo:
        stats.normalize(nums)
    assert "normalize" in str(execinfo.value)


def test_normalize_with_max_is_not_zero_in_list_return_normalized_list():
    nums = [1, 2, 3, 4]
    res = stats.normalize(nums)
    assert [1 / 4, 2 / 4, 3 / 4, 4 / 4] == pytest.approx(res)


# .-normalize
