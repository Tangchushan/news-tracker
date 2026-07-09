#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import os

def init_database():
    """初始化新闻数据库"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(os.path.dirname(current_dir), 'news.db')
    
    print(f"初始化数据库: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 创建新闻表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS news (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT,
        source TEXT,
        publish_date TEXT,
        url TEXT UNIQUE,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 插入示例数据
    sample_data = [
        ("A股市场近期出现波动，投资者情绪谨慎", 
         "受国际形势和宏观经济数据影响，A股市场本周出现大幅波动。分析师认为，市场情绪较为脆弱，投资者应保持谨慎。",
         "财经新闻", "2024-01-15", "https://example.com/news/1"),
        
        ("政策利好频出，A股市场有望企稳回升", 
         "近期多项稳增长政策陆续出台，包括降准、减税等措施，预计将有助于A股市场企稳。投资者可关注政策受益板块。",
         "证券时报", "2024-01-14", "https://example.com/news/2"),
        
        ("外资持续流入，A股配置价值凸显", 
         "尽管市场短期波动，但外资通过沪深港通持续净流入，显示国际资本看好A股长期配置价值。",
         "金融时报", "2024-01-13", "https://example.com/news/3")
    ]
    
    cursor.executemany("""
    INSERT OR IGNORE INTO news (title, content, source, publish_date, url)
    VALUES (?, ?, ?, ?, ?)
    """, sample_data)
    
    conn.commit()
    
    # 检查数据
    cursor.execute("SELECT COUNT(*) FROM news")
    count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"数据库初始化完成，共有 {count} 条新闻数据")
    print("示例数据:")
    for title, _, source, date, _ in sample_data:
        print(f"  - {title} ({source}, {date})")

if __name__ == "__main__":
    init_database()