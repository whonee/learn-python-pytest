import pytest


@pytest.fixture
def fixture_yield():
    print(f"\n===[fixture][fixture_yield][before] in {__file__} is called ===")
    x = yield 10
    print(f"\n{x} is passed to fixture from case")
    print(f"\n===[fixture][fixture_yield][after] in {__file__} is called ===")
    # raise ValueError("teardown error") # teardown exception -> case fail


def test_fixture_yield(fixture_yield):
    print(f"{fixture_yield} is passed to case from fixture")
    assert fixture_yield == 10
