# AutoVOC 技术栈、代码结构与精简建议

2026-12-14 · 基线 `410d3c0` · 本次只新增审查文档

## 结论

**保留现有单体后端和 Next.js 前端。先统一运行环境，清理可证实的重复代码，再按业务边界拆文件。** 现有 Agent 已按能力分目录，服务层也已分离画像、竞品和设置。主要维护成本集中在少数文件、两条 API 转发路径及对源码写法敏感的测试。目前没有负载数据支持引入微服务、消息队列或更换数据库。

| 顺序 | 建议 | 对现有功能的影响 | 验收条件 |
|---|---|---|---|
| 1 | 在独立环境复现依赖清单，保留现有环境 | 不动运行代码 | 记录实际版本、测试结果和警告分类 |
| 2 | 清理 6 个未使用图标和 2 个局部声明，合并完全相同的函数 | 低风险，可分批回退 | 严格检查减少对应提示，默认检查和测试通过，相关页面行为一致 |
| 3 | 统一 API 后端地址，补充 AI 故障分类 | 涉及部署和用户反馈，单独发布 | 两种部署地址通过，能区分服务故障与业务无数据 |
| 4 | 随业务迭代拆路由、指标计算与首页 | 主要降低后续改动成本 | 路由清单、报表数据和关键交互保持一致 |

## 系统如何运行

| 层次 | 技术和版本 | 代码入口与用途 |
|---|---|---|
| 浏览器与服务端页面 | Node.js 本机 22.14.0，Next.js 14.2.35 App Router，React / React DOM 18，TypeScript 5.9.3 | `frontend/src/app` 提供路由，`components` 实现看板、资产库、任务和 AI 工作区，`types` 维护接口类型 |
| 样式和图表 | Tailwind CSS 3.4.19、PostCSS、Autoprefixer、Lucide、Motion 12.42.0、clsx、tailwind-merge | CSS 变量、React 组件和手写 SVG，例如 `voc/VolumeTrendChart.tsx`。调整图例时要保留系列选择逻辑 |
| HTTP 服务 | Python 本机 3.11.9，FastAPI、Uvicorn、Pydantic、python-multipart | `app/main.py` 构建应用，`app/routers/tasks.py` 接收请求和上传。FastAPI 根路径还提供原生 HTML、CSS、JS 工作台 |
| 数据处理 | pandas 2.3.2、openpyxl 3.1.5 | `etl/event_voc_ods_etl.py` 清洗文件，`app/services/db_loader.py` 负责数据库初始化等操作，根目录 `jisuan.py` 参与画像计算 |
| 存储 | PostgreSQL、psycopg 3.2.3、手写 SQL、本地文件 | `schema/data_access_schema.sql` 定义数据资产结构。任务元数据使用本地 JSON，异常问题写入 JSONL。多实例部署前需验证实例间可见性 |
| AI 与报告 | LangGraph 0.2.74、HTTPX、OpenAI 兼容的聊天接口、HTML 报告 | `app/agents` 下有问数、问答、洞察、事件报告和竞品报告五套图。画像调用见 `comment_user_ai_profile.py:159–162`，模型可由运行配置指定 |
| 工程检查 | pytest 8.3.5、TypeScript、ESLint、npm 锁文件 | `tests/` 还包含前端源码、静态页面及报告输出检查 |

前端精确版本取自 `frontend/package-lock.json`，本机版本仅描述本次检查环境。未连接生产库核实 PostgreSQL 版本，也未读取线上模型配置。

**两条关键链路**

1. 文件上传 → FastAPI 任务接口 → TaskStore 记录批次 → ETL 清洗和数据入库 → 指标查询 → 市场、产品、销售看板。排查批次状态先看任务文件，排查指标先看数据库与聚合函数。
2. AI 工作区 → Next.js 的 Agent 路由 → FastAPI 的 `execute_agent_request` → `dispatch_agent` → 相应 LangGraph 流程。排查回答异常时先区分转发失败、模型调用失败、数据库失败和确实没有证据。

## 哪些代码可以先精简

下表路径以 `frontend/src/components/` 或 `app/services/` 为起点。行号对应审查基线。已对比函数源码，尚未执行删除。每批独立提交，避免混入文案、样式、排序或接口变动。

| 候选 | 证据和最小改法 | 必须保持的行为 |
|---|---|---|
| 未使用导入 | `tasks/TaskImportWorkbench.tsx:5–13` 的 CheckCircle2、Database、FileSpreadsheet、XCircle，`voc/AuthorDetailPage.tsx:2` 的 MessageCircle，`voc/ProductOpportunityStoryCard.tsx:5` 的 Target。仅删这 6 个导入名 | 其他图标与页面渲染不变 |
| 未使用局部声明 | `home/AutoVocHomePage.tsx:206–249` 的 KeyEventCard 和 `voc/PostDetailModal.tsx:45` 的 toTimestamp。编译器报未使用，在前端源码和测试中仅搜到定义 | 保留首页实际使用的事件日历、详情排序和时间展示 |
| URL 拼接 | 10 个同名 buildApiUrl 中，7 个实现完全一致，另 2 个只拼固定路径。优先把 7 份移到 `frontend/src/lib/api.ts`，复用现有 apiBaseUrl | 空参数无问号，中文、重复键和分页参数编码一致。帖子详情有专用参数签名，保留 |
| 单元格格式 | AssetLibraryPage:20、CompetitorLibraryPage:50、TaskImportWorkbench:49 的 formatCellValue 完全相同，可合成一份 | 测试空值、0、布尔值、日期和对象。ProfileMaintenancePage:14 没有布尔值中文转换，直接合并会改变显示 |
| 任务状态 | ScriptMaintenancePage:26、TaskImportWorkbench:38 的 statusLabel 和 statusClass 分别相同，可放在任务目录的共享文件 | uploaded、running、success、failed 及未知状态的文字和颜色一致 |
| 导入清洗 | `competitor_library.py:117` 与 `profile_library.py:112` 的 clean_text 完全相同，可抽到同级共享模块并沿用原名称导入 | None、NaN、空白返回 None，数字 0 保留为字符串，首尾空格处理一致 |

7 份相同的 URL 函数位于 AssetLibraryPage:15、CompetitorLibraryPage:45、ProfileMaintenancePage:25、EmojiDictionaryPage:20、SystemSettingsPage:47、EtlFlowCanvas:57、TaskImportWorkbench:33。两个简版在 ScriptMaintenancePage:12 和 CommentUserAiProfileFlowCanvas:63。先验证简版是否需要保留，再决定是否一并迁移。

### 容易误删的地方

- `AuthorDetailPage.tsx:82` 解构了未使用的 showBackLink。抽屉仍传入 false，且 `tests/test_next_frontend_architecture.py:687–689` 检查这个参数。可先停止解构并保留类型，另行确认独立页和抽屉的返回按钮需求。
- `SalesLeadQualityStoryCard.tsx:697` 的 eventId 和 `ui/hover-border-gradient.tsx:58` 的 event 也被标记。先检查调用签名以及事件切换、悬停行为，避免为消除提示而改公开接口。
- `app/static/` 仍由 FastAPI 根路径提供，且有 `tests/test_static_ui.py` 覆盖。退役前要确认脚本维护、文件导入和历史书签的使用情况。
- `jisuan.py` 被 `app/services/profile_library.py:17` 导入。可在后续画像改造时迁移，直接删除会破坏导入。

## 结构问题与升级路线

### 1. 不同请求可能访问不同后端

`frontend/src/config/navigation.ts:27–28` 和 `frontend/src/app/api/_autovocProxy.ts:1` 支持 AUTOVOC_API_BASE_URL，`frontend/next.config.mjs` 的通用 rewrite 固定到本机 8000。默认环境下一致。单独设置远程地址后，Agent 请求与经 rewrite 的列表请求可能访问不同数据源。

建议让 rewrite 也读取同一变量，保留默认值并统一末尾斜杠。验证默认地址和非本机地址，分别检查列表、AI POST、异常记录、上传、下载文件名和错误码。保留专用路由的超时与错误处理，例如 `agents/run/route.ts` 的 maxDuration。不要让所有下载走当前只转发 content-type 的代理。

### 2. AI 服务故障可能显示为“没有数据”

`app/routers/tasks.py:442–500` 将 HTTP、数据库及其他异常送入同一回退函数。竞品报告返回 failed，其他能力可返回 answered 和数据不足文案。用户可能把技术故障当作业务结论。

第一步保留返回结构，在内部日志区分超时、数据库失败、输入异常和无证据。第二步让前端识别可重试故障，随后再改面向用户的状态与提示。用模拟异常覆盖每个分支，保留竞品报告重试和能力不可用的 501 行为。这属于功能修正，应与纯精简分开。

### 3. 按业务拆分，先保留调用入口

| 文件 | 现状 | 最小拆分与验证 |
|---|---|---|
| `app/routers/tasks.py` | 1,100 行，64 个路由装饰器，含 43 GET、15 POST、4 PUT、2 DELETE | 先迁出画像或竞品中的一组，用现有 router 聚合。对比 OpenAPI 路径、方法、请求体、响应和错误码，检查测试替换的模块路径 |
| `app/services/event_voc_insights.py` | 2,814 行，同时处理 SQL 查询、市场、产品与销售计算 | 先给第 1220 行起的 202 行 build_product_pko_story 固定输入输出样例，再迁移产品计算。原文件保留入口，对比空数据、并列排名、零分母和小数精度 |
| `frontend/src/components/home/AutoVocHomePage.tsx` | 1,304 行，日历从 292 行开始，展开工作区从 705 行开始，AI 面板从 946 行开始 | 先单独迁出日历和日期函数，保留父级状态。验证跨月事件、月末切换、选中事件与聊天历史 |
| `tests/test_next_frontend_architecture.py` | 3,887 行，部分断言依赖源码字符串，例如 209、353 行的 fetch 写法 | 保留目录和路由约束。迁移组件前先补请求参数与交互测试，再替换对应字符串断言，避免只改测试让它通过 |

### 4. 先建立可复现环境，再升级框架

| Python 包 | requirements.txt | 本次测试环境 |
|---|---|---|
| FastAPI | 0.115.6 | 0.109.2 |
| Uvicorn | 0.34.0 | 0.27.1 |
| HTTPX | 0.28.1 | 0.27.0 |

本机 Pydantic 为 2.6.1，路由直接使用 model_dump。建议在独立虚拟环境安装清单并运行 pip check 和全量测试，确认实际兼容组合后记录 Pydantic 版本。前端用 npm ci 复现锁文件，先跑类型检查和生产构建，再单独评估 Next.js、React 和 ESLint 的配套升级。不要同时升级 LangGraph 和改写报告生成逻辑，否则很难定位输出变化。

## 验证记录与边界

| 检查 | 本次结果 |
|---|---|
| 根目录 `python -m pytest -q --tb=line --disable-warnings`，设置 PYTHONUTF8=1、PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 | 598 通过，62 条警告，36.07 秒。未逐条归因 |
| frontend 目录 `npm run typecheck` | 通过 |
| frontend 目录 `node node_modules/typescript/bin/tsc --noEmit --noUnusedLocals --noUnusedParameters --incremental false` | 11 条 TS6133，包含 6 个导入、2 个局部声明、3 个参数或解构值 |

本次检查覆盖主应用源码、依赖、路由、重复函数和现有测试。未运行生产构建、真实浏览器流程、线上数据库或付费模型调用，未做性能压测。未跟踪的素材、样表和本地工具目录不计入主应用技术栈。测试结果对应修改前基线，无法据此保证未来删除代码后功能完全不变。

**推荐首批交付**仅清理上述 6 个图标和 2 个局部声明。预期额外检查由 11 条降到 3 条。默认类型检查、全量测试、前端构建及首页、任务导入、作者和帖子详情冒烟测试均通过后，再开始共享函数迁移。
