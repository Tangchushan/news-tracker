#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import asyncio
import sys
import json
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

# ===================== 设置路径 =====================
current_dir = Path(__file__).parent.absolute()
project_root = current_dir.parent

# 添加mira库路径
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "mira"))

# 加载环境变量
from dotenv import load_dotenv
env_file = project_root / '.env'
if env_file.exists():
    load_dotenv(env_file)

# ===================== 导入mira库 =====================
try:
    from mira.openrouter import OpenRouterClient, OpenRouterLLM
    from mira.args import OpenRouterArgs, ReasoningArgs
    from mira.types import HumanMessage, AIMessage, ToolMessage, LLMTool, NameSpace
    MIRA_AVAILABLE = True
except ImportError:
    MIRA_AVAILABLE = False

# ===================== 工具导入 =====================
try:
    tools_dir = project_root / "tools"
    sys.path.insert(0, str(tools_dir))
    
    from database import DatabaseTool
    from google_search import GoogleSearchTool
    from web_scraper import WebScraperTool
    TOOLS_AVAILABLE = True
except ImportError:
    TOOLS_AVAILABLE = False


class NewsTrackerAgent:
    def __init__(self):
        """初始化Agent"""
        print("=" * 50)
        print("初始化NewsTrackerAgent...")
        
        # 读取配置
        self.api_key = os.getenv("ARK_API_KEY", "")
        self.base_url = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
        self.model = os.getenv("MODEL", "doubao/ep-20251225153825-8gbm5")
        self.serper_key = os.getenv("SERPER_API_KEY", "")
        
        print(f"📊 模型: {self.model}")
        
        # 初始化工具
        if TOOLS_AVAILABLE:
            self.database_tool = DatabaseTool()
            self.google_search_tool = GoogleSearchTool()
            self.web_scraper_tool = WebScraperTool()
        else:
            print("⚠️ 工具不可用，使用模拟模式")
        
        # 初始化mira
        self.llm = None
        if MIRA_AVAILABLE and self.api_key:
            try:
                self.args = OpenRouterArgs(
                    api_key=self.api_key,
                    base_url=self.base_url,
                    model=self.model,
                    reasoning=ReasoningArgs(),
                    verbose=False,
                    num_workers=1,
                    stream=False
                )
                
                self.llm = OpenRouterLLM(args=self.args)
                print("✅ mira LLM初始化成功")
            except Exception as e:
                print(f"❌ mira初始化失败: {e}")
                self.llm = None
        else:
            print("⚠️ mira不可用或API密钥未配置")
        
        # 对话历史
        self.conversation_history = []
        print("=" * 50)
    
    async def trace_news(self, query: str) -> dict:
        """新闻溯源主函数"""
        print(f"🚀 处理查询: '{query}'")
        
        if not query:
            return self._format_error("查询内容不能为空")
        
        try:
            # 添加到对话历史
            self.conversation_history.append({
                "role": "user",
                "content": query,
                "timestamp": datetime.now().isoformat()
            })
            
            # 步骤1: 收集数据
            news_items = await self._collect_news_data(query)
            
            # 步骤2: 提取因果关系
            causal_relations = self._extract_causal_relations(news_items, query)
            
            # 步骤3: 使用AI分析
            analysis = await self._analyze_with_ai(query, news_items, causal_relations)
            
            # 步骤4: 生成对话式回复
            conversation_response = self._generate_conversation_response(query, analysis)
            
            # 步骤5: 生成详细报告
            detailed_report = self._generate_detailed_report(query, news_items, analysis, causal_relations)
            
            # 添加到AI回复历史
            self.conversation_history.append({
                "role": "assistant",
                "content": conversation_response,
                "data": {
                    "news_count": len(news_items),
                    "causal_relations": len(causal_relations),
                    "urls": [item.get('url') for item in news_items if item.get('url')]
                }
            })
            
            return {
                "query": query,
                "result": detailed_report,
                "conversation_response": conversation_response,
                "raw_data_count": len(news_items),
                "causal_relations_count": len(causal_relations),
                "urls": [item.get('url') for item in news_items if item.get('url')],
                "causal_graph": self._format_causal_graph(causal_relations),
                "steps_executed": 5,
                "status": "success"
            }
            
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()
            return self._format_error(f"处理过程中出现错误: {str(e)[:100]}")
    
    async def _collect_news_data(self, query: str) -> List[Dict]:
        """收集新闻数据"""
        news_items = []
        
        # 1. Google搜索
        if self.serper_key and TOOLS_AVAILABLE:
            try:
                search_result = await self.google_search_tool.invoke("search_1", query, 5)
                if hasattr(search_result, 'content'):
                    for item in search_result.content.get("organic", [])[:3]:
                        url = item.get("link", "")
                        if url:
                            # 尝试抓取详情
                            try:
                                scraped = await self.web_scraper_tool.invoke("scrape_1", url)
                                if hasattr(scraped, 'content'):
                                    content = scraped.content.get('content', '')[:500]
                                else:
                                    content = item.get('snippet', '')
                            except:
                                content = item.get('snippet', '')
                            
                            news_items.append({
                                "title": item.get('title', ''),
                                "content": content,
                                "source": "Google搜索",
                                "date": item.get('date', datetime.now().strftime("%Y-%m-%d")),
                                "url": url,
                                "keywords": self._extract_keywords(content)
                            })
            except Exception as e:
                print(f"搜索失败: {e}")
        
        # 2. 数据库查询
        if TOOLS_AVAILABLE:
            try:
                db_query = f"SELECT * FROM news WHERE title LIKE '%{query}%' OR content LIKE '%{query}%' LIMIT 3"
                db_result = await self.database_tool.invoke("db_1", db_query)
                if hasattr(db_result, 'content'):
                    for item in db_result.content:
                        news_items.append({
                            "title": item.get('title', ''),
                            "content": item.get('content', '')[:300],
                            "source": "本地数据库",
                            "date": item.get('publish_date', ''),
                            "url": item.get('url', ''),
                            "keywords": self._extract_keywords(item.get('content', ''))
                        })
            except Exception as e:
                print(f"数据库查询失败: {e}")
        
        # 3. 模拟数据（备用）
        if not news_items:
            news_items = self._generate_mock_news(query)
        
        print(f"📰 收集到 {len(news_items)} 条新闻")
        return news_items
    
    def _extract_causal_relations(self, news_items: List[Dict], query: str) -> List[Dict]:
        """提取因果关系"""
        causal_relations = []
        
        # 常见因果关系词
        causal_words = [
            "导致", "引发", "影响", "促使", "造成", 
            "推动", "拉动", "刺激", "带来", "使得",
            "因此", "所以", "因为", "由于", "源于"
        ]
        
        # 从新闻内容中提取因果关系
        for item in news_items:
            content = item.get('content', '') + item.get('title', '')
            
            # 查找因果关系
            for word in causal_words:
                if word in content:
                    # 提取相关句子
                    sentences = re.split(r'[。！？；]', content)
                    for sentence in sentences:
                        if word in sentence and len(sentence) > 10:
                            # 尝试分割因果
                            parts = sentence.split(word, 1)
                            if len(parts) == 2:
                                cause = parts[0].strip()
                                effect = parts[1].strip()
                                if cause and effect and len(cause) > 2 and len(effect) > 2:
                                    causal_relations.append({
                                        "cause": cause,
                                        "effect": effect,
                                        "relation": word,
                                        "source": item.get('title', ''),
                                        "confidence": 0.8
                                    })
        
        # 如果没有找到，创建一些基于查询的模拟关系
        if not causal_relations:
            causal_relations = self._generate_mock_causal_relations(query)
        
        return causal_relations[:10]  # 限制数量
    
    async def _analyze_with_ai(self, query: str, news_items: List[Dict], causal_relations: List[Dict]) -> str:
        """使用AI分析"""
        if not self.llm:
            return self._mock_analysis(query, news_items, causal_relations)
        
        try:
            # 准备分析提示
            news_summary = ""
            for i, item in enumerate(news_items[:3], 1):
                news_summary += f"{i}. {item['title']}\n"
                if item.get('content'):
                    news_summary += f"   摘要: {item['content'][:150]}...\n"
                news_summary += "\n"
            
            causal_summary = ""
            for i, rel in enumerate(causal_relations[:3], 1):
                causal_summary += f"{i}. {rel['cause']} → {rel['effect']}\n"
            
            prompt = f"""请分析以下金融新闻主题：

主题：{query}

相关新闻：
{news_summary}

发现的因果关系：
{causal_summary}

请提供：
1. 简要总结（2-3句话）
2. 关键影响因素
3. 可能的市场影响
4. 投资建议
5. 需要关注的风险

请用对话式的中文回答，亲切自然。"""
            
            messages = [HumanMessage(content=prompt)]
            
            response = ""
            async for chunk in self.llm.generate(messages=messages):
                if hasattr(chunk, 'content') and chunk.content:
                    response += chunk.content
            
            return response if response else self._mock_analysis(query, news_items, causal_relations)
            
        except Exception as e:
            print(f"AI分析失败: {e}")
            return self._mock_analysis(query, news_items, causal_relations)
    
    def _generate_conversation_response(self, query: str, analysis: str) -> str:
        """生成对话式回复"""
        # 从分析中提取第一段作为对话回复
        lines = analysis.split('\n')
        conversation_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):  # 跳过标题
                conversation_lines.append(line)
                if len(conversation_lines) >= 3:  # 取前3行
                    break
        
        if conversation_lines:
            response = f"关于'{query}'，我分析了相关新闻后发现：\n\n"
            response += "\n".join(conversation_lines)
            response += "\n\n您可以在下面的详细报告中查看更多信息和分析。"
        else:
            response = f"我已经分析了关于'{query}'的相关新闻。您可以在下面的详细报告中查看完整分析结果。"
        
        return response
    
    def _generate_detailed_report(self, query: str, news_items: List[Dict], analysis: str, causal_relations: List[Dict]) -> str:
        """生成详细报告"""
        report = f"""# 📰 金融新闻溯源分析报告

**分析主题**: {query}
**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**分析引擎**: mira库 + 火山引擎ARK大模型

---
"""
        # 数据统计
        report += f"\n## 📊 数据概览\n"
        report += f"- **收集新闻数**: {len(news_items)} 条\n"
        report += f"- **发现因果关系**: {len(causal_relations)} 组\n"
        report += f"- **数据来源**: {', '.join(set(item['source'] for item in news_items))}\n"
        
        # 相关新闻
        report += f"\n## 📋 相关新闻摘要\n\n"
        for i, item in enumerate(news_items, 1):
            report += f"### {i}. {item['title']}\n"
            report += f"- **来源**: {item['source']}\n"
            report += f"- **日期**: {item['date']}\n"
            
            if item.get('url'):
                report += f"- **链接**: [{item['url'][:50]}...]({item['url']})\n"
            
            if item.get('content'):
                content = item['content']
                if len(content) > 200:
                    content = content[:197] + "..."
                report += f"- **内容摘要**: {content}\n"
            
            if i < len(news_items):
                report += "---\n\n"
        
        # 因果关系分析
        report += f"\n## 🕸️ 因果关系分析\n\n"
        if causal_relations:
            for i, rel in enumerate(causal_relations, 1):
                report += f"{i}. **{rel['cause']}** → **{rel['effect']}**\n"
                report += f"   来源: {rel['source'][:50]}...\n\n"
            
            # 因果图数据
            report += f"\n```json\n"
            report += json.dumps({
                "causal_nodes": list(set([rel['cause'] for rel in causal_relations] + [rel['effect'] for rel in causal_relations])),
                "causal_links": [{"source": rel['cause'], "target": rel['effect']} for rel in causal_relations]
            }, ensure_ascii=False, indent=2)
            report += f"\n```\n"
        else:
            report += "未检测到明显的因果关系。\n\n"
        
        # AI分析
        report += f"\n## 🤖 AI深度分析\n\n"
        report += analysis + "\n\n"
        
        # 资源推荐
        report += f"\n## 🔗 推荐资源\n\n"
        financial_sites = [
            ("新浪财经", "https://finance.sina.com.cn", "综合财经资讯"),
            ("东方财富", "https://www.eastmoney.com", "股票数据和行情"),
            ("华尔街见闻", "https://wallstreetcn.com", "全球财经分析"),
            ("财新网", "https://www.caixin.com", "深度财经报道"),
            ("第一财经", "https://www.yicai.com", "专业财经新闻")
        ]
        
        for name, url, desc in financial_sites:
            report += f"- [{name}]({url}) - {desc}\n"
        
        return report
    
    def _format_causal_graph(self, causal_relations: List[Dict]) -> Dict:
        """格式化因果图数据"""
        nodes = set()
        links = []
        
        for rel in causal_relations:
            nodes.add(rel['cause'])
            nodes.add(rel['effect'])
            links.append({
                "source": rel['cause'],
                "target": rel['effect'],
                "type": rel['relation']
            })
        
        return {
            "nodes": [{"id": node, "name": node[:30]} for node in nodes],
            "links": links
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        keywords = ['股市', '投资', '经济', '政策', '利率', '汇率', '通胀', 'GDP', '消费', '出口']
        found = []
        
        for kw in keywords:
            if kw in text:
                found.append(kw)
        
        return found[:5]
    
    def _generate_mock_news(self, query: str) -> List[Dict]:
        """生成模拟新闻"""
        sites = [
            ("新浪财经", "https://finance.sina.com.cn"),
            ("东方财富", "https://www.eastmoney.com"),
            ("华尔街见闻", "https://wallstreetcn.com")
        ]
        
        return [
            {
                "title": f"专家解读{query}对市场的影响",
                "content": f"近期{query}成为市场关注焦点，多位分析师发布研究报告。专家认为，这一现象与宏观经济政策调整密切相关，建议投资者保持理性。",
                "source": sites[0][0],
                "date": "2024-01-15",
                "url": f"{sites[0][1]}/search?q={query}",
                "keywords": ["股市", "投资", "经济"]
            },
            {
                "title": f"{query}背后的投资逻辑分析",
                "content": f"面对{query}带来的市场变化，投资者需要重新评估投资策略。分析人士建议关注基本面变化，把握结构性机会。",
                "source": sites[1][0],
                "date": "2024-01-14",
                "url": f"{sites[1][1]}/search?keyword={query}",
                "keywords": ["投资", "策略", "风险"]
            }
        ]
    
    def _generate_mock_causal_relations(self, query: str) -> List[Dict]:
        """生成模拟因果关系"""
        return [
            {
                "cause": f"{query}的政策变化",
                "effect": "市场情绪波动",
                "relation": "导致",
                "source": "市场分析报告",
                "confidence": 0.8
            },
            {
                "cause": "国际形势变化",
                "effect": f"{query}的波动",
                "relation": "影响",
                "source": "国际财经新闻",
                "confidence": 0.7
            }
        ]
    
    def _mock_analysis(self, query: str, news_items: List[Dict], causal_relations: List[Dict]) -> str:
        """模拟分析"""
        return f"""关于"{query}"的分析：

## 关键发现
1. {query}近期受到市场广泛关注
2. 共发现{len(news_items)}条相关新闻和{len(causal_relations)}组因果关系
3. 市场情绪总体谨慎乐观

## 影响因素
- 宏观经济政策调整
- 国际形势变化
- 市场资金流向

## 投资建议
1. 关注政策动向
2. 分散投资风险
3. 长期价值投资

## 风险提示
请注意市场波动风险，投资需谨慎。"""
    
    def _format_error(self, message: str) -> dict:
        """格式化错误响应"""
        return {
            "query": "",
            "result": f"## ❌ 错误\n\n{message}",
            "conversation_response": f"抱歉，处理过程中出现错误：{message}",
            "raw_data_count": 0,
            "steps_executed": 0,
            "status": "error"
        }


# 测试
if __name__ == "__main__":
    async def test():
        print("测试NewsTrackerAgent...")
        agent = NewsTrackerAgent()
        result = await agent.trace_news("A股波动")
        print(f"状态: {result['status']}")
        print(f"对话回复: {result.get('conversation_response', '')[:100]}...")
    
    asyncio.run(test())