# news_tracker/tools/database.py
import os
import sqlite3
import sys  # 添加这行
from pydantic import BaseModel

# 确保路径正确
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.append(project_root)

from mira.types import ToolMessage

class DatabaseQueryArgs(BaseModel):
    query: str

class DatabaseTool:
    def __init__(self, db_path: str = "news.db"):
        # 使用绝对路径
        self.db_path = os.path.join(project_root, db_path)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS news (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    content TEXT,
                    source TEXT,
                    publish_date TEXT,
                    url TEXT UNIQUE,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
    
    @classmethod
    def schema(cls):
        return {
            "name": "database_query",
            "description": "查询本地新闻数据库，获取已存储的金融新闻数据",
            "parameters": DatabaseQueryArgs.model_json_schema()
        }
    
    async def invoke(self, tool_call_id: str, query: str) -> ToolMessage:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query)
                results = [dict(row) for row in cursor.fetchall()]
                
                return ToolMessage(
                    tool_call_id=tool_call_id,
                    name="database_query",
                    content=results
                )
        except Exception as e:
            print(f"数据库查询错误: {e}")
            return ToolMessage(
                tool_call_id=tool_call_id,
                content={"error": f"数据库查询失败：{str(e)}"}
            )