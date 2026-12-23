import asyncio

import pytest
from playwright.async_api import Page


async def test_open_browser(page: Page):
    await page.goto("/")
    print("\n", await page.title())
    await asyncio.sleep(3)
