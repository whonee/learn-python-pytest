import time

import pytest


@pytest.fixture
def fixture_in_conftest_in_work_dir():
    print(
        f"\n=== [fixture] [fixture_in_conftest_in_work_dir] in **{__file__.split('/')[-1]}** is called ==="
    )


@pytest.fixture(autouse=True)
def timmer():
    start = time.time()
    yield
    print(f"\ntime: {time.time() - start}")
