# news_tracker/tools/google_search.py
import os
import sys  # 确保有这行
import requests
from pydantic import BaseModel
from mira.types import ToolMessage

class GoogleSearchArgs(BaseModel):
    query: str
    num_results: int = 5

class GoogleSearchTool:
    @classmethod
    def schema(cls):
        return {
            "name": "google_search",
            "description": "使用Google搜索获取金融新闻相关的最新信息",
            "parameters": GoogleSearchArgs.model_json_schema()
        }
    
    async def invoke(self, tool_call_id: str, query: str, num_results: int = 5) -> ToolMessage:
        api_key = os.getenv("SERPER_API_KEY")
        if not api_key:
            return ToolMessage(
                tool_call_id=tool_call_id,
                content=f"错误：未配置SERPER_API_KEY，请在.env文件中添加该密钥"
            )
        
        try:
            response = requests.get(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": api_key},
                params={"q": query, "num": num_results}
            )
            response.raise_for_status()
            return ToolMessage(
                tool_call_id=tool_call_id,
                name="google_search",
                content=response.json()
            )
        except Exception as e:
            return ToolMessage(
                tool_call_id=tool_call_id,
                content=f"Google搜索调用失败：{str(e)}"
            )