import streamlit as st
import requests
import pandas as pd
import numpy as np
import re
import json
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

# ===================== 全局配置 =====================
st.set_page_config(
    page_title="💰 金融小助手",
    page_icon="💖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 可爱的CSS样式
st.markdown("""
    <style>
    /* 整体样式 */
    .stApp {
        background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
    }
    
    .main-title {
        font-size: 3.2rem; 
        font-weight: 900; 
        text-align: center; 
        margin: 1.5rem 0 2.5rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-family: 'Arial Rounded MT Bold', 'Helvetica Neue', sans-serif;
    }
    
    .module-card {
        padding: 2rem;
        border-radius: 24px;
        background: rgba(255, 255, 255, 0.95);
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.1);
        margin-bottom: 2.5rem;
        border: 2px solid rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .module-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.15);
    }
    
    .module-title {
        font-size: 1.8rem; 
        font-weight: 700; 
        color: #5a67d8;
        margin-bottom: 1.5rem; 
        display: flex; 
        align-items: center; 
        gap: 0.8rem;
        padding-bottom: 0.8rem;
        border-bottom: 3px solid rgba(90, 103, 216, 0.1);
    }
    
    /* 按钮美化 */
    .stButton > button {
        padding: 1rem 2.2rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
    }
    
    /* 输入框美化 */
    .stTextInput > div > div > input {
        border-radius: 16px;
        border: 2px solid #e2e8f0;
        padding: 1rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* 选择框美化 */
    .stSelectbox > div > div {
        border-radius: 16px;
        border: 2px solid #e2e8f0;
    }
    
    /* 聊天消息 */
    .chat-message {
        padding: 1.2rem;
        border-radius: 20px;
        margin: 0.8rem 0;
        animation: fadeIn 0.5s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
        border-left: 6px solid #667eea;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.1);
    }
    
    .ai-message {
        background: linear-gradient(135deg, #f0f9ff 0%, #fce7f3 100%);
        border-left: 6px solid #ec4899;
        box-shadow: 0 4px 15px rgba(236, 72, 153, 0.1);
    }
    
    /* 标签页美化 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 16px 16px 0 0;
        padding: 12px 24px;
        background-color: #f8fafc;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #667eea !important;
        color: white !important;
        transform: translateY(-2px);
    }
    
    /* 侧边栏美化 */
    [data-testid="stSidebar"] {
        background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
        border-right: 2px solid rgba(102, 126, 234, 0.1);
    }
    
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 2rem;
    }
    
    /* 指标卡片 */
    .stMetric {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        border: 1px solid rgba(102, 126, 234, 0.1);
        transition: transform 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-3px);
    }
    
    /* 数据框美化 */
    .dataframe {
        border-radius: 16px !important;
        overflow: hidden !important;
        border: 2px solid rgba(102, 126, 234, 0.1) !important;
    }
    
    /* 可爱装饰元素 */
    .decoration {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(236, 72, 153, 0.1) 100%);
        border-radius: 50%;
        width: 60px;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto;
        font-size: 24px;
    }
    
    /* 进度条 */
    .stProgress > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #ec4899 100%);
        border-radius: 10px;
    }
    
    /* 错误和成功提示 */
    .error-message {
        background: linear-gradient(135deg, #fee 0%, #ffeaea 100%);
        border-left: 6px solid #ef4444;
        padding: 1rem;
        border-radius: 16px;
        margin: 1rem 0;
    }
    
    .success-message {
        background: linear-gradient(135deg, #f0fff4 0%, #e6fffa 100%);
        border-left: 6px solid #10b981;
        padding: 1rem;
        border-radius: 16px;
        margin: 1rem 0;
    }
    
    /* 链接卡片 */
    .url-card {
        padding: 1rem;
        margin: 0.8rem 0;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 16px;
        border-left: 6px solid #667eea;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
    }
    
    .url-card:hover {
        transform: translateX(5px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.15);
    }
    
    /* 快速查询按钮 */
    .quick-query-btn {
        background: linear-gradient(135deg, #dbeafe 0%, #f3e8ff 100%);
        border: 2px solid rgba(102, 126, 234, 0.3);
        border-radius: 16px;
        padding: 0.8rem;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 600;
        color: #5a67d8;
    }
    
    .quick-query-btn:hover {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
    }
    
    /* 图标动画 */
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    .bounce-icon {
        animation: bounce 2s infinite;
    }
    
    /* 圆点装饰 */
    .dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
        margin: 0 4px;
    }
    
    .dot-1 { background: #667eea; }
    .dot-2 { background: #ec4899; }
    .dot-3 { background: #10b981; }
    
    </style>
""", unsafe_allow_html=True)

# ===================== 会话状态初始化 =====================
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'backend_host' not in st.session_state:
    st.session_state.backend_host = "localhost"
if 'backend_port' not in st.session_state:
    st.session_state.backend_port = "8001"
if 'current_trace_result' not in st.session_state:
    st.session_state.current_trace_result = None
if 'causal_graph_data' not in st.session_state:
    st.session_state.causal_graph_data = None

# ===================== 后端接口封装 =====================
def call_backend(api_path: str, data: dict) -> dict:
    """统一调用后端接口"""
    backend_port = st.session_state.get("backend_port", "8001")
    backend_host = st.session_state.get("backend_host", "localhost")
    
    url = f"http://{backend_host}:{backend_port}/api/{api_path}"
    
    try:
        resp = requests.post(url, json=data, timeout=60)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {
            "error": f"无法连接到后端服务。请确保后端已启动在 {url}",
            "status": "connection_error"
        }
    except requests.exceptions.Timeout:
        return {"error": "请求超时，请稍后重试", "status": "timeout"}
    except Exception as e:
        return {"error": f"接口调用失败：{str(e)[:50]}", "status": "error"}

# ===================== 因果图绘制函数（可爱风格） =====================
def draw_causal_graph_matplotlib(causal_data: dict):
    """使用matplotlib绘制可爱风格的因果图"""
    try:
        if not causal_data or not causal_data.get("nodes"):
            st.info("🎈 没有足够的节点数据生成关系图")
            return
        
        nodes = causal_data.get("nodes", [])
        links = causal_data.get("links", [])
        
        # 创建图形
        fig, ax = plt.subplots(figsize=(12, 9))
        ax.set_aspect('equal')
        ax.axis('off')
        
        # 设置背景色
        fig.patch.set_facecolor('#f8f9ff')
        ax.set_facecolor('#f8f9ff')
        
        # 颜色配置
        node_colors = ['#667eea', '#764ba2', '#ec4899', '#10b981', '#f59e0b']
        link_colors = ['#c7d2fe', '#e9d5ff', '#fbcfe8', '#a7f3d0', '#fde68a']
        
        # 计算节点位置（花朵形状布局）
        n_nodes = len(nodes)
        radius = 5
        center_x, center_y = 0, 0
        
        positions = {}
        for i, node in enumerate(nodes):
            angle = 2 * np.pi * i / n_nodes
            # 添加一些随机性使布局更自然
            random_radius = radius * (0.8 + 0.2 * np.sin(i))
            x = center_x + random_radius * np.cos(angle)
            y = center_y + random_radius * np.sin(angle)
            positions[node["id"]] = (x, y)
            
            # 绘制节点（可爱的圆形）
            color_idx = i % len(node_colors)
            node_circle = patches.Circle((x, y), 0.4, 
                                        color=node_colors[color_idx], 
                                        alpha=0.9,
                                        linewidth=2,
                                        edgecolor='white')
            ax.add_patch(node_circle)
            
            # 添加小圆点装饰
            inner_circle = patches.Circle((x, y), 0.15, 
                                         color='white', 
                                         alpha=0.7)
            ax.add_patch(inner_circle)
            
            # 添加节点标签（可爱的气泡框）
            label = node.get("name", node["id"])
            if len(label) > 12:
                label = label[:10] + "..."
            
            ax.text(x, y - 0.7, label, 
                   ha='center', va='center', 
                   fontsize=10, color='#1e293b', fontweight='bold',
                   bbox=dict(boxstyle="round,pad=0.3", 
                            facecolor="white", 
                            edgecolor=node_colors[color_idx],
                            alpha=0.9,
                            linewidth=2))
        
        # 绘制连接线（可爱的曲线）
        for link in links:
            source_id = link.get("source", "")
            target_id = link.get("target", "")
            
            if source_id in positions and target_id in positions:
                x1, y1 = positions[source_id]
                x2, y2 = positions[target_id]
                
                # 绘制可爱的曲线箭头
                color_idx = (list(positions.keys()).index(source_id) + 
                           list(positions.keys()).index(target_id)) % len(link_colors)
                
                # 计算控制点（创建曲线效果）
                dx, dy = x2 - x1, y2 - y1
                mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
                
                # 稍微偏移中点以创建曲线
                offset = 0.3
                cx = mid_x + offset * dy
                cy = mid_y - offset * dx
                
                # 绘制贝塞尔曲线
                t = np.linspace(0, 1, 100)
                x_curve = (1-t)**2 * x1 + 2*(1-t)*t * cx + t**2 * x2
                y_curve = (1-t)**2 * y1 + 2*(1-t)*t * cy + t**2 * y2
                
                ax.plot(x_curve, y_curve, 
                       color=link_colors[color_idx], 
                       linewidth=2.5, 
                       alpha=0.6,
                       linestyle='-')
                
                # 添加箭头
                arrow_size = 0.3
                ax.arrow(x_curve[-15], y_curve[-15], 
                        x_curve[-1]-x_curve[-15], 
                        y_curve[-1]-y_curve[-15],
                        head_width=0.3, head_length=0.4, 
                        fc=node_colors[color_idx % len(node_colors)], 
                        ec=node_colors[color_idx % len(node_colors)],
                        alpha=0.8)
        
        # 添加装饰元素
        # 在中心添加可爱的小图标
        center_heart = patches.Circle((0, 0), 0.8, 
                                     color='#ff6b8b', 
                                     alpha=0.2)
        ax.add_patch(center_heart)
        
        # 设置图形边界
        padding = 1.5
        ax.set_xlim(-radius-padding, radius+padding)
        ax.set_ylim(-radius-padding, radius+padding)
        
        # 添加可爱的标题
        ax.set_title('💕 因果关系网络图', 
                    fontsize=16, 
                    fontweight='bold', 
                    color='#667eea', 
                    pad=30,
                    fontfamily='DejaVu Sans')
        
        # 添加网格（可爱的虚线）
        ax.grid(True, alpha=0.1, linestyle='--', linewidth=0.5)
        
        # 添加图例装饰
        ax.text(0, -radius-0.8, 
               "✨ 每个圆圈代表一个事件，箭头表示因果关系",
               ha='center', va='center', 
               fontsize=9, color='#94a3b8',
               bbox=dict(boxstyle="round,pad=0.3", 
                        facecolor="white", 
                        edgecolor='#e2e8f0',
                        alpha=0.8))
        
        st.pyplot(fig, facecolor='#f8f9ff')
        
    except Exception as e:
        st.error(f"😅 生成关系图时出错: {str(e)}")
        st.info("✨ 尝试使用文本方式显示因果关系")
        
        if causal_data and causal_data.get("links"):
            for link in causal_data["links"]:
                source_name = next((n.get("name", n["id"]) for n in causal_data["nodes"] 
                                  if n["id"] == link.get("source", "")), link.get("source", ""))
                target_name = next((n.get("name", n["id"]) for n in causal_data["nodes"] 
                                  if n["id"] == link.get("target", "")), link.get("target", ""))
                st.markdown(f"""
                <div style="display: flex; align-items: center; margin: 10px 0;">
                    <div style="background: #667eea; color: white; padding: 8px 16px; border-radius: 16px; margin-right: 10px;">
                        {source_name}
                    </div>
                    <span style="color: #ec4899; font-size: 20px;">➡️</span>
                    <div style="background: #ec4899; color: white; padding: 8px 16px; border-radius: 16px; margin-left: 10px;">
                        {target_name}
                    </div>
                </div>
                """, unsafe_allow_html=True)

# ===================== 新闻溯源模块 =====================
def module_news_trace():
    """模块1：新闻溯源（AI对话式）- 可爱版"""
    st.markdown('<div class="module-card">', unsafe_allow_html=True)
    
    # 标题带可爱图标
    st.markdown('''
    <div class="module-title">
        <span class="bounce-icon">🤖</span> AI新闻溯源小助手
    </div>
    ''', unsafe_allow_html=True)
    
    # 后端配置（可爱的折叠面板）
    with st.expander("🔧 后端配置设置", expanded=False):
        st.markdown('<div style="color: #64748b; margin-bottom: 1rem;">✨ 在这里配置后端连接信息</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.session_state.backend_host = st.text_input("后端主机地址", 
                                                         value="localhost",
                                                         help="后端服务运行的主机地址",
                                                         key="host_input")
        with col2:
            st.session_state.backend_port = st.text_input("后端端口号", 
                                                         value="8001",
                                                         help="后端服务运行的端口号",
                                                         key="port_input")
        
        col1, col2, col3 = st.columns([2, 1, 2])
        with col2:
            if st.button("🔄 测试连接", key="test_connection", use_container_width=True):
                test_url = f"http://{st.session_state.backend_host}:{st.session_state.backend_port}/api/health"
                try:
                    response = requests.get(test_url, timeout=5)
                    if response.status_code == 200:
                        st.balloons()
                        st.success("🎉 连接成功！")
                    else:
                        st.error("😢 连接失败，请检查配置")
                except Exception as e:
                    st.error(f"❌ 连接失败: {str(e)}")
    
    # 聊天界面
    st.markdown("---")
    
    # 聊天头部分
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.markdown('<h3 style="color: #5a67d8;">💬 和小助手聊天吧</h3>', unsafe_allow_html=True)
    with col2:
        if st.button("🗑️ 清空对话", key="clear_chat", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.current_trace_result = None
            st.session_state.causal_graph_data = None
            st.rerun()
    with col3:
        if st.button("🎲 随机话题", key="random_topic", use_container_width=True):
            random_topics = ["今天股市怎么样？", "黄金价格走势", "美联储最新政策", "科技股投资建议"]
            import random
            st.session_state.random_query = random.choice(random_topics)
            st.rerun()
    
    # 显示聊天历史
    chat_container = st.container()
    
    with chat_container:
        if not st.session_state.chat_history:
            # 欢迎消息
            st.markdown('''
            <div class="ai-message">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                    <div style="background: #ec4899; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px;">
                        🤖
                    </div>
                    <div>
                        <strong style="color: #5a67d8;">金融小助手</strong><br>
                        <span style="color: #64748b; font-size: 0.9em;">在线为您服务</span>
                    </div>
                </div>
                <p>👋 你好！我是你的金融小助手，我可以：</p>
                <ul>
                    <li>🔍 帮你溯源金融新闻</li>
                    <li>📊 分析市场趋势</li>
                    <li>💡 提供投资建议</li>
                    <li>🕸️ 展示因果关系图</li>
                </ul>
                <p>试试问我："今天A股行情如何？" 或 "分析一下美联储政策"</p>
            </div>
            ''', unsafe_allow_html=True)
        else:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(f'''
                    <div class="chat-message user-message">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                            <div style="background: #667eea; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px;">
                                👤
                            </div>
                            <strong>你</strong>
                        </div>
                        <div style="padding-left: 46px;">
                            {message["content"]}
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown(f'''
                    <div class="chat-message ai-message">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                            <div style="background: #ec4899; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px;">
                                🤖
                            </div>
                            <strong>小助手</strong>
                        </div>
                        <div style="padding-left: 46px;">
                            {message["content"]}
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                    
                    # 显示相关链接
                    if "urls" in message and message["urls"]:
                        st.markdown('''
                        <div style="margin: 15px 0 0 46px;">
                            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                                <span style="color: #10b981;">🔗</span>
                                <strong style="color: #5a67d8;">相关链接</strong>
                            </div>
                        ''', unsafe_allow_html=True)
                        
                        for url in message["urls"][:3]:
                            st.markdown(f'''
                            <div class="url-card">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <div style="color: #64748b; font-size: 0.9em; overflow: hidden; text-overflow: ellipsis;">
                                        {url[:50]}...
                                    </div>
                                    <a href="{url}" target="_blank" style="text-decoration: none;">
                                        <button style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; border: none; padding: 6px 12px; border-radius: 12px; cursor: pointer; font-size: 0.9em;">
                                            访问 🔗
                                        </button>
                                    </a>
                                </div>
                            </div>
                            ''', unsafe_allow_html=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
    
    # 输入区域
    st.markdown("---")
    
    # 查询示例（可爱的展示）
    st.markdown('<div style="margin-bottom: 1rem; color: #64748b;">💡 试试这些话题：</div>', unsafe_allow_html=True)
    
    example_cols = st.columns(4)
    examples = ["A股市场波动", "美联储政策", "科技股投资", "黄金价格"]
    for idx, (col, example) in enumerate(zip(example_cols, examples)):
        with col:
            if st.button(f"✨ {example}", key=f"example_{idx}", use_container_width=True):
                st.session_state.user_input = example
    
    # 输入框
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input(
            "📝 输入你想了解的话题...",
            placeholder="例如：今天股市行情如何？人民币汇率有什么变化？",
            key="user_input",
            label_visibility="collapsed"
        )
    with col2:
        send_button = st.button("发送 💌", type="primary", use_container_width=True)
    
    # 处理用户输入
    if send_button and user_input:
        # 添加用户消息到历史
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })
        
        # 显示加载状态（可爱的加载动画）
        with st.spinner("🔍 小助手正在努力分析中..."):
            # 调用后端API
            result = call_backend("trace-news", {"query": user_input})
            
            if "error" in result:
                # 错误处理（可爱的错误提示）
                error_message = f'''
                <div class="error-message">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 24px;">😢</span>
                        <div>
                            <strong>哎呀，出错了！</strong><br>
                            {result["error"]}
                        </div>
                    </div>
                </div>
                '''
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_message,
                    "urls": []
                })
            else:
                # 成功响应
                result_text = result.get('result', '')
                
                # 提取URLs
                url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
                urls = re.findall(url_pattern, result_text)
                
                # 简化AI回复（可爱的格式）
                if len(result_text) > 400:
                    ai_response = f'''
                    <div class="success-message">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                            <span style="font-size: 24px;">🎯</span>
                            <strong>分析完成！</strong>
                        </div>
                        {result_text[:400]}...
                        <br><br>
                        <span style="color: #667eea;">👇 查看下面的详细报告获取更多信息哦！</span>
                    </div>
                    '''
                else:
                    ai_response = f'''
                    <div class="success-message">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                            <span style="font-size: 24px;">✅</span>
                            <strong>分析完成！</strong>
                        </div>
                        {result_text}
                    </div>
                    '''
                
                # 添加AI回复到历史
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": ai_response,
                    "urls": urls[:5],
                    "full_result": result_text,
                    "raw_data": result
                })
                
                # 保存完整结果用于详细分析
                st.session_state.current_trace_result = result
                
                # 提取因果图数据
                st.session_state.causal_graph_data = extract_causal_data(result_text)
        
        # 重新运行以更新界面
        st.rerun()
    
    # 如果有当前溯源结果，显示详细分析
    if st.session_state.current_trace_result:
        st.markdown("---")
        
        # 可爱的小标题
        st.markdown('''
        <div style="text-align: center; margin: 2rem 0;">
            <div style="display: inline-flex; align-items: center; gap: 10px; background: linear-gradient(135deg, #667eea 0%, #ec4899 100%); padding: 12px 24px; border-radius: 20px; color: white; font-weight: bold;">
                <span>📊</span>
                <span>详细分析报告</span>
            </div>
        </div>
        ''', unsafe_allow_html=True)
        
        result = st.session_state.current_trace_result
        result_text = result.get('result', '')
        
        # 创建可爱的标签页
        tab1, tab2, tab3, tab4 = st.tabs(["📰 完整报告", "🔗 网页链接", "🕸️ 关系图谱", "📈 数据统计"])
        
        with tab1:
            # 显示完整报告（带可爱样式）
            st.markdown('''
            <div style="background: white; padding: 2rem; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                    <div class="decoration">📄</div>
                    <h3 style="color: #5a67d8; margin: 0;">完整分析报告</h3>
                </div>
            ''', unsafe_allow_html=True)
            
            st.markdown(result_text, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 下载报告按钮
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("💾 下载完整报告", use_container_width=True):
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"新闻溯源报告_{timestamp}.md"
                    st.download_button(
                        label="📥 点击下载",
                        data=result_text,
                        file_name=filename,
                        mime="text/markdown",
                        use_container_width=True
                    )
        
        with tab2:
            # 显示网页链接（可爱卡片）
            st.markdown('''
            <div style="background: white; padding: 2rem; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                    <div class="decoration">🌐</div>
                    <h3 style="color: #5a67d8; margin: 0;">相关新闻链接</h3>
                </div>
            ''', unsafe_allow_html=True)
            
            # 提取URLs
            url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
            urls = re.findall(url_pattern, result_text)
            
            if urls:
                unique_urls = list(set(urls))
                st.info(f"🎉 共找到 {len(unique_urls)} 个相关链接")
                
                for i, url in enumerate(unique_urls[:8], 1):
                    # 创建可爱卡片
                    col1, col2 = st.columns([5, 1])
                    with col1:
                        # 显示带序号和颜色的URL
                        st.markdown(f'''
                        <div style="display: flex; align-items: center; gap: 10px; padding: 12px; background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(236, 72, 153, 0.05) 100%); border-radius: 16px; margin: 8px 0;">
                            <div style="background: #667eea; color: white; width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold;">
                                {i}
                            </div>
                            <div style="color: #475569; font-size: 0.9em;">
                                {url[:60]}{'...' if len(url) > 60 else ''}
                            </div>
                        </div>
                        ''', unsafe_allow_html=True)
                    with col2:
                        # 确保URL有协议
                        if not url.startswith('http'):
                            full_url = 'http://' + url
                        else:
                            full_url = url
                        
                        st.markdown(
                            f'''
                            <a href="{full_url}" target="_blank" style="text-decoration: none;">
                                <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; padding: 10px 16px; border-radius: 12px; text-align: center; cursor: pointer; transition: all 0.3s ease;">
                                    🔗 访问
                                </div>
                            </a>
                            ''',
                            unsafe_allow_html=True
                        )
            else:
                st.info("🤷‍♀️ 未找到相关网页链接")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab3:
            # 显示因果分析图
            st.markdown('''
            <div style="background: white; padding: 2rem; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                    <div class="decoration">🕸️</div>
                    <h3 style="color: #5a67d8; margin: 0;">因果关系分析图</h3>
                </div>
            ''', unsafe_allow_html=True)
            
            if st.session_state.causal_graph_data:
                draw_causal_graph_matplotlib(st.session_state.causal_graph_data)
            else:
                # 可爱的等待提示
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.markdown('''
                    <div style="text-align: center; padding: 3rem;">
                        <div style="font-size: 48px; margin-bottom: 1rem;">
                            🎨
                        </div>
                        <p style="color: #64748b;">正在绘制可爱的关系图...</p>
                        <div style="display: flex; justify-content: center; gap: 5px; margin-top: 2rem;">
                            <span class="dot dot-1"></span>
                            <span class="dot dot-2"></span>
                            <span class="dot dot-3"></span>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # 尝试从结果中提取因果关系
                causal_data = extract_causal_data(result_text)
                if causal_data:
                    st.session_state.causal_graph_data = causal_data
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with tab4:
            # 显示数据统计（可爱卡片）
            st.markdown('''
            <div style="background: white; padding: 2rem; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                    <div class="decoration">📈</div>
                    <h3 style="color: #5a67d8; margin: 0;">溯源数据统计</h3>
                </div>
            ''', unsafe_allow_html=True)
            
            # 创建可爱的指标卡片
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f'''
                <div class="stMetric">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="background: #fbbf24; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            ⚡
                        </div>
                        <div>
                            <div style="color: #64748b; font-size: 0.9em;">执行状态</div>
                            <div style="font-size: 1.2em; font-weight: bold; color: #f59e0b;">{result.get('status', 'unknown')}</div>
                        </div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            with col2:
                st.markdown(f'''
                <div class="stMetric">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="background: #3b82f6; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            📝
                        </div>
                        <div>
                            <div style="color: #64748b; font-size: 0.9em;">执行步骤</div>
                            <div style="font-size: 1.2em; font-weight: bold; color: #3b82f6;">{result.get('steps_executed', 0)}</div>
                        </div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            with col3:
                st.markdown(f'''
                <div class="stMetric">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="background: #10b981; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            📰
                        </div>
                        <div>
                            <div style="color: #64748b; font-size: 0.9em;">新闻数量</div>
                            <div style="font-size: 1.2em; font-weight: bold; color: #10b981;">{result.get('raw_data_count', 0)}</div>
                        </div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            with col4:
                # 计算链接数量
                url_pattern = r'https?://[^\s<>"]+'
                urls = re.findall(url_pattern, result_text)
                link_count = len(urls)
                
                st.markdown(f'''
                <div class="stMetric">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <div style="background: #8b5cf6; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            🔗
                        </div>
                        <div>
                            <div style="color: #64748b; font-size: 0.9em;">链接数量</div>
                            <div style="font-size: 1.2em; font-weight: bold; color: #8b5cf6;">{link_count}</div>
                        </div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            # 时间线分析
            st.markdown('<h4 style="color: #5a67d8; margin: 2rem 0 1rem 0;">📅 新闻时间分布</h4>', unsafe_allow_html=True)
            
            # 尝试提取日期
            date_pattern = r'\d{4}[-/]\d{1,2}[-/]\d{1,2}'
            dates = re.findall(date_pattern, result_text)
            
            if dates:
                try:
                    date_counts = pd.Series(dates).value_counts().head(8)
                    
                    # 创建可爱的柱状图
                    fig, ax = plt.subplots(figsize=(10, 5))
                    
                    # 设置可爱的样式
                    colors = plt.cm.PuRd(np.linspace(0.4, 0.8, len(date_counts)))
                    
                    bars = ax.bar(date_counts.index, date_counts.values, color=colors, edgecolor='white', linewidth=2)
                    
                    # 添加数值标签
                    for bar in bars:
                        height = bar.get_height()
                        ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                               f'{int(height)}', ha='center', va='bottom',
                               fontweight='bold', color='#5a67d8')
                    
                    ax.set_title('📊 新闻日期分布图', fontsize=14, fontweight='bold', color='#5a67d8', pad=20)
                    ax.set_xlabel('日期', fontsize=12, color='#64748b')
                    ax.set_ylabel('出现次数', fontsize=12, color='#64748b')
                    
                    # 美化网格和边框
                    ax.grid(axis='y', alpha=0.3, linestyle='--')
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    
                    plt.xticks(rotation=45, ha='right')
                    plt.tight_layout()
                    
                    st.pyplot(fig)
                except Exception as e:
                    st.info(f"📅 发现 {len(dates)} 个日期引用")
            
            # 关键词分析
            st.markdown('<h4 style="color: #5a67d8; margin: 2rem 0 1rem 0;">🔑 热门关键词</h4>', unsafe_allow_html=True)
            
            # 提取常见金融关键词
            keywords = ['加息', '降息', '通胀', 'GDP', '股市', '汇率', '政策', '经济', '投资', '风险']
            keyword_counts = {}
            
            for keyword in keywords:
                count = result_text.count(keyword)
                if count > 0:
                    keyword_counts[keyword] = count
            
            if keyword_counts:
                # 创建关键词云数据
                keywords_df = pd.DataFrame({
                    '关键词': list(keyword_counts.keys()),
                    '出现次数': list(keyword_counts.values())
                }).sort_values('出现次数', ascending=False)
                
                # 显示为可爱的表格
                st.dataframe(
                    keywords_df.style
                    .background_gradient(cmap='PuRd', subset=['出现次数'])
                    .set_properties(**{
                        'border-radius': '10px',
                        'border': '2px solid #e2e8f0',
                        'padding': '12px'
                    }),
                    use_container_width=True
                )
                
                # 关键词气泡图
                fig, ax = plt.subplots(figsize=(10, 6))
                
                # 创建气泡图
                sizes = keywords_df['出现次数'] * 100
                colors = plt.cm.RdPu(np.linspace(0.4, 0.8, len(keywords_df)))
                
                scatter = ax.scatter(range(len(keywords_df)), keywords_df['出现次数'], 
                                   s=sizes, c=colors, alpha=0.7, edgecolors='white', linewidth=2)
                
                # 添加标签
                for i, (keyword, count) in enumerate(zip(keywords_df['关键词'], keywords_df['出现次数'])):
                    ax.text(i, count + 0.1, keyword, ha='center', va='bottom',
                           fontweight='bold', fontsize=10, color='#5a67d8')
                
                ax.set_title('💭 关键词出现频率气泡图', fontsize=14, fontweight='bold', color='#5a67d8', pad=20)
                ax.set_xlabel('关键词索引', fontsize=12, color='#64748b')
                ax.set_ylabel('出现次数', fontsize=12, color='#64748b')
                
                # 隐藏x轴刻度
                ax.set_xticks([])
                
                # 美化网格
                ax.grid(alpha=0.2, linestyle='--')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                
                plt.tight_layout()
                st.pyplot(fig)
            else:
                st.info("🔍 未检测到特定关键词")
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# 其他模块的函数保持不变，只需添加类似的可爱样式...
# ===================== 金融数据分析模块 =====================
def module_finance_analysis():
    """模块2：金融数据分析 - 可爱版"""
    st.markdown('<div class="module-card">', unsafe_allow_html=True)
    
    # 可爱标题
    st.markdown('''
    <div class="module-title">
        <span style="animation: bounce 2s infinite;">📈</span> 金融数据分析
    </div>
    ''', unsafe_allow_html=True)
    
    # 创建可爱的输入区域
    col1, col2 = st.columns(2)
    with col1:
        stock_code = st.text_input("🆔 输入股票代码", placeholder="如：600519（贵州茅台）", key="stock_code_input")
    with col2:
        time_range = st.selectbox("⏰ 选择时间范围", ["近7天", "近30天", "近90天", "近1年"], key="time_range_select")
    
    period_map = {"近7天":7, "近30天":30, "近90天":90, "近1年":365}
    data_period = period_map[time_range]
    
    # 可爱的分析按钮
    if st.button("✨ 生成分析报告", key="analyze_stock", use_container_width=True):
        if stock_code:
            with st.spinner(f"🔮 正在分析 {stock_code} 的数据..."):
                # 生成模拟数据
                dates = pd.date_range(start=pd.Timestamp.now()-pd.Timedelta(days=data_period), periods=data_period)
                close_prices = np.random.uniform(100, 150, data_period)
                pct_changes = np.random.uniform(-2, 3, data_period)
                data = pd.DataFrame({
                    "日期": dates,
                    "收盘价": close_prices,
                    "涨跌幅": pct_changes
                })
                
                # 显示可爱的图表
                st.markdown(f'''
                <div style="text-align: center; margin: 2rem 0;">
                    <div style="display: inline-flex; align-items: center; gap: 10px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 12px 24px; border-radius: 20px; color: white; font-weight: bold;">
                        <span>📊</span>
                        <span>{stock_code} {time_range}走势</span>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
                
                # 绘制可爱的图表
                fig, ax = plt.subplots(figsize=(12, 5))
                
                # 使用渐变色彩
                ax.plot(dates, close_prices, color="#667eea", linewidth=3, marker="o", 
                       markersize=6, markerfacecolor="white", markeredgewidth=2)
                
                # 填充区域
                ax.fill_between(dates, close_prices, close_prices.min(), 
                              alpha=0.2, color="#667eea")
                
                ax.set_title(f"📈 {stock_code} 收盘价走势图", 
                           fontsize=16, fontweight="bold", color="#5a67d8", pad=20)
                ax.set_xlabel("📅 日期", fontsize=12, color="#64748b")
                ax.set_ylabel("💰 收盘价（元）", fontsize=12, color="#64748b")
                
                # 美化网格
                ax.grid(True, alpha=0.3, linestyle='--')
                
                # 美化边框
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                
                plt.xticks(rotation=45)
                plt.tight_layout()
                st.pyplot(fig)
                
                # 可爱的关键指标卡片
                st.markdown('<h3 style="color: #5a67d8; margin: 2rem 0 1rem 0;">🎯 关键指标</h3>', unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f'''
                    <div class="stMetric">
                        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                            <div style="background: #3b82f6; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                                📊
                            </div>
                            <div>
                                <div style="color: #64748b; font-size: 0.9em;">平均收盘价</div>
                                <div style="font-size: 1.2em; font-weight: bold; color: #3b82f6;">¥{np.mean(close_prices):.2f}</div>
                            </div>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f'''
                    <div class="stMetric">
                        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                            <div style="background: #10b981; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                                📈
                            </div>
                            <div>
                                <div style="color: #64748b; font-size: 0.9em;">最大涨幅</div>
                                <div style="font-size: 1.2em; font-weight: bold; color: #10b981;">{np.max(pct_changes):.2f}%</div>
                            </div>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f'''
                    <div class="stMetric">
                        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                            <div style="background: #ef4444; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                                📉
                            </div>
                            <div>
                                <div style="color: #64748b; font-size: 0.9em;">最小跌幅</div>
                                <div style="font-size: 1.2em; font-weight: bold; color: #ef4444;">{np.min(pct_changes):.2f}%</div>
                            </div>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # 数据表格
                st.markdown('<h3 style="color: #5a67d8; margin: 2rem 0 1rem 0;">📋 详细数据</h3>', unsafe_allow_html=True)
                
                st.dataframe(data.style.format({
                    '收盘价': '¥{:.2f}',
                    '涨跌幅': '{:.2f}%'
                }).applymap(lambda x: 'background-color: #d1fae5' if x>0 else 'background-color: #fee2e2', 
                          subset=['涨跌幅']),
                 use_container_width=True)
                
                # 分析结论
                trend = "上行 📈" if close_prices[-1] > close_prices[0] else "下行 📉" if close_prices[-1] < close_prices[0] else "震荡 ⚖️"
                advice = "建议短期持有 💎" if trend=="上行 📈" else "建议观望 👀" if trend=="震荡 ⚖️" else "建议减仓 🛡️"
                
                st.markdown(f'''
                <div style="background: linear-gradient(135deg, #f0f9ff 0%, #fce7f3 100%); padding: 1.5rem; border-radius: 20px; border-left: 6px solid #667eea; margin-top: 2rem;">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                        <div style="background: #667eea; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px;">
                            💡
                        </div>
                        <h4 style="color: #5a67d8; margin: 0;">分析结论</h4>
                    </div>
                    <p>该股票{time_range}整体呈<strong>{trend}</strong>趋势，波动幅度{np.std(pct_changes):.2f}%。</p>
                    <p><strong>{advice}</strong></p>
                </div>
                ''', unsafe_allow_html=True)
        else:
            st.markdown('''
            <div class="error-message">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span style="font-size: 24px;">⚠️</span>
                    <div>
                        <strong>请输入股票代码</strong><br>
                        请输入有效的股票代码进行分析
                    </div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ===================== 策略回测模块 =====================
def module_strategy_backtest():
    """模块3：策略回测 - 可爱版"""
    st.markdown('<div class="module-card">', unsafe_allow_html=True)
    
    # 可爱标题
    st.markdown('''
    <div class="module-title">
        <span style="animation: bounce 2s infinite;">📊</span> 策略回测
    </div>
    ''', unsafe_allow_html=True)
    
    # 创建可爱的输入表单
    col1, col2 = st.columns(2)
    with col1:
        strategy = st.selectbox("🎯 选择策略", ["均线交叉策略", "MACD金叉策略", "RSI超买超卖策略"], key="strategy_select")
        stock = st.text_input("📈 回测股票", placeholder="如：000001（平安银行）", key="backtest_stock")
    
    with col2:
        start_date = st.date_input("📅 回测开始日期", value=pd.to_datetime("2025-01-01"), key="start_date_input")
        end_date = st.date_input("📅 回测结束日期", value=pd.to_datetime("2025-12-01"), key="end_date_input")
    
    # 可爱的回测按钮
    if st.button("🚀 开始回测", key="start_backtest", use_container_width=True):
        if stock:
            with st.spinner(f"🔮 正在回测 {strategy}..."):
                # 生成模拟结果
                profit = float(np.round(np.random.uniform(10, 30), 2))
                max_drawdown = float(np.round(np.random.uniform(5, 15), 2))
                sharpe = float(np.round(np.random.uniform(1.2, 2.5), 2))
                win_rate = np.random.randint(60, 80)
                
                # 显示可爱的结果卡片
                st.markdown(f'''
                <div style="text-align: center; margin: 2rem 0;">
                    <div style="display: inline-flex; align-items: center; gap: 10px; background: linear-gradient(135deg, #667eea 0%, #ec4899 100%); padding: 12px 24px; border-radius: 20px; color: white; font-weight: bold;">
                        <span>🏆</span>
                        <span>{strategy} 回测结果</span>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
                
                # 创建指标卡片网格
                col1, col2, col3, col4 = st.columns(4)
                
                metrics_data = [
                    ("回测收益率", f"{profit}%", "#10b981", "💰"),
                    ("最大回撤", f"{max_drawdown}%", "#ef4444", "🛡️"),
                    ("胜率", f"{win_rate}%", "#3b82f6", "🎯"),
                    ("夏普比率", f"{sharpe}", "#f59e0b", "⭐")
                ]
                
                for col, (title, value, color, icon) in zip([col1, col2, col3, col4], metrics_data):
                    with col:
                        st.markdown(f'''
                        <div class="stMetric">
                            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                                <div style="background: {color}; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                                    {icon}
                                </div>
                                <div>
                                    <div style="color: #64748b; font-size: 0.9em;">{title}</div>
                                    <div style="font-size: 1.2em; font-weight: bold; color: {color};">{value}</div>
                                </div>
                            </div>
                        </div>
                        ''', unsafe_allow_html=True)
                
                # 策略分析结论
                conclusion = f'''
                <div style="background: linear-gradient(135deg, #f0f9ff 0%, #fce7f3 100%); padding: 1.5rem; border-radius: 20px; border-left: 6px solid #10b981; margin: 2rem 0;">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                        <div style="background: #10b981; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px;">
                            📋
                        </div>
                        <h4 style="color: #5a67d8; margin: 0;">回测结论</h4>
                    </div>
                    <p>该策略在回测周期内表现<strong>{"优秀" if profit > 20 else "良好"}</strong>，收益率跑赢大盘，最大回撤可控，夏普比率大于1.0，具备投资参考价值。</p>
                    <p><strong>💡 建议：</strong> {"可考虑实盘测试" if profit > 20 else "建议结合其他指标使用"}</p>
                </div>
                '''
                st.markdown(conclusion, unsafe_allow_html=True)
                
                # 收益曲线图
                st.markdown('<h3 style="color: #5a67d8; margin: 2rem 0 1rem 0;">📈 策略收益曲线</h3>', unsafe_allow_html=True)
                
                days = 100
                x = pd.date_range(start=start_date, periods=days, freq='D')
                cumulative_returns = np.cumsum(np.random.normal(0.001, 0.02, days))
                
                fig, ax = plt.subplots(figsize=(12, 5))
                
                # 使用渐变色彩
                ax.plot(x, cumulative_returns * 100, color="#667eea", linewidth=3)
                
                # 填充区域
                ax.fill_between(x, cumulative_returns * 100, 0, alpha=0.2, color="#667eea")
                
                # 添加水平线
                ax.axhline(y=0, color='#64748b', linestyle='--', alpha=0.5)
                
                # 标记最高点和最低点
                max_idx = np.argmax(cumulative_returns)
                min_idx = np.argmin(cumulative_returns)
                
                ax.plot(x[max_idx], cumulative_returns[max_idx] * 100, 'o', 
                       markersize=10, color="#10b981", label=f'最高点: {cumulative_returns[max_idx]*100:.1f}%')
                ax.plot(x[min_idx], cumulative_returns[min_idx] * 100, 'o', 
                       markersize=10, color="#ef4444", label=f'最低点: {cumulative_returns[min_idx]*100:.1f}%')
                
                ax.set_title("🎢 策略累计收益率走势", fontsize=16, fontweight="bold", color="#5a67d8", pad=20)
                ax.set_xlabel("📅 日期", fontsize=12, color="#64748b")
                ax.set_ylabel("📊 累计收益率 (%)", fontsize=12, color="#64748b")
                
                # 美化网格
                ax.grid(True, alpha=0.3, linestyle='--')
                
                # 美化边框
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                
                # 添加图例
                ax.legend(loc='upper left', frameon=True, facecolor='white', framealpha=0.9)
                
                plt.xticks(rotation=45)
                plt.tight_layout()
                st.pyplot(fig)
        else:
            st.markdown('''
            <div class="error-message">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span style="font-size: 24px;">⚠️</span>
                    <div>
                        <strong>请输入股票代码</strong><br>
                        请输入有效的股票代码进行回测
                    </div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ===================== 策略机器学习模块 =====================
def module_strategy_ml():
    """模块4：策略机器学习 - 可爱版"""
    st.markdown('<div class="module-card">', unsafe_allow_html=True)
    
    # 可爱标题
    st.markdown('''
    <div class="module-title">
        <span style="animation: bounce 2s infinite;">🤖</span> 策略机器学习
    </div>
    ''', unsafe_allow_html=True)
    
    # 创建可爱的输入区域
    col1, col2 = st.columns(2)
    with col1:
        feature = st.multiselect("🎯 选择特征", 
                               ["收盘价", "成交量", "MACD", "RSI", "均线", "布林带", "KDJ"], 
                               default=["收盘价", "成交量"],
                               key="feature_select")
    with col2:
        model = st.selectbox("🧠 选择模型", 
                           ["随机森林", "逻辑回归", "支持向量机", "XGBoost", "神经网络"],
                           key="model_select")
    
    # 可爱的训练按钮
    if st.button("🚀 训练模型并预测", key="train_model", use_container_width=True):
        with st.spinner("🔮 正在训练模型..."):
            # 模拟数据
            X = np.random.rand(100, len(feature))
            y = np.random.randint(0, 2, 100)
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
            
            # 选择模型
            if model == "随机森林":
                clf = RandomForestClassifier(n_estimators=100, random_state=42)
            elif model == "逻辑回归":
                from sklearn.linear_model import LogisticRegression
                clf = LogisticRegression(random_state=42)
            elif model == "支持向量机":
                from sklearn.svm import SVC
                clf = SVC(random_state=42)
            elif model == "XGBoost":
                from xgboost import XGBClassifier
                clf = XGBClassifier(random_state=42)
            else:
                from sklearn.neural_network import MLPClassifier
                clf = MLPClassifier(random_state=42, max_iter=1000)
            
            clf.fit(X_train, y_train)
            y_pred = clf.predict(X_test)
            
            acc = float(np.round(accuracy_score(y_test, y_pred), 2))
            
            # 显示模型结果
            st.markdown(f'''
            <div style="text-align: center; margin: 2rem 0;">
                <div style="display: inline-flex; align-items: center; gap: 10px; background: linear-gradient(135deg, #667eea 0%, #ec4899 100%); padding: 12px 24px; border-radius: 20px; color: white; font-weight: bold;">
                    <span>🏆</span>
                    <span>{model} 模型结果</span>
                </div>
            </div>
            ''', unsafe_allow_html=True)
            
            # 准确率卡片
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown(f'''
                <div class="stMetric">
                    <div style="text-align: center; padding: 1.5rem;">
                        <div style="font-size: 48px; margin-bottom: 1rem;">
                            {'🎯' if acc > 0.8 else '✨' if acc > 0.7 else '📊'}
                        </div>
                        <div style="font-size: 2.5em; font-weight: bold; color: #10b981;">
                            {acc*100:.1f}%
                        </div>
                        <div style="color: #64748b; margin-top: 0.5rem;">
                            模型准确率
                        </div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            if model == "随机森林":
                # 特征重要性图表
                st.markdown('<h3 style="color: #5a67d8; margin: 2rem 0 1rem 0;">📊 特征重要性</h3>', unsafe_allow_html=True)
                
                feature_importance = pd.DataFrame({
                    "特征": feature,
                    "重要性": clf.feature_importances_
                }).sort_values(by="重要性", ascending=False)
                
                # 创建可爱的水平条形图
                fig, ax = plt.subplots(figsize=(10, 6))
                
                colors = plt.cm.PuRd(np.linspace(0.4, 0.8, len(feature_importance)))
                
                bars = ax.barh(feature_importance["特征"], feature_importance["重要性"], 
                             color=colors, edgecolor='white', linewidth=2)
                
                # 添加数值标签
                for bar in bars:
                    width = bar.get_width()
                    ax.text(width + 0.01, bar.get_y() + bar.get_height()/2., 
                           f'{width:.3f}', ha='left', va='center',
                           fontweight='bold', color='#5a67d8')
                
                ax.set_title("🎯 特征重要性排序", fontsize=16, fontweight='bold', color='#5a67d8', pad=20)
                ax.set_xlabel("重要性", fontsize=12, color='#64748b')
                
                # 美化网格和边框
                ax.grid(axis='x', alpha=0.3, linestyle='--')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                
                plt.tight_layout()
                st.pyplot(fig)
            
            # 模型评估
            st.markdown('<h3 style="color: #5a67d8; margin: 2rem 0 1rem 0;">📈 模型评估</h3>', unsafe_allow_html=True)
            
            cm = confusion_matrix(y_test, y_pred)
            cm_df = pd.DataFrame(cm, index=['实际跌', '实际涨'], columns=['预测跌', '预测涨'])
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<h4 style="color: #5a67d8;">📋 混淆矩阵</h4>', unsafe_allow_html=True)
                st.dataframe(cm_df.style.background_gradient(cmap='Blues'), 
                           use_container_width=True)
            
            with col2:
                st.markdown('<h4 style="color: #5a67d8;">📝 分类报告</h4>', unsafe_allow_html=True)
                report = classification_report(y_test, y_pred, output_dict=True)
                report_df = pd.DataFrame(report).transpose()
                st.dataframe(report_df.style.format("{:.2f}").background_gradient(cmap='Greens'), 
                           use_container_width=True)
            
            # 预测结论
            conclusion = f'''
            <div style="background: linear-gradient(135deg, #f0f9ff 0%, #fce7f3 100%); padding: 1.5rem; border-radius: 20px; border-left: 6px solid #667eea; margin: 2rem 0;">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                    <div style="background: #667eea; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px;">
                        💡
                    </div>
                    <h4 style="color: #5a67d8; margin: 0;">预测结论</h4>
                </div>
                <p>模型对未来1天的涨跌预测准确率为<strong>{acc*100:.1f}%</strong>。</p>
                <p>{"🎯 准确率较高，建议用于实盘参考" if acc > 0.75 else 
                   "📊 准确率一般，建议结合其他指标使用" if acc > 0.6 else 
                   "⚠️ 准确率较低，建议优化特征或模型"}</p>
            </div>
            '''
            st.markdown(conclusion, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def extract_causal_data(text: str) -> dict:
    """从文本中提取因果关系数据（保持原样）"""
    causal_data = {
        "nodes": [],
        "links": []
    }
    
    # 提取事件（标题、日期等）
    title_pattern = r'【([^】]+)】|"([^"]+)"|《([^》]+)》'
    titles = []
    for match in re.finditer(title_pattern, text):
        for group in match.groups():
            if group:
                titles.append(group)
                break
    
    for i, title in enumerate(titles[:10]):
        causal_data["nodes"].append({
            "id": f"node_{i}",
            "name": title[:30],
            "type": "event"
        })
    
    # 创建一些示例链接
    if len(causal_data["nodes"]) > 1:
        for i in range(len(causal_data["nodes"]) - 1):
            causal_data["links"].append({
                "source": causal_data["nodes"][i]["id"],
                "target": causal_data["nodes"][i + 1]["id"],
                "value": 1
            })
    
    return causal_data

# ===================== 主页面 =====================
def main():
    if "backend_port" not in st.session_state:
        st.session_state.backend_port = "8001"
    if "backend_host" not in st.session_state:
        st.session_state.backend_host = "localhost"
    
    # 可爱的主标题
    st.markdown('''
    <div class="main-title">
        <span style="font-size: 0.8em; color: #ec4899;">💰</span>
        金融小助手
        <span style="font-size: 0.8em; color: #667eea;">✨</span>
    </div>
    ''', unsafe_allow_html=True)
    
    # 可爱的副标题
    st.markdown('<div style="text-align: center; color: #64748b; margin-bottom: 3rem; font-size: 1.1em;">🎀 你的智能金融分析伙伴 🎀</div>', unsafe_allow_html=True)
    
    with st.sidebar:
        # 可爱的侧边栏标题
        st.markdown('''
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">
                🎪
            </div>
            <h2 style="color: #5a67d8; margin: 0;">功能导航</h2>
        </div>
        ''', unsafe_allow_html=True)
        
        # 可爱的单选按钮
        selected_module = st.radio(
            "选择功能模块",
            ["🤖 AI新闻溯源", "📈 金融数据分析", "📊 策略回测", "🧠 策略机器学习"],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # 系统状态（可爱版）
        st.markdown('<h3 style="color: #5a67d8;">⚙️ 系统状态</h3>', unsafe_allow_html=True)
        
        # 检查后端连接状态
        status_col1, status_col2 = st.columns([1, 3])
        with status_col1:
            st.markdown('<div style="text-align: center; font-size: 2rem;">🔌</div>', unsafe_allow_html=True)
        with status_col2:
            try:
                backend_url = f"http://{st.session_state.backend_host}:{st.session_state.backend_port}/api/health"
                response = requests.get(backend_url, timeout=2)
                if response.status_code == 200:
                    data = response.json()
                    st.markdown('<div class="success-message" style="padding: 0.5rem; margin: 0;">✅ 服务正常</div>', unsafe_allow_html=True)
                    if 'model' in data:
                        st.caption(f"模型: {data.get('model', 'unknown')}")
                else:
                    st.markdown('<div class="error-message" style="padding: 0.5rem; margin: 0;">❌ 服务异常</div>', unsafe_allow_html=True)
            except:
                st.markdown('<div class="error-message" style="padding: 0.5rem; margin: 0;">❌ 未连接</div>', unsafe_allow_html=True)
        
        st.divider()
        
        # 关于信息（可爱版）
        st.markdown('<h3 style="color: #5a67d8;">📚 关于</h3>', unsafe_allow_html=True)
        
        about_info = '''
        <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(236, 72, 153, 0.05) 100%); padding: 1rem; border-radius: 16px;">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <span style="color: #667eea;">🤖</span>
                <strong style="color: #5a67d8;">AI新闻溯源</strong>
            </div>
            <ul style="margin: 0; padding-left: 1.2rem; color: #64748b; font-size: 0.9em;">
                <li>对话式AI助手</li>
                <li>实时新闻收集</li>
                <li>因果关系分析</li>
            </ul>
            
            <div style="display: flex; align-items: center; gap: 8px; margin: 15px 0 10px 0;">
                <span style="color: #10b981;">📈</span>
                <strong style="color: #5a67d8;">金融数据分析</strong>
            </div>
            <ul style="margin: 0; padding-left: 1.2rem; color: #64748b; font-size: 0.9em;">
                <li>股票数据可视化</li>
                <li>技术指标分析</li>
                <li>趋势预测</li>
            </ul>
            
            <div style="display: flex; align-items: center; gap: 8px; margin: 15px 0 10px 0;">
                <span style="color: #f59e0b;">📊</span>
                <strong style="color: #5a67d8;">策略回测</strong>
            </div>
            <ul style="margin: 0; padding-left: 1.2rem; color: #64748b; font-size: 0.9em;">
                <li>投资策略测试</li>
                <li>风险收益分析</li>
                <li>历史数据回测</li>
            </ul>
            
            <div style="display: flex; align-items: center; gap: 8px; margin: 15px 0 10px 0;">
                <span style="color: #ec4899;">🧠</span>
                <strong style="color: #5a67d8;">策略机器学习</strong>
            </div>
            <ul style="margin: 0; padding-left: 1.2rem; color: #64748b; font-size: 0.9em;">
                <li>预测模型训练</li>
                <li>特征重要性分析</li>
                <li>模型评估</li>
            </ul>
        </div>
        '''
        st.markdown(about_info, unsafe_allow_html=True)
        
        st.divider()
        
        # 快捷查询（可爱版）
        st.markdown('<h3 style="color: #5a67d8;">💡 快捷查询</h3>', unsafe_allow_html=True)
        
        quick_queries = [
            ("A股市场", "📈"),
            ("美联储", "🏦"),
            ("科技股", "💻"),
            ("黄金", "💰")
        ]
        
        cols = st.columns(2)
        for idx, (query, icon) in enumerate(quick_queries):
            with cols[idx % 2]:
                if st.button(f"{icon} {query}", key=f"quick_{query}", use_container_width=True):
                    st.session_state.chat_history = []
                    st.session_state.current_trace_result = None
                    st.session_state.causal_graph_data = None
                    
                    # 模拟用户输入
                    user_input = query
                    st.session_state.chat_history.append({
                        "role": "user",
                        "content": user_input,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    # 调用后端
                    with st.spinner(f"查询中: {query}..."):
                        result = call_backend("trace-news", {"query": user_input})
                        
                        if "error" not in result:
                            result_text = result.get('result', '')
                            url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
                            urls = re.findall(url_pattern, result_text)
                            
                            if len(result_text) > 500:
                                ai_response = result_text[:500] + "...\n\n📊 查看更多详细信息请查看下面的分析报告。"
                            else:
                                ai_response = result_text
                            
                            st.session_state.chat_history.append({
                                "role": "assistant",
                                "content": ai_response,
                                "urls": urls[:5],
                                "full_result": result_text,
                                "raw_data": result
                            })
                            
                            st.session_state.current_trace_result = result
                            st.session_state.causal_graph_data = extract_causal_data(result_text)
                    
                    st.rerun()
    
    # 根据选择的模块路由
    module_mapping = {
        "🤖 AI新闻溯源": module_news_trace,
        "📈 金融数据分析": module_finance_analysis,
        "📊 策略回测": module_strategy_backtest,
        "🧠 策略机器学习": module_strategy_ml
    }
    
    if selected_module in module_mapping:
        module_mapping[selected_module]()
    else:
        module_news_trace()
    
    # 可爱的页脚
    st.markdown("""
        ---
        <div style="text-align: center; padding: 2rem 0;">
            <div style="display: flex; justify-content: center; gap: 10px; margin-bottom: 0.5rem;">
                <span style="color: #667eea;">✨</span>
                <span style="color: #ec4899;">💝</span>
                <span style="color: #10b981;">🎀</span>
                <span style="color: #f59e0b;">🌟</span>
                <span style="color: #8b5cf6;">🎨</span>
            </div>
            <div style="color: #94a3b8; font-size: 0.9em;">
                金融小助手 v1.0 • 基于mira库和火山引擎ARK大模型 • 可爱升级版
            </div>
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()