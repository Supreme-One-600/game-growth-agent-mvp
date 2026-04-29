# AI 驱动游戏增长运营与广告素材自动化 Agent 系统 MVP

这是一个可运行的 MVP 项目，覆盖：

- 游戏广告素材生成
- 投放数据分析
- 玩家反馈归类
- 企业微信/飞书机器人推送
- 多 Agent 协作编排
- 自动生成投放日报
- SQLite 数据存储
- FastAPI 后端接口
- 简易前端控制台
- 定时任务自动运行日报

> 说明：本项目默认使用 OpenAI-Compatible 接口。你可以接入小米 MiMo、OpenAI、DeepSeek、Qwen、Ollama 网关等，只要兼容 `/v1/chat/completions` 即可。

## 1. 快速启动

```bash
cd game_growth_agent_mvp
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

浏览器打开：

```text
http://127.0.0.1:8000
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

## 2. Docker 启动

```bash
cd game_growth_agent_mvp
copy .env.example .env
docker compose up --build
```

## 3. .env 配置说明

```env
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-xxx
LLM_MODEL=gpt-4o-mini

FEISHU_WEBHOOK_URL=
WECOM_WEBHOOK_URL=

DATABASE_URL=sqlite:///./growth_agent.db
DAILY_REPORT_HOUR=9
```

如果用本地 Ollama/OpenClaw 网关，可类似配置：

```env
LLM_BASE_URL=http://127.0.0.1:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen3:14b
```

## 4. 核心接口

初始化示例数据：

```bash
curl -X POST http://127.0.0.1:8000/api/seed
```

生成广告素材：

```bash
curl -X POST http://127.0.0.1:8000/api/creative/generate \
  -H "Content-Type: application/json" \
  -d "{\"game_name\":\"幻境远征\",\"game_type\":\"MMORPG\",\"target_audience\":\"25-35岁男性，偏好高爆率和战力成长\",\"selling_points\":[\"高爆率\",\"跨服团战\",\"上线送神装\"],\"count\":5}"
```

分析广告数据：

```bash
curl -X POST http://127.0.0.1:8000/api/ads/analyze
```

生成日报：

```bash
curl -X POST http://127.0.0.1:8000/api/report/daily
```

推送日报到飞书/企业微信：

```bash
curl -X POST http://127.0.0.1:8000/api/report/daily/push
```

## 5. 每日 Token 消耗估算逻辑

系统内置 TokenMeter，会根据请求/响应字符数估算 token：

- 广告素材生成：约 200万-300万 Token/日
- 投放数据分析与日报复盘：约 120万-180万 Token/日
- 企业微信/飞书运营话术、客服问答和活动通知：约 100万-150万 Token/日
- 多 Agent 长链推理、历史案例检索和质量校验：约 80万-170万 Token/日

MVP 默认按实际调用估算，后续接入批量项目后可扩展为真实 Token 计量。
