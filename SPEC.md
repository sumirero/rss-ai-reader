# RSS AI Reader — 功能规格说明书

## 1. 概念与愿景

一个本地运行的 RSS 阅读助手，不只是简单聚合，而是主动帮你筛选和消化内容。新文章以标题卡片推送到 Discord；当你点击 reaction（📖）时才触发 AI 详细总结，避免无意义的 AI 调用和额度浪费。

目标：让信息流可控、让知识真正被消化、让 AI 在该出手时才出手。

## 2. 设计原则

- **延迟满足**：AI 不主动总结，等用户明确表达兴趣后再动手
- **零噪音**：抓取阶段不做任何 AI 处理，只解析结构和原始文本
- **本地优先**：SQLite + Python，跑在你的 Mac mini 上
- **可调试**：所有状态可查、所有请求可追溯

## 3. 系统架构

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   RSS 源    │────▶│  调度器      │────▶│  SQLite     │
│  (用户添加)  │     │  APScheduler │     │  articles   │
└─────────────┘     └──────────────┘     └─────────────┘
                           │                    │
                           ▼                    ▼
                    ┌──────────────┐     ┌─────────────┐
                    │  抓取服务    │     │  WebUI      │
                    │  feedparser  │     │  React      │
                    │  newspaper3k │     │  (管理界面)  │
                    └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │ Discord     │
                    │ Webhook     │
                    │ (标题卡片)   │
                    └──────────────┘
                           │
                           ▼ (用户 reaction 📖)
                    ┌──────────────┐
                    │  AI 总结     │
                    │  MiniMax API │
                    │  (详细卡片)   │
                    └──────────────┘
```

## 4. 数据模型

### Feed（订阅源）
```python
id: int (PK)
title: str          # 源名称
url: str             # RSS URL
description: str    # 可选描述
fetch_interval: int # 抓取间隔（分钟），默认 60
enabled: bool        # 是否启用
created_at: datetime
updated_at: datetime
```

### Article（文章）
```python
id: int (PK)
feed_id: int (FK)
title: str
url: str
author: str (nullable)
published_at: datetime (nullable)
content: Text        # 原始 HTML 或提取正文
summary_level: str   # "title_only" | "brief" | "detailed"
needs_summarize: bool # 是否需要 AI 总结
summarized_at: datetime (nullable)
created_at: datetime
```

### Summary（AI 总结结果）
```python
id: int (PK)
article_id: int (FK)
summary_text: Text   # AI 生成的摘要
key_points: Text     # JSON 格式的关键要点
model: str           # 使用的模型
tokens_used: int     # 消耗的 token 数
created_at: datetime
```

### DiscordCard（Discord 消息记录）
```python
id: int (PK)
article_id: int (FK)
message_id: str      # Discord 消息 ID
reaction_triggered: bool # 用户是否触发了详细总结
created_at: datetime
updated_at: datetime
```

## 5. API 设计

### Feeds（订阅管理）

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/feeds | 列出所有订阅源 |
| POST | /api/feeds | 添加新订阅源 |
| GET | /api/feeds/{id} | 获取单个订阅源 |
| PUT | /api/feeds/{id} | 更新订阅源设置 |
| DELETE | /api/feeds/{id} | 删除订阅源 |
| POST | /api/feeds/import-opml | 导入 OPML 文件 |

### Articles（文章）

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/articles | 列出文章（支持分页、过滤） |
| GET | /api/articles/{id} | 获取文章详情（含总结） |
| POST | /api/articles/{id}/summarize | 手动触发 AI 总结 |
| GET | /api/articles/{id}/content | 获取原始正文内容 |

### Stats（统计）

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/stats | 总体统计：源数、文章数、总结数 |

### WebUI 静态文件
- `GET /` → React 构建产物
- `GET /static/*` → 静态资源

## 6. Discord 集成

### 初始卡片（标题级）
```
┌─────────────────────────────────────────┐
│ 📰 [文章标题]                           │
│ 🌐 来源: [Feed Title]                   │
│ ⏰ [时间]                               │
│ 📖 React to get AI summary              │
│ [原文链接]                              │
└─────────────────────────────────────────┘
```

### 详细总结卡片（reaction 后）
```
┌─────────────────────────────────────────┐
│ 📰 [文章标题]                           │
│ 🌐 来源: [Feed Title]                   │
│ ⏰ [时间]                               │
│                                         │
│ 📝 摘要:                                │
│ [AI 生成的简短总结 - 2-3句话]           │
│                                         │
│ 🔑 关键要点:                            │
│ • [要点1]                               │
│ • [要点2]                               │
│ • [要点3]                               │
│                                         │
│ [原文链接]                              │
└─────────────────────────────────────────┘
```

### Webhook 配置
- 在 WebUI 中设置 Webhook URL
- 测试按钮发送测试卡片
- 支持自定义 emoji 替换 📖

## 7. WebUI 设计

### 页面结构

**1. 仪表盘（Dashboard）**
- 统计卡片：订阅源数量、本周新文章、AI 总结数
- 最近更新列表（最后 10 篇）
- 快捷操作：添加订阅、立即抓取

**2. 订阅管理（Feeds）**
- 订阅列表（表格视图）
  - 名称、URL、间隔、状态（启用/禁用）
  - 操作：编辑、删除、立即抓取、查看文章
- 添加订阅表单
  - URL 输入（自动获取标题和描述）
  - 自定义抓取间隔
  - OPML 批量导入
- 预览：添加后显示最新 3 篇文章

**3. 文章列表（Articles）**
- 过滤：按订阅源、按状态（未读/已总结/未总结）
- 搜索：标题关键词
- 列表项：
  - 标题、来源、发布时间
  - 状态标签：📖 待总结 / ✍️ 已总结
  - 操作：查看详情、触发总结、打开原文
- 分页：每页 20 条

**4. 文章详情（Article Detail）**
- 元信息：标题、作者、来源、发布时间
- 内容预览：截断的正文（防止页面过长）
- AI 总结区域：
  - 如果未总结：显示"点击总结"按钮
  - 如果已总结：显示摘要和关键要点
- 操作：触发总结、复制内容、打开原文

**5. 设置（Settings）**
- Discord Webhook 配置
- Webhook 测试按钮
- AI 模型配置（模型选择、API Key）
- 抓取全局设置（默认间隔、并发数）
- 数据导出（JSON/CSV）

### 设计风格
- 深色主题（和你的终端/IDE 风格一致）
- Tailwind CSS
- 简洁信息层级，突出关键操作
- 响应式：桌面端表格 / 移动端卡片

## 8. 调度与抓取

### 抓取策略
- 每个 Feed 按独立间隔调度（15min / 30min / 1h / 2h / 每天）
- 使用 APScheduler 的 `IntervalScheduler`
- 并发抓取限制：最多 3 个同时进行（避免被封）
- 失败重试：最多 3 次，指数退避

### 正文提取
- 优先使用 newspaper3k 提取正文
- 备选：BeautifulSoup + 规则提取
- 提取失败时保存原始 HTML（供调试）
- 去噪：移除脚本、样式、广告容器

### 去重
- 基于 URL 哈希去重
- 同一 URL 的更新文章只保留最新版本

## 9. AI 总结

### 触发条件（二选一）
1. 用户在 Discord 消息上添加 📖 reaction
2. 用户在 WebUI 点击"总结"按钮

### 总结流程
1. 检查 article 是否已有 summary
2. 调用 MiniMax API 生成总结
3. 保存到 Summary 表
4. 如果是 Discord 触发：编辑原消息，替换为详细卡片
5. 更新 article.summary_level

### Prompt 设计
```
请阅读以下文章内容，然后：
1. 用 2-3 句话总结文章主旨
2. 列出 3-5 个关键要点

文章标题：{title}
文章内容：
{content}

请用中文回答。
```

### 成本控制
- 不做批量总结，只处理用户明确触发的
- 单篇文章总结限制：最多 2000 token 输入
- 记录每次调用的 token 消耗

## 10. 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 后端 | Python | 3.11+ |
| 框架 | FastAPI | latest |
| 数据库 | SQLite | 3.x (via SQLAlchemy) |
| RSS 解析 | feedparser | 6.x |
| 正文提取 | newspaper3k | 0.8.x |
| HTML 解析 | BeautifulSoup4 | 4.x |
| 调度 | APScheduler | 3.x |
| Discord | discord.py | 2.x |
| 前端 | React | 18.x |
| UI | Tailwind CSS | 3.x |
| 构建 | Vite | 5.x |
| HTTP 客户端 | httpx | 0.26.x |

## 11. 项目结构

```
~/clawd/rss-ai-reader/
├── SPEC.md
├── README.md
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置管理
│   ├── database.py             # SQLAlchemy 初始化
│   ├── models.py               # 数据模型
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── feeds.py            # /api/feeds
│   │   ├── articles.py         # /api/articles
│   │   ├── summarize.py        # /api/summarize
│   │   └── settings.py         # /api/settings
│   ├── services/
│   │   ├── __init__.py
│   │   ├── fetcher.py          # RSS 抓取逻辑
│   │   ├── extractor.py       # 正文提取
│   │   ├── summarizer.py      # AI 总结
│   │   └── discord_bot.py     # Discord reaction 监听
│   └── requirements.txt
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── api/
│       │   └── client.ts       # API 调用封装
│       ├── pages/
│       │   ├── Dashboard.tsx
│       │   ├── Feeds.tsx
│       │   ├── Articles.tsx
│       │   ├── ArticleDetail.tsx
│       │   └── Settings.tsx
│       ├── components/
│       │   ├── Layout.tsx
│       │   ├── FeedForm.tsx
│       │   ├── ArticleCard.tsx
│       │   ├── ArticleTable.tsx
│       │   └── StatsCard.tsx
│       └── types/
│           └── index.ts       # TypeScript 类型
└── data/
    └── rss_reader.db          # SQLite 数据库（gitignore）
```

## 12. 部署说明

### 本地运行（开发）
```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev

# Discord Bot（独立进程）
python -m services.discord_bot
```

### 生产部署
```bash
# 使用 nohup 或 systemd
# 推荐使用 tmux 分屏运行各组件
```

### 启动顺序
1. SQLite 数据库自动创建
2. 调度器启动（加载所有 Feed 的定时任务）
3. FastAPI 启动
4. React dev server / 构建产物服务

## 13. 已知限制与未来改进

### 当前版本（v1）
- 单用户本地部署
- SQLite（不支持多实例并发写入）
- Discord reaction 监听需要单独运行 bot 进程
- 正文提取对某些 JS 渲染站支持有限

### 未来（v2）
- [ ] PostgreSQL 支持
- [ ] 用户认证 / 多用户
- [ ] 移动端优化
- [ ] 更多 AI 模型支持（Claude、GPT）
- [ ] 总结历史对比
- [ ] 阅读标记和笔记
- [ ] 定时推送汇总（每日/每周）
