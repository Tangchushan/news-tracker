# news_tracker/tools/web_scraper.py
import os
import sys  # 确保有这行
from pydantic import BaseModel
from playwright.async_api import async_playwright
from mira.types import ToolMessage

class WebScraperArgs(BaseModel):
    url: str

class WebScraperTool:
    @classmethod
    def schema(cls):
        return {
            "name": "web_scraper",
            "description": "抓取指定URL的网页内容，用于解析金融新闻详情",
            "parameters": WebScraperArgs.model_json_schema()
        }
    
    async def invoke(self, tool_call_id: str, url: str) -> ToolMessage:
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, timeout=30000)
                title = await page.title()
                content = await page.inner_text("body")
                await browser.close()
                
                return ToolMessage(
                    tool_call_id=tool_call_id,
                    name="web_scraper",
                    content={
                        "url": url,
                        "title": title,
                        "content": content[:2000]
                    }
                )
        except Exception as e:
            return ToolMessage(
                tool_call_id=tool_call_id,
                content=f"网页抓取失败：{str(e)}"
            )