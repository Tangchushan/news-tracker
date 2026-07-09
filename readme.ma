# 新闻追踪工具 News Tracker

[![Python 版本](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![开源许可](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## 📖 项目介绍
新闻追踪工具是一款基于Python开发的应用，能够监控、采集并分析来自各类渠道的新闻资讯。用户可以自定义需要追踪的关键词、资讯分类或者新闻来源，支持实时更新资讯，也能够设置定时周期进行资讯同步。

## ✨ 功能特性
- **多数据源适配**：可以从RSS订阅源、开放API接口、网页爬虫这三类渠道汇总新闻
- **关键词过滤**：针对指定话题、关键词开展定向资讯追踪
- **数据持久化存储**：新闻数据可存入SQLite、PostgreSQL数据库，也可以保存到本地文件
- **消息通知系统（可选）**：支持邮件、Telegram机器人、控制台输出多种告警方式
- **高度可配置**：通过配置文件就能够便捷修改资讯来源以及各项运行参数

## 🚀 安装部署
### 前置环境要求
- Python 3.8 以及更高版本
- pip（Python官方包管理工具）

### 安装步骤
1. 克隆代码仓库：
```bash
git clone https://github.com/Tangchushan/news-tracker.git
cd news-tracker
