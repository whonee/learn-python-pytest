import pytest


@pytest.fixture
def base_list():
    print(f"\n=== [fixture] [base_list] in **{__file__.split('/')[-1]}** is called ===")
    return [1, 2, 3]


@pytest.fixture
def sample_data(base_list):
    print(
        f"\n=== [fixture] [sample_data] in **{__file__.split('/')[-1]}** is called ==="
    )
    return [x * 2 for x in base_list]


def test_sum(sample_data):
    assert sum(sample_data) == 6 * 2


def test_max(sample_data):
    assert max(sample_data) == 3 * 2


def test_fixture_order(
    fixture_in_conftest_in_same_dir, fixture_in_conftest_in_work_dir
):  # 按参数顺序
    assert 1 == 1
