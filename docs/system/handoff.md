# AutoVOC 换机交接

2026-12-14 · 开发分支 `clean/event-voc-rebuild` · 仓库 [sunsy1994/newvoc](https://github.com/sunsy1994/newvoc/tree/clean/event-voc-rebuild)

## 接手时先确认

当前任务是换电脑继续开发。先核对分支和数据库恢复情况，在目标机验证登录、看板、AI 会话与角色隔离。尚未决定全面改版方案。用户关注后续 UI 改版成本，偏好轻量、保留可用功能。仅调整布局时优先复用已有 API 和组件。

用户与开发助手的对话、AutoVOC 应用内的对话和本地工作文件是三类独立数据。本文记录开发决策和进度。应用用户及聊天历史在 PostgreSQL 中，Git 不保存这些数据。

| 本地开发里程碑 | 已实现内容 |
|---|---|
| `2893097` | FastAPI 分业务路由，产品、销售指标分模块，共享前端工具函数 |
| `e0cf695` | 五类 Agent 的真实节点、工具、阶段耗时、重试与折叠展示 |
| `1fd520b` | 登录、个人多会话、用户管理与 Agent 使用审计 |
| 本次交接 | 修改密码和退出登录移至右上角用户名菜单，支持窄屏 |

## 目标机操作顺序

1. 克隆开发分支，核对提交。不要直接从默认分支继续开发。

   ```powershell
   git clone --branch clean/event-voc-rebuild https://github.com/sunsy1994/newvoc.git
   Set-Location newvoc
   git status -sb
   git log -4 --oneline
   ```

2. 本次由用户自行导出并恢复 PostgreSQL。旧机为 Windows、PostgreSQL 18.4，业务库名为 `postgres`。备份应在账号功能上线后重新导出，同时包含 `data_asset` 和 `ai_workspace`。全实例备份还会带上其他项目及角色，使用隔离的新实例验证，避免覆盖目标机已有数据。需要历史任务文件时单独私密迁移 `runtime/tasks`、`runtime/script_backups` 和 `runtime/agent_error_questions.jsonl`（如存在）。不要复制运行中的 PostgreSQL 数据目录。不要把备份放进 Git。
3. 在目标机的数据库客户端核对连接与表数。交接时两个 schema 分别为 36 和 5 张表，旧机已有可用管理员。表数仅用于初筛，还需核对用户、会话、关键业务记录和最近报告。先确认连的是恢复后的目标库，再处理新实例的旧会话。

   ```sql
   SELECT current_database(), current_setting('server_version');
   SELECT schemaname, count(*) FROM pg_tables
   WHERE schemaname IN ('data_asset', 'ai_workspace') GROUP BY schemaname;
   SELECT count(*) FROM ai_workspace.users WHERE role='admin' AND enabled;
   SELECT count(*) FROM ai_workspace.conversations;
   SELECT count(*) FROM ai_workspace.messages;
   ```

4. 源机使用 Python 3.11 和 Node.js 22。按 [README](../../README.md) 在独立环境安装依赖并设置 `DATABASE_URL`。已有版本的 `app/config.py` 包含旧连接默认值，迁移时请更换数据库凭据并显式配置连接，后续单独清理旧默认值。不要在日志或聊天中打印连接串。恢复完整数据库后无需重新导入业务数据。若已恢复管理员，沿用应用账号登录。仅缺少工作空间或首个管理员时运行 `python -m app.services.workspace`。切换机器后建议让旧登录会话失效。

   ```powershell
   # 在仓库根目录，先确认当前 Python 环境及数据库配置
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   # 另开终端，从仓库根目录启动前端
   Set-Location frontend
   npm ci
   npm run dev
   ```

   访问 [业务首页](http://127.0.0.1:3000/auto-voc)。8000 端口根路径是受管理员权限保护的旧任务工作台。非默认部署需在构建和启动前设置 `AUTOVOC_API_BASE_URL`，包含末尾的 `/api`。核对新机可访问模型服务、画像提示文件及 ETL 文件路径。

## 产品边界和代码入口

- 管理员创建普通账号，普通用户可看业务首页、市场/产品/销售看板并使用五类 AI 能力。资产、竞品和画像维护、任务、系统管理仅限管理员。见 `app/main.py`、`app/routers/accounts.py`、`frontend/src/components/layout/Account.tsx`。界面隐藏与后端鉴权都要保留。
- 账号、登录会话、个人对话、消息与执行记录分别存于 `ai_workspace` 的五张表。见 `schema/ai_workspace.sql`、`app/services/workspace.py`、`app/routers/conversations.py`。个人会话按用户隔离。删除后从个人历史移除，管理员仍可审阅。旧浏览器匿名聊天不自动归属给任何用户。
- 首页和展开工作台共用聊天组件。会话默认空白，点击“历史对话”续聊。服务端按会话读取最近 10 条有效消息。管理员可查看问题、回答、执行步骤、工具及统计。长期记忆、自动偏好提取和向量检索均未启用，待用户进一步研究后决定。
- `app/agents` 包含精准问数、智能问答、事件报告、竞品报告、情景洞察。进度由 `app/agents/progress.py` 采集，经 `app/routers/agents.py` 和 Next.js 代理以 NDJSON 推送，保留原有 JSON 调用。界面展示真实执行信息，不输出模型私有推理。
- 详细资料见 [功能说明](functional-overview.md)、[表字典](database-dictionary.md) 和 [早期结构审查](../audits/2026-12-14-autovoc-code-review.md)。早期审查基于模块化改造前的提交，部分文件和行号已变化。

## 验证与后续

```powershell
# 在独立测试库配置好 DATABASE_URL 后，才打开 PostgreSQL 集成测试
$env:PYTHONUTF8='1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:AUTOVOC_TEST_PG='1'
python -m pytest -q
Set-Location frontend
npm run typecheck
npm run build
```

多用户版本在旧机通过 604 项测试。右上角菜单随后通过 120 项前端与文档测试、类型检查、生产构建和 1536 / 390 像素浏览器检查。浏览器使用隔离事务与模拟 AI，尚需在新机验证真实模型和迁移后的数据。旧机 Python 环境部分版本与依赖清单有差异，换机后以新环境复测结果为准。

优先验收两个账号间的历史隔离、管理员审计、个人报告打开和右上角改密退出。其次确认历史任务可读、API 代理可达、真实 Agent 进度与回答正常。保留源机和备份直到完成核对。
