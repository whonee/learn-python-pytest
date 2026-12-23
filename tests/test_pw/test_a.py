import pytest
from playwright.async_api import Page


@pytest.mark.asyncio
async def test_open_browser(page: Page):
    await page.goto("https://baidu.com")
