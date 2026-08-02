# AutoVOC

AutoVOC 是面向汽车行业事件运营的 VOC 智能分析平台。系统把事件、内容、作者和评论组织成可追溯的数据资产，提供市场、产品、销售三个事件复盘看板，以及问数、问答、报告、洞察四类 AI 能力。

```text
文件/竞品/画像输入 → PostgreSQL 数据资产 → FastAPI 服务与 LangGraph Agent → Next.js 看板、资产库和 AI 工作区
```

## 主要功能

- 业务首页：近 30 天 VOC 态势、重点事件、竞品动态与 AI 工作区。
- VOC 看事件：市场、产品、销售三类故事线看板及各自的 AI 摘要/图表模式。
- AI 能力：精准问数、证据问答、固定事件/竞品报告、基于历史证据的情景洞察。
- 资产库：事件、内容、评论、作者、KOL、评论用户和报告资产的分页查询与导出。
- 竞品动态：竞品账号、作品和单作品 Markdown 解读维护，生成固定 HTML 竞品报告。
- 画像库：KOL 与评论用户画像导入、查询和单用户 AI 打标。
- 任务中心：文件导入、ETL 执行、产物检查、流程查看和脚本维护。
- 系统设置：AI 参数、Prompt、Emoji 映射、异常问题和业务输出级数据血缘。

## 技术结构

| 目录 | 说明 |
|---|---|
| `frontend/` | Next.js 前端应用。 |
| `app/` | FastAPI API、业务服务和 LangGraph Agent。 |
| `etl/` | 事件 VOC 文件清洗与标准化 ETL。 |
| `schema/` | PostgreSQL `data_asset` schema 定义。 |
| `templates/` | 事件、内容、评论等上传模板。 |
| `tests/` | 后端、Agent、数据与前端结构测试。 |
| `docs/` | 设计、审计与系统说明文档。 |

完整说明见 [系统文档索引](docs/system/README.md)：

- [数据库表字典](docs/system/database-dictionary.md)
- [系统功能说明](docs/system/functional-overview.md)

## 本地运行

### 1. 安装后端依赖

```bash
pip install -r requirements.txt
```

### 2. 配置并初始化 PostgreSQL

通过环境变量提供连接信息，不要把真实密码提交到仓库：

```powershell
$env:DATABASE_URL=$env:AUTOVOC_DATABASE_URL
python -m app.services.db_loader init
```

其中 `AUTOVOC_DATABASE_URL` 由本机或部署平台的秘密变量提供完整 PostgreSQL 连接串。

初始化会创建 `data_asset` schema 及项目所需数据表。

### 3. 启动 FastAPI

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API 默认地址为 `http://127.0.0.1:8000`。

### 4. 安装并启动 Next.js

```bash
cd frontend
npm install
npm run dev
```

前端默认通过 `AUTOVOC_API_BASE_URL` 访问 `http://127.0.0.1:8000/api`。如后端地址不同，在启动前设置该环境变量。浏览器访问终端显示的 Next.js 地址，通常为 `http://127.0.0.1:3000/auto-voc`。

## 数据导入与 ETL

### 生成上传模板

```bash
python etl/event_voc_ods_etl.py generate-templates
```

### 运行仓库样例

```bash
python etl/event_voc_ods_etl.py run-sample
```

### 运行真实数据

输入目录包含：

- `event_upload.xlsx` 或 `.csv`
- `content_upload.xlsx` 或 `.csv`
- `comment_upload.xlsx` 或 `.csv`

```bash
python etl/event_voc_ods_etl.py run --input-dir <input-directory> --output-dir <output-directory>
```

评论文件可选填 `comment_label_json`，常用字段包括 `is_vehicle_related`、`comment_sentiment`、`comment_intent`、`mentioned_aspect`、`purchase_signal` 和 `comment_label_reason`。这些标签会进入评论明细，并作为三个看板与 Agent 的数据依据。

将 ETL 输出手动写入数据库：

```bash
python -m app.services.db_loader load --output-dir <output-directory> --batch-id <batch-id>
```

也可以在前端“任务中心 → 导入任务”上传并执行，查看 ODS、DWD、REL、ADS 和拒绝记录。

## 竞品数据导入

```bash
python -m app.services.competitor_library load --accounts <accounts.xlsx> --works <works.xlsx>
```

竞品账号和作品分别写入 `data_asset.competitor_account`、`data_asset.competitor_work`；重点作品的 Markdown 解读在竞品作品库中按作品维护。

## 常用验证

```bash
pytest -q
cd frontend
npm run typecheck
npm run build
```

数据库连接、模型地址与 API Key 均通过运行环境或系统设置提供，不应写入文档、日志或提交记录。
