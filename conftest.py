import time

import pytest


@pytest.fixture
def fixture_in_conftest_in_work_dir():
    print(
        f"\n=== [fixture] [fixture_in_conftest_in_work_dir] in **{__file__.split('/')[-1]}** is called ==="
    )


# @pytest.fixture(autouse=True)
# def timmer_for_function():
#     start = time.time()
#     yield
#     print(f"\ntime: {time.time() - start}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    start = time.perf_counter()
    print(f"\n▶ 开始: {item.nodeid}")
    yield
    elapsed = time.perf_counter() - start
    print(f"\n■ 结束: {item.nodeid}  耗时: {elapsed:.3f}s")
