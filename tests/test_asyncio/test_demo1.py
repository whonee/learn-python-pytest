import asyncio
import contextlib
import time

import pytest
import pytest_asyncio


@pytest_asyncio.fixture
async def f1():
    print("\nasync set up")
    yield 1
    print("\nasync tear down")


async def get_data(delay):
    print(f"\nstart get data with delay {delay}")
    await asyncio.sleep(delay)
    print(f"\nend get data with delay {delay}")
    return delay


# @pytest.mark.asyncio
async def test_get_data(f1):
    print(f"\nreturn from f1 is {f1}")
    results = await asyncio.gather(get_data(1), get_data(2))
    assert results == [1, 2]


@pytest.mark.parametrize("num, expected", [(1, 1), (2, 2)])
async def test_paralled(num, expected):
    await asyncio.sleep(1)
    assert num == expected


data = [(1, 1), (2, 2)]


async def task(idx):
    num, expected = data[idx]
    await asyncio.sleep(1)
    assert num == expected


async def test_paralled2():
    t1 = asyncio.create_task(task(0))
    t2 = asyncio.create_task(task(1))

    await t1
    await t2
