#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path
import asyncio

# ===================== 设置Python路径 =====================
current_dir = Path(__file__).parent.absolute()
project_root = current_dir.parent

# 添加必要的路径
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "mira"))

print("=" * 60)
print("📁 项目根目录:", project_root)
print("📁 当前工作目录:", os.getcwd())
print("=" * 60)

# 加载环境变量
from dotenv import load_dotenv
env_file = project_root / '.env'
if env_file.exists():
    load_dotenv(env_file)
    print("✅ 已加载环境变量")
else:
    print("⚠️  未找到.env文件")

# ===================== 导入Agent =====================
agent = None
try:
    # 尝试直接导入
    from agent.news_tracker_agent import NewsTrackerAgent
    print("✅ Agent导入成功")
    
    # 初始化Agent
    agent = NewsTrackerAgent()
    print("✅ Agent初始化成功")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    
    # 尝试动态导入
    try:
        agent_path = project_root / "agent" / "news_tracker_agent.py"
        if agent_path.exists():
            import importlib.util
            spec = importlib.util.spec_from_file_location("news_tracker_agent", str(agent_path))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            agent = module.NewsTrackerAgent()
            print("✅ 动态导入成功")
    except Exception as e2:
        print(f"❌ 动态导入也失败: {e2}")
        agent = None

print("=" * 60)

# ===================== FastAPI应用 =====================
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="金融新闻溯源API",
    description="基于mira库的金融新闻分析和溯源系统",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

@app.post("/api/trace-news")
async def trace_news(request: QueryRequest):
    """新闻溯源API接口"""
    print(f"📥 收到查询: {request.query}")
    
    if agent is None:
        raise HTTPException(status_code=500, detail="Agent未初始化")
    
    try:
        result = await agent.trace_news(request.query)
        return result
    except Exception as e:
        print(f"❌ 处理错误: {e}")
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)[:100]}")

@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy" if agent else "unhealthy",
        "service": "news_tracker",
        "model": os.getenv("MODEL", "unknown"),
        "agent": "active" if agent else "inactive"
    }

@app.get("/")
async def root():
    """根目录"""
    return {
        "service": "金融新闻溯源系统",
        "version": "1.0.0",
        "description": "基于AI的金融新闻分析和溯源平台",
        "endpoints": {
            "新闻溯源": "POST /api/trace-news",
            "健康检查": "GET /api/health"
        }
    }

if __name__ == "__main__":
    print("🚀 启动金融新闻溯源系统后端")
    print(f"🏠 服务地址: http://0.0.0.0:8001")
    print(f"📝 API文档: http://localhost:8001/docs")
    print("=" * 60)
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8001,
        log_level="info"
    )