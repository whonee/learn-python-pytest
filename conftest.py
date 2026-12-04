import pytest


@pytest.fixture
def fixture_in_conftest_in_work_dir():
    print(
        f"\n=== [fixture] [fixture_in_conftest_in_work_dir] in **{__file__.split('/')[-1]}** is called ==="
    )
