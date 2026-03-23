# RSS AI Reader

本地运行的 RSS 阅读助手 + AI 总结机器人。新文章推送到 Discord，只有你点击 reaction（📖）时才触发 AI 详细总结。

## 功能

- **RSS 订阅管理** — WebUI 添加/管理订阅源，支持 OPML 导入
- **自动抓取** — 按独立间隔定时抓取每个源（15min / 30min / 1h / 每天）
- **Discord 卡片推送** — 新文章以标题卡片形式推送到 Discord
- **按需 AI 总结** — 在 Discord 消息上添加 📖 reaction 才触发 AI 详细拆解
- **成本控制** — 同步阶段不用 AI，只在用户明确触发时才调用

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python + FastAPI + SQLite |
| 抓取 | feedparser + trafilatura |
| 调度 | APScheduler |
| AI | MiniMax API |
| 前端 | React + Tailwind CSS + Vite |

## 快速开始

### 后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

- WebUI: `http://localhost:5173`
- API 文档: `http://localhost:8000/docs`

## Discord 集成

1. 在 Discord Channel 设置 → 集成 → Webhooks 创建 Webhook
2. 在 Settings 页面填入 Webhook URL
3. 添加 RSS 订阅源，系统会自动推送新文章卡片

## 工作流

```
RSS 抓取 → 新文章入库 → Discord 发卡片（仅标题）
  ↑
用户添加 📖 reaction
  ↓
AI 读取内容 → 详细总结 → 更新 Discord 卡片
```
