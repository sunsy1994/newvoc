# AutoVOC 数据库表字典

> 文档编号：`DB-OVERVIEW`  
> 核对日期：2026-08-02  
> 证据：运行中 PostgreSQL `data_asset` 元数据、`schema/data_access_schema.sql`、运行时建表 SQL 与数据访问代码。

## DB-OVERVIEW 数据库总览

系统使用 PostgreSQL，业务表集中在 `data_asset` schema。连接由 `DATABASE_URL` 环境变量提供；本文不记录地址、账号或密码。当前数据库与代码共同声明 36 张业务表，覆盖原始导入、标准明细、关系、聚合、任务、竞品、画像、AI 报告、配置和业务输出级血缘。

### 生产方式枚举

| 类型 | 含义 |
|---|---|
| 原始录入 | 来自上传文件、人工编辑或外部采集结果，系统仅保存或轻度校验。 |
| ETL 标准化 | 由清洗、ID 生成、去重、拆表、关联或任务执行产生。 |
| 直接统计 | 对明细做计数、求和、占比等确定性聚合。 |
| 规则计算 | 按业务公式、阈值或确定性程序生成。 |
| LLM 标签 | 大模型对文本或用户进行分类、打标、评分。 |
| LLM 总结 | 大模型基于工具证据生成摘要、洞察或固定报告内容。 |
| 系统配置 | 管理员配置、运行状态、版本或系统生成的控制字段。 |

### 表清单

| 表名 | 中文名称 | 分层 | 生产者 | 主要消费者 |
|---|---|---|---|---|
| `ads_event_content_rank` | 事件内容排行 | `DB-ADS` | 聚合 ETL | 热门内容与证据 |
| `ads_event_location_distribution` | 事件评论地域分布 | `DB-ADS` | 聚合 ETL | 市场与销售看板 |
| `ads_event_overview` | 事件总览指标 | `DB-ADS` | 聚合 ETL | 首页与事件看板 |
| `ads_event_trend_daily` | 事件日趋势 | `DB-ADS` | 聚合 ETL | 趋势图与报告 |
| `calc_task` | 计算任务定义 | `DB-TASK` | 系统配置/用户维护 | 计算调度 |
| `calc_task_run` | 计算任务运行记录 | `DB-TASK` | 任务执行服务 | 任务中心 |
| `competitor_account` | 竞品账号 | `DB-COMPETITOR` | 竞品 Excel 导入/维护 | 竞品库与报告 |
| `competitor_report_agent_run` | 竞品动态报告资产 | `DB-AI` | 竞品报告 Agent | AI 对话与报告资产库 |
| `competitor_work` | 竞品作品 | `DB-COMPETITOR` | 竞品 Excel 导入/维护 | 竞品动态与报告 |
| `competitor_work_insight` | 竞品作品人工解读 | `DB-COMPETITOR` | 竞品库编辑 | 竞品报告 Top3 解读 |
| `dwd_author` | 作者标准明细 | `DB-DWD` | 内容标准化 ETL | 作者资产与画像 |
| `dwd_comment` | 评论标准明细 | `DB-DWD` | 评论标准化 ETL | 三类看板、画像、Agent |
| `dwd_content` | 内容标准明细 | `DB-DWD` | 内容标准化 ETL | 看板、资产库、Agent |
| `dwd_event` | 事件标准明细 | `DB-DWD` | 事件标准化 ETL | 首页、看板、Agent |
| `event_report_agent_run` | 事件综合报告资产 | `DB-AI` | 报告 Agent | AI 对话与报告资产库 |
| `import_job` | 导入作业 | `DB-TASK` | 导入服务 | 任务中心 |
| `import_template` | 导入模板定义 | `DB-TASK` | 系统配置/用户维护 | 导入任务 |
| `market_report_agent_run` | 市场看板 AI 总结缓存 | `DB-AI` | 市场总结 Agent | 市场看板 |
| `ods_comment_upload` | 评论上传原始表 | `DB-ODS` | 文件导入 | 评论标准化与画像任务 |
| `ods_content_upload` | 内容与作者上传原始表 | `DB-ODS` | 文件导入 | 内容标准化 ETL |
| `ods_event_upload` | 事件上传原始表 | `DB-ODS` | 文件导入 | 事件标准化 ETL |
| `product_report_agent_run` | 产品看板 AI 总结缓存 | `DB-AI` | 产品总结 Agent | 产品看板 |
| `rejected_comment` | 评论拒绝记录 | `DB-TASK` | ETL 校验 | 导入质量排查 |
| `rejected_content` | 内容拒绝记录 | `DB-TASK` | ETL 校验 | 导入质量排查 |
| `rel_author_content` | 作者与内容关系 | `DB-REL` | 标准化 ETL | 作者钻取与聚合 |
| `rel_event_content` | 事件与内容关系 | `DB-REL` | 标准化 ETL | 事件查询与聚合 |
| `sales_report_agent_run` | 销售看板 AI 总结缓存 | `DB-AI` | 销售总结 Agent | 销售看板 |
| `system_ai_config` | AI 运行配置 | `DB-SYSTEM` | 系统设置 | 全部 Agent |
| `system_emoji_mapping` | Emoji 语义映射 | `DB-SYSTEM` | 系统设置 | 文本处理与展示 |
| `system_lineage_edge` | 业务输出级血缘关系 | `DB-LINEAGE` | 血缘服务初始化/维护 | 数据血缘详情 |
| `system_lineage_node` | 业务输出级血缘节点 | `DB-LINEAGE` | 血缘服务初始化/维护 | 数据血缘页面 |
| `system_prompt_template` | Prompt 模板版本 | `DB-SYSTEM` | 系统设置 | 对应 Agent |
| `user_profile_comment_label_score` | 评论用户标签评分 | `DB-PROFILE` | 画像结果拆分 | 画像筛选与统计 |
| `user_profile_comment_raw` | 评论用户画像原始聚合 | `DB-PROFILE` | 画像任务 | LLM 画像生成 |
| `user_profile_comment_result` | 评论用户画像结果 | `DB-PROFILE` | 画像 Agent | 用户画像库与销售看板 |
| `user_profile_kol` | KOL 画像结果 | `DB-PROFILE` | 画像计算任务 | KOL 画像库与看板 |

## DB-ODS 原始上传层

### `ods_comment_upload` — 评论上传原始表

- 用途：评论上传原始表。
- 生产与更新：文件导入。
- 主要消费者：评论标准化与画像任务。
- 上游：无；下游：dwd_comment、user_profile_comment_raw。
- 约束：PRIMARY KEY: ods_row_id。
- 索引：idx_ods_comment_upload_batch。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `ods_row_id` | `bigint` | 否 | `nextval('data_asset.ods_comment_upload_ods_row_id_seq'::regclass)` | ODS行ID。系统生成，仅用于追溯原始上传行。 | ETL 标准化 | ODS行ID。系统生成，仅用于追溯原始上传行。 |
| `ingest_batch_id` | `character varying(64)` | 否 | `—` | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 | ETL 标准化 | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 来源文件名。系统记录，便于追溯。 | ETL 标准化 | 来源文件名。系统记录，便于追溯。 |
| `raw_row_no` | `integer` | 是 | `—` | 原始文件行号。系统记录，便于定位错误行。 | ETL 标准化 | 原始文件行号。系统记录，便于定位错误行。 |
| `raw_comment_id` | `character varying(64)` | 是 | `—` | 原始评论ID。使用者可传；为空时标准化ETL会基于 content_id + 作者昵称 + 正文 + 时间 生成系统 comment_id。 | 原始录入 | 原始评论ID。使用者可传；为空时标准化ETL会基于 content_id + 作者昵称 + 正文 + 时间 生成系统 comment_id。 |
| `content_id` | `character varying(64)` | 是 | `—` | 所属内容ID。使用者可传；可填写系统 content_id 或内容上传表中的 raw_content_id。为空时标准化ETL优先用 content_source_url 匹配内容。 | 原始录入 | 所属内容ID。使用者可传；可填写系统 content_id 或内容上传表中的 raw_content_id。为空时标准化ETL优先用 content_source_url 匹配内容。 |
| `content_source_url` | `text` | 是 | `—` | 所属内容原始链接。使用者上传，可为空但建议填写；标准化ETL可用 platform + content_source_url 匹配 dwd_content。 | 原始录入 | 所属内容原始链接。使用者上传，可为空但建议填写；标准化ETL可用 platform + content_source_url 匹配 dwd_content。 |
| `platform` | `character varying(64)` | 是 | `—` | 评论所在平台。使用者上传，可为空；为空时标准化ETL可从内容表继承。 | 原始录入 | 评论所在平台。使用者上传，可为空；为空时标准化ETL可从内容表继承。 |
| `location` | `character varying(128)` | 是 | `—` | 位置。使用者上传，可为空；表示平台显示的位置、IP属地或城市文本，不代表真实地址。 | 原始录入 | 位置。使用者上传，可为空；表示平台显示的位置、IP属地或城市文本，不代表真实地址。 |
| `comment_author_id` | `character varying(64)` | 是 | `—` | 评论作者ID。使用者上传，可为空；第一版不用于跨平台识别用户。 | 原始录入 | 评论作者ID。使用者上传，可为空；第一版不用于跨平台识别用户。 |
| `comment_author_name` | `character varying(255)` | 否 | `—` | 评论作者昵称。使用者上传，必填。 | 原始录入 | 评论作者昵称。使用者上传，必填。 |
| `parent_comment_id` | `character varying(64)` | 是 | `—` | 父评论ID。使用者上传，可为空。 | 原始录入 | 父评论ID。使用者上传，可为空。 |
| `comment_text` | `text` | 否 | `—` | 评论正文。使用者上传，必填。 | 原始录入 | 评论正文。使用者上传，必填。 |
| `published_at` | `timestamp without time zone` | 否 | `—` | 评论发布时间。使用者上传，必填。 | 原始录入 | 评论发布时间。使用者上传，必填。 |
| `like_cnt` | `bigint` | 是 | `—` | 评论点赞数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 评论点赞数。使用者上传，可为空；标准化ETL为空时置0。 |
| `reply_cnt` | `bigint` | 是 | `—` | 评论回复数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 评论回复数。使用者上传，可为空；标准化ETL为空时置0。 |
| `raw_payload_json` | `jsonb` | 是 | `—` | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 | ETL 标准化 | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ODS入库时间。系统生成。 | ETL 标准化 | ODS入库时间。系统生成。 |
| `comment_label_json` | `jsonb` | 是 | `—` | 评论打标结果JSON。使用者线下打标后上传，可为空；用于后续计算有效互动率、情感、意图、关注点和购买信号。 | 原始录入 | 评论打标结果JSON。使用者线下打标后上传，可为空；用于后续计算有效互动率、情感、意图、关注点和购买信号。 |
### `ods_content_upload` — 内容与作者上传原始表

- 用途：内容与作者上传原始表。
- 生产与更新：文件导入。
- 主要消费者：内容标准化 ETL。
- 上游：无；下游：dwd_content、dwd_author。
- 约束：PRIMARY KEY: ods_row_id。
- 索引：idx_ods_content_upload_batch。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `ods_row_id` | `bigint` | 否 | `nextval('data_asset.ods_content_upload_ods_row_id_seq'::regclass)` | ODS行ID。系统生成，仅用于追溯原始上传行。 | ETL 标准化 | ODS行ID。系统生成，仅用于追溯原始上传行。 |
| `ingest_batch_id` | `character varying(64)` | 否 | `—` | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 | ETL 标准化 | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 来源文件名。系统记录，便于追溯。 | ETL 标准化 | 来源文件名。系统记录，便于追溯。 |
| `raw_row_no` | `integer` | 是 | `—` | 原始文件行号。系统记录，便于定位错误行。 | ETL 标准化 | 原始文件行号。系统记录，便于定位错误行。 |
| `raw_content_id` | `character varying(64)` | 是 | `—` | 原始内容ID。使用者可传；为空时标准化ETL会基于 platform + source_url 生成系统 content_id。 | 原始录入 | 原始内容ID。使用者可传；为空时标准化ETL会基于 platform + source_url 生成系统 content_id。 |
| `raw_event_id` | `character varying(64)` | 是 | `—` | 原始事件ID。使用者上传，建议必填；填写事件上传模板中的 raw_event_id，用于把内容归属到事件。 | 原始录入 | 原始事件ID。使用者上传，建议必填；填写事件上传模板中的 raw_event_id，用于把内容归属到事件。 |
| `event_id` | `character varying(64)` | 是 | `—` | 标准事件ID。系统可选写入或高级使用者填写；普通上传建议填写 raw_event_id，不要求知道系统 event_id。 | 原始录入 | 标准事件ID。系统可选写入或高级使用者填写；普通上传建议填写 raw_event_id，不要求知道系统 event_id。 |
| `platform` | `character varying(64)` | 否 | `—` | 平台。使用者上传，必填，如抖音、快手、小红书、微博、B站、懂车帝等。 | 原始录入 | 平台。使用者上传，必填，如抖音、快手、小红书、微博、B站、懂车帝等。 |
| `source_url` | `text` | 否 | `—` | 原始链接。使用者上传，必填；标准化ETL优先用 platform + source_url 做内容去重。 | 原始录入 | 原始链接。使用者上传，必填；标准化ETL优先用 platform + source_url 做内容去重。 |
| `title` | `text` | 否 | `—` | 内容标题。使用者上传，必填；如果原平台无标题，可用正文前若干字生成。 | 原始录入 | 内容标题。使用者上传，必填；如果原平台无标题，可用正文前若干字生成。 |
| `content_text` | `text` | 是 | `—` | 内容正文。使用者上传，可为空。 | 原始录入 | 内容正文。使用者上传，可为空。 |
| `content_type` | `character varying(64)` | 是 | `—` | 内容类型。使用者上传，可为空；第一版枚举：官方内容、媒体内容、达人内容、用户内容、经销商内容。 | 原始录入 | 内容类型。使用者上传，可为空；第一版枚举：官方内容、媒体内容、达人内容、用户内容、经销商内容。 |
| `media_form` | `character varying(64)` | 是 | `—` | 媒介形态。使用者上传，可为空；第一版枚举：视频、图文、直播、其他。 | 原始录入 | 媒介形态。使用者上传，可为空；第一版枚举：视频、图文、直播、其他。 |
| `published_at` | `timestamp without time zone` | 否 | `—` | 发布时间。使用者上传，必填。 | 原始录入 | 发布时间。使用者上传，必填。 |
| `like_cnt` | `bigint` | 是 | `—` | 点赞数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 点赞数。使用者上传，可为空；标准化ETL为空时置0。 |
| `comment_cnt` | `bigint` | 是 | `—` | 平台显示评论数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 平台显示评论数。使用者上传，可为空；标准化ETL为空时置0。 |
| `share_cnt` | `bigint` | 是 | `—` | 分享/转发数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 分享/转发数。使用者上传，可为空；标准化ETL为空时置0。 |
| `favorite_cnt` | `bigint` | 是 | `—` | 收藏数。使用者上传，可为空；标准化ETL为空时置0。 | 原始录入 | 收藏数。使用者上传，可为空；标准化ETL为空时置0。 |
| `view_cnt` | `bigint` | 是 | `—` | 播放/阅读/浏览数。使用者上传，可为空；不同平台口径可能不同。 | 原始录入 | 播放/阅读/浏览数。使用者上传，可为空；不同平台口径可能不同。 |
| `raw_author_id` | `character varying(64)` | 是 | `—` | 原始作者ID。使用者可传；为空时标准化ETL会基于 platform + author_home_url 或 platform + author_name 生成系统 author_id。 | 原始录入 | 原始作者ID。使用者可传；为空时标准化ETL会基于 platform + author_home_url 或 platform + author_name 生成系统 author_id。 |
| `author_name` | `character varying(255)` | 否 | `—` | 作者名称。使用者上传，必填。 | 原始录入 | 作者名称。使用者上传，必填。 |
| `author_home_url` | `text` | 是 | `—` | 作者主页链接。使用者上传，可为空；有主页链接时优先用于作者去重。 | 原始录入 | 作者主页链接。使用者上传，可为空；有主页链接时优先用于作者去重。 |
| `author_type` | `character varying(64)` | 是 | `—` | 作者类型。使用者上传，可为空；第一版枚举：官方号、媒体号、达人、经销商、普通用户、其他。 | 原始录入 | 作者类型。使用者上传，可为空；第一版枚举：官方号、媒体号、达人、经销商、普通用户、其他。 |
| `is_kol` | `boolean` | 是 | `—` | 是否KOL。使用者可传；这是作者资产属性，不属于帖子本身。 | 原始录入 | 是否KOL。使用者可传；这是作者资产属性，不属于帖子本身。 |
| `fans_cnt` | `bigint` | 是 | `—` | 作者粉丝数。使用者可传；作为作者粉丝快照进入 dwd_author。 | 原始录入 | 作者粉丝数。使用者可传；作为作者粉丝快照进入 dwd_author。 |
| `author_desc` | `text` | 是 | `—` | 作者简介。使用者上传，可为空。 | 原始录入 | 作者简介。使用者上传，可为空。 |
| `raw_payload_json` | `jsonb` | 是 | `—` | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 | ETL 标准化 | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ODS入库时间。系统生成。 | ETL 标准化 | ODS入库时间。系统生成。 |
### `ods_event_upload` — 事件上传原始表

- 用途：事件上传原始表。
- 生产与更新：文件导入。
- 主要消费者：事件标准化 ETL。
- 上游：无；下游：dwd_event。
- 约束：PRIMARY KEY: ods_row_id。
- 索引：idx_ods_event_upload_batch。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `ods_row_id` | `bigint` | 否 | `nextval('data_asset.ods_event_upload_ods_row_id_seq'::regclass)` | ODS行ID。系统生成，仅用于追溯原始上传行。 | ETL 标准化 | ODS行ID。系统生成，仅用于追溯原始上传行。 |
| `ingest_batch_id` | `character varying(64)` | 否 | `—` | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 | ETL 标准化 | 导入批次ID。系统生成，标识这行数据来自哪一次上传。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 来源文件名。系统记录，便于追溯。 | ETL 标准化 | 来源文件名。系统记录，便于追溯。 |
| `raw_row_no` | `integer` | 是 | `—` | 原始文件行号。系统记录，便于定位错误行。 | ETL 标准化 | 原始文件行号。系统记录，便于定位错误行。 |
| `raw_event_id` | `character varying(64)` | 是 | `—` | 原始事件ID。使用者建议上传；内容上传可用同一ID归属事件。为空时标准化ETL会按事件名称等自然字段生成系统 event_id。 | 原始录入 | 原始事件ID。使用者建议上传；内容上传可用同一ID归属事件。为空时标准化ETL会按事件名称等自然字段生成系统 event_id。 |
| `event_name` | `character varying(255)` | 否 | `—` | 事件名称。使用者上传，必填。 | 原始录入 | 事件名称。使用者上传，必填。 |
| `event_type` | `character varying(64)` | 否 | `—` | 事件类型。使用者上传，必填；第一版枚举：新品上市、品牌传播、价格权益、产品质量、服务体验、事故舆情、竞品对比、用户口碑、其他。 | 原始录入 | 事件类型。使用者上传，必填；第一版枚举：新品上市、品牌传播、价格权益、产品质量、服务体验、事故舆情、竞品对比、用户口碑、其他。 |
| `brand_name` | `character varying(128)` | 是 | `—` | 品牌名称。使用者上传，可为空。 | 原始录入 | 品牌名称。使用者上传，可为空。 |
| `model_name` | `character varying(128)` | 是 | `—` | 车型名称。使用者上传，可为空。 | 原始录入 | 车型名称。使用者上传，可为空。 |
| `start_time` | `timestamp without time zone` | 是 | `—` | 事件开始时间。使用者上传，可为空但建议填写。 | 原始录入 | 事件开始时间。使用者上传，可为空但建议填写。 |
| `end_time` | `timestamp without time zone` | 是 | `—` | 事件结束时间。使用者上传，可为空。 | 原始录入 | 事件结束时间。使用者上传，可为空。 |
| `event_status` | `character varying(32)` | 否 | `—` | 事件状态。使用者上传，必填；第一版枚举：进行中、已结束、归档。 | 原始录入 | 事件状态。使用者上传，必填；第一版枚举：进行中、已结束、归档。 |
| `keyword_list` | `text` | 是 | `—` | 事件关键词。使用者上传，可为空，多个关键词可用竖线、逗号或顿号分隔。 | 原始录入 | 事件关键词。使用者上传，可为空，多个关键词可用竖线、逗号或顿号分隔。 |
| `event_desc` | `text` | 是 | `—` | 事件描述。使用者上传，可为空。 | 原始录入 | 事件描述。使用者上传，可为空。 |
| `raw_payload_json` | `jsonb` | 是 | `—` | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 | ETL 标准化 | 原始行JSON。系统可选记录，用于保留上传文件中的完整原始字段。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ODS入库时间。系统生成。 | ETL 标准化 | ODS入库时间。系统生成。 |

## DB-DWD 标准明细层

### `dwd_author` — 作者标准明细

- 用途：作者标准明细。
- 生产与更新：内容标准化 ETL。
- 主要消费者：作者资产与画像。
- 上游：ods_content_upload；下游：rel_author_content、user_profile_kol。
- 约束：PRIMARY KEY: author_id；UNIQUE: author_key。
- 索引：dwd_author_author_key_key、idx_dwd_author_platform_name。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `author_id` | `character varying(64)` | 否 | `—` | 作者ID。标准化ETL生成或沿用上传的 raw_author_id，主键，稳定不重复。 | ETL 标准化 | 作者ID。标准化ETL生成或沿用上传的 raw_author_id，主键，稳定不重复。 |
| `author_key` | `character varying(128)` | 否 | `—` | 作者自然键。标准化ETL生成，用于去重和upsert；优先对 platform+author_home_url 生成哈希，其次对 platform+author_name 生成哈希。 | ETL 标准化 | 作者自然键。标准化ETL生成，用于去重和upsert；优先对 platform+author_home_url 生成哈希，其次对 platform+author_name 生成哈希。 |
| `platform` | `character varying(64)` | 否 | `—` | 作者所在平台。来自ODS。 | ETL 标准化 | 作者所在平台。来自ODS。 |
| `author_name` | `character varying(255)` | 否 | `—` | 作者名称。来自ODS。 | ETL 标准化 | 作者名称。来自ODS。 |
| `author_home_url` | `text` | 是 | `—` | 作者主页链接。来自ODS，可为空。 | ETL 标准化 | 作者主页链接。来自ODS，可为空。 |
| `author_type` | `character varying(64)` | 是 | `—` | 作者类型。来自ODS，可为空；第一版枚举：官方号、媒体号、达人、经销商、普通用户、其他。 | ETL 标准化 | 作者类型。来自ODS，可为空；第一版枚举：官方号、媒体号、达人、经销商、普通用户、其他。 |
| `is_kol` | `boolean` | 是 | `false` | 是否KOL。来自ODS或作者资产维护；这是作者属性，不属于帖子本身。 | ETL 标准化 | 是否KOL。来自ODS或作者资产维护；这是作者属性，不属于帖子本身。 |
| `fans_cnt` | `bigint` | 是 | `0` | 作者粉丝数。来自ODS或作者资产维护；upsert 时更新为最新快照。 | ETL 标准化 | 作者粉丝数。来自ODS或作者资产维护；upsert 时更新为最新快照。 |
| `author_desc` | `text` | 是 | `—` | 作者简介。来自ODS，可为空。 | ETL 标准化 | 作者简介。来自ODS，可为空。 |
| `ingest_batch_id` | `character varying(64)` | 是 | `—` | 最近一次写入该记录的导入批次ID。标准化ETL写入。 | ETL 标准化 | 最近一次写入该记录的导入批次ID。标准化ETL写入。 |
| `raw_source_key` | `character varying(64)` | 是 | `'content_upload'::character varying` | 原始来源类型。标准化ETL写入，第一版默认为 content_upload。 | ETL 标准化 | 原始来源类型。标准化ETL写入，第一版默认为 content_upload。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录首次创建时间。系统生成。 | ETL 标准化 | 标准记录首次创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录最近更新时间。标准化ETL upsert 时更新。 | ETL 标准化 | 标准记录最近更新时间。标准化ETL upsert 时更新。 |
### `dwd_comment` — 评论标准明细

- 用途：评论标准明细。
- 生产与更新：评论标准化 ETL。
- 主要消费者：三类看板、画像、Agent。
- 上游：ods_comment_upload；下游：ADS、画像、报告。
- 约束：FOREIGN KEY: content_id；PRIMARY KEY: comment_id；UNIQUE: comment_key。
- 索引：dwd_comment_comment_key_key、idx_dwd_comment_content_id、idx_dwd_comment_location、idx_dwd_comment_published_at。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `comment_id` | `character varying(64)` | 否 | `—` | 评论ID。标准化ETL生成或沿用上传的 raw_comment_id，主键，稳定不重复。 | ETL 标准化 | 评论ID。标准化ETL生成或沿用上传的 raw_comment_id，主键，稳定不重复。 |
| `comment_key` | `character varying(128)` | 否 | `—` | 评论自然键。标准化ETL生成，用于去重和upsert；第一版对 content_id + 评论作者昵称 + 评论正文 + 发布时间 做标准化后生成哈希。 | ETL 标准化 | 评论自然键。标准化ETL生成，用于去重和upsert；第一版对 content_id + 评论作者昵称 + 评论正文 + 发布时间 做标准化后生成哈希。 |
| `content_id` | `character varying(64)` | 否 | `—` | 所属内容ID。来自ODS或标准化ETL匹配结果，关联 dwd_content.content_id。 | ETL 标准化 | 所属内容ID。来自ODS或标准化ETL匹配结果，关联 dwd_content.content_id。 |
| `platform` | `character varying(64)` | 是 | `—` | 评论所在平台。来自ODS；为空时标准化ETL可从内容表继承。 | ETL 标准化 | 评论所在平台。来自ODS；为空时标准化ETL可从内容表继承。 |
| `location` | `character varying(128)` | 是 | `—` | 位置。来自ODS，表示平台显示的位置、IP属地或城市文本，用于事件评论位置分布统计，不代表真实地址。 | ETL 标准化 | 位置。来自ODS，表示平台显示的位置、IP属地或城市文本，用于事件评论位置分布统计，不代表真实地址。 |
| `comment_author_id` | `character varying(64)` | 是 | `—` | 评论作者ID。来自ODS，可为空；第一版不用于跨平台识别用户。 | ETL 标准化 | 评论作者ID。来自ODS，可为空；第一版不用于跨平台识别用户。 |
| `comment_author_name` | `character varying(255)` | 否 | `—` | 评论作者昵称。来自ODS。 | ETL 标准化 | 评论作者昵称。来自ODS。 |
| `parent_comment_id` | `character varying(64)` | 是 | `—` | 父评论ID。来自ODS，可为空。 | ETL 标准化 | 父评论ID。来自ODS，可为空。 |
| `comment_text` | `text` | 否 | `—` | 评论正文。来自ODS，VOC 分析的核心原文。 | ETL 标准化 | 评论正文。来自ODS，VOC 分析的核心原文。 |
| `published_at` | `timestamp without time zone` | 否 | `—` | 评论发布时间。来自ODS。 | ETL 标准化 | 评论发布时间。来自ODS。 |
| `like_cnt` | `bigint` | 是 | `0` | 评论点赞数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 评论点赞数。来自ODS，upsert 时可更新为最新值。 |
| `reply_cnt` | `bigint` | 是 | `0` | 评论回复数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 评论回复数。来自ODS，upsert 时可更新为最新值。 |
| `interaction_cnt` | `bigint` | 是 | `—` | 评论互动量。系统生成，公式：评论点赞数 + 评论回复数。 | ETL 标准化 | 评论互动量。系统生成，公式：评论点赞数 + 评论回复数。 |
| `ingest_batch_id` | `character varying(64)` | 是 | `—` | 最近一次写入该记录的导入批次ID。标准化ETL写入。 | ETL 标准化 | 最近一次写入该记录的导入批次ID。标准化ETL写入。 |
| `raw_source_key` | `character varying(64)` | 是 | `'comment_upload'::character varying` | 原始来源类型。标准化ETL写入，第一版默认为 comment_upload。 | ETL 标准化 | 原始来源类型。标准化ETL写入，第一版默认为 comment_upload。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录首次创建时间。系统生成。 | ETL 标准化 | 标准记录首次创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录最近更新时间。标准化ETL upsert 时更新。 | ETL 标准化 | 标准记录最近更新时间。标准化ETL upsert 时更新。 |
| `comment_label_json` | `jsonb` | 是 | `—` | 评论打标结果JSON。来自ODS，用于沉淀评论级标签，字段建议包含 is_vehicle_related、comment_sentiment、comment_intent、mentioned_aspect、purchase_signal、comment_label_reason。 | ETL 标准化 | 评论打标结果JSON。来自ODS，用于沉淀评论级标签，字段建议包含 is_vehicle_related、comment_sentiment、comment_intent、mentioned_aspect、purchase_signal、comment_label_reason。 |
### `dwd_content` — 内容标准明细

- 用途：内容标准明细。
- 生产与更新：内容标准化 ETL。
- 主要消费者：看板、资产库、Agent。
- 上游：ods_content_upload；下游：REL、ADS、评论。
- 约束：FOREIGN KEY: author_id；FOREIGN KEY: event_id；PRIMARY KEY: content_id；UNIQUE: content_key。
- 索引：dwd_content_content_key_key、idx_dwd_content_author_id、idx_dwd_content_event_id、idx_dwd_content_published_at。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `content_id` | `character varying(64)` | 否 | `—` | 内容ID。标准化ETL生成或沿用上传的 raw_content_id，主键，稳定不重复。 | ETL 标准化 | 内容ID。标准化ETL生成或沿用上传的 raw_content_id，主键，稳定不重复。 |
| `content_key` | `character varying(128)` | 否 | `—` | 内容自然键。标准化ETL生成，用于去重和upsert；第一版对 platform + source_url 做标准化后生成哈希。 | ETL 标准化 | 内容自然键。标准化ETL生成，用于去重和upsert；第一版对 platform + source_url 做标准化后生成哈希。 |
| `event_id` | `character varying(64)` | 否 | `—` | 所属事件ID。标准化ETL根据 ODS 的 raw_event_id 或 event_id 匹配生成，关联 dwd_event.event_id。 | ETL 标准化 | 所属事件ID。标准化ETL根据 ODS 的 raw_event_id 或 event_id 匹配生成，关联 dwd_event.event_id。 |
| `author_id` | `character varying(64)` | 是 | `—` | 作者ID。标准化ETL根据ODS作者字段生成并关联 dwd_author.author_id；可为空但建议生成。 | ETL 标准化 | 作者ID。标准化ETL根据ODS作者字段生成并关联 dwd_author.author_id；可为空但建议生成。 |
| `platform` | `character varying(64)` | 否 | `—` | 平台。来自ODS。 | ETL 标准化 | 平台。来自ODS。 |
| `source_url` | `text` | 否 | `—` | 原始链接。来自ODS，是内容去重的核心自然字段。 | ETL 标准化 | 原始链接。来自ODS，是内容去重的核心自然字段。 |
| `title` | `text` | 否 | `—` | 内容标题。来自ODS。 | ETL 标准化 | 内容标题。来自ODS。 |
| `content_text` | `text` | 是 | `—` | 内容正文。来自ODS，可为空。 | ETL 标准化 | 内容正文。来自ODS，可为空。 |
| `content_type` | `character varying(64)` | 是 | `—` | 内容类型。来自ODS，可为空；第一版枚举：官方内容、媒体内容、达人内容、用户内容、经销商内容。 | ETL 标准化 | 内容类型。来自ODS，可为空；第一版枚举：官方内容、媒体内容、达人内容、用户内容、经销商内容。 |
| `media_form` | `character varying(64)` | 是 | `—` | 媒介形态。来自ODS，可为空；第一版枚举：视频、图文、直播、其他。 | ETL 标准化 | 媒介形态。来自ODS，可为空；第一版枚举：视频、图文、直播、其他。 |
| `published_at` | `timestamp without time zone` | 否 | `—` | 发布时间。来自ODS。 | ETL 标准化 | 发布时间。来自ODS。 |
| `like_cnt` | `bigint` | 是 | `0` | 点赞数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 点赞数。来自ODS，upsert 时可更新为最新值。 |
| `comment_cnt` | `bigint` | 是 | `0` | 平台显示评论数。来自ODS，upsert 时可更新为最新值；不等同于导入评论明细数。 | ETL 标准化 | 平台显示评论数。来自ODS，upsert 时可更新为最新值；不等同于导入评论明细数。 |
| `share_cnt` | `bigint` | 是 | `0` | 分享/转发数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 分享/转发数。来自ODS，upsert 时可更新为最新值。 |
| `favorite_cnt` | `bigint` | 是 | `0` | 收藏数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 收藏数。来自ODS，upsert 时可更新为最新值。 |
| `view_cnt` | `bigint` | 是 | `0` | 播放/阅读/浏览数。来自ODS，upsert 时可更新为最新值。 | ETL 标准化 | 播放/阅读/浏览数。来自ODS，upsert 时可更新为最新值。 |
| `engagement_total` | `bigint` | 是 | `—` | 综合互动量。系统生成，公式：点赞数 + 评论数 + 分享数 + 收藏数。 | ETL 标准化 | 综合互动量。系统生成，公式：点赞数 + 评论数 + 分享数 + 收藏数。 |
| `ingest_batch_id` | `character varying(64)` | 是 | `—` | 最近一次写入该记录的导入批次ID。标准化ETL写入。 | ETL 标准化 | 最近一次写入该记录的导入批次ID。标准化ETL写入。 |
| `raw_source_key` | `character varying(64)` | 是 | `'content_upload'::character varying` | 原始来源类型。标准化ETL写入，第一版默认为 content_upload。 | ETL 标准化 | 原始来源类型。标准化ETL写入，第一版默认为 content_upload。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录首次创建时间。系统生成。 | ETL 标准化 | 标准记录首次创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录最近更新时间。标准化ETL upsert 时更新。 | ETL 标准化 | 标准记录最近更新时间。标准化ETL upsert 时更新。 |
### `dwd_event` — 事件标准明细

- 用途：事件标准明细。
- 生产与更新：事件标准化 ETL。
- 主要消费者：首页、看板、Agent。
- 上游：ods_event_upload；下游：REL、ADS、报告。
- 约束：PRIMARY KEY: event_id；UNIQUE: event_key。
- 索引：dwd_event_event_key_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID。标准化ETL生成或沿用上传的 raw_event_id，主键，稳定不重复。 | ETL 标准化 | 事件ID。标准化ETL生成或沿用上传的 raw_event_id，主键，稳定不重复。 |
| `event_key` | `character varying(128)` | 否 | `—` | 事件自然键。标准化ETL生成，用于去重和upsert；优先使用 raw_event_id，否则对事件名称+品牌+车型+开始时间做标准化后生成哈希。 | ETL 标准化 | 事件自然键。标准化ETL生成，用于去重和upsert；优先使用 raw_event_id，否则对事件名称+品牌+车型+开始时间做标准化后生成哈希。 |
| `event_name` | `character varying(255)` | 否 | `—` | 事件名称。来自ODS。 | ETL 标准化 | 事件名称。来自ODS。 |
| `event_type` | `character varying(64)` | 否 | `—` | 事件类型。来自ODS。 | ETL 标准化 | 事件类型。来自ODS。 |
| `brand_name` | `character varying(128)` | 是 | `—` | 品牌名称。来自ODS，可为空。 | ETL 标准化 | 品牌名称。来自ODS，可为空。 |
| `model_name` | `character varying(128)` | 是 | `—` | 车型名称。来自ODS，可为空。 | ETL 标准化 | 车型名称。来自ODS，可为空。 |
| `start_time` | `timestamp without time zone` | 是 | `—` | 事件开始时间。来自ODS。 | ETL 标准化 | 事件开始时间。来自ODS。 |
| `end_time` | `timestamp without time zone` | 是 | `—` | 事件结束时间。来自ODS，可为空。 | ETL 标准化 | 事件结束时间。来自ODS，可为空。 |
| `event_status` | `character varying(32)` | 否 | `—` | 事件状态。来自ODS。 | ETL 标准化 | 事件状态。来自ODS。 |
| `keyword_list` | `text` | 是 | `—` | 事件关键词。来自ODS，ETL可做分隔符标准化。 | ETL 标准化 | 事件关键词。来自ODS，ETL可做分隔符标准化。 |
| `event_desc` | `text` | 是 | `—` | 事件描述。来自ODS。 | ETL 标准化 | 事件描述。来自ODS。 |
| `ingest_batch_id` | `character varying(64)` | 是 | `—` | 最近一次写入该记录的导入批次ID。标准化ETL写入。 | ETL 标准化 | 最近一次写入该记录的导入批次ID。标准化ETL写入。 |
| `raw_source_key` | `character varying(64)` | 是 | `'event_upload'::character varying` | 原始来源类型。标准化ETL写入，第一版默认为 event_upload。 | ETL 标准化 | 原始来源类型。标准化ETL写入，第一版默认为 event_upload。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录首次创建时间。系统生成。 | ETL 标准化 | 标准记录首次创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 标准记录最近更新时间。标准化ETL upsert 时更新。 | ETL 标准化 | 标准记录最近更新时间。标准化ETL upsert 时更新。 |

## DB-REL 业务关系层

### `rel_author_content` — 作者与内容关系

- 用途：作者与内容关系。
- 生产与更新：标准化 ETL。
- 主要消费者：作者钻取与聚合。
- 上游：dwd_author、dwd_content；下游：作者资产、看板。
- 约束：FOREIGN KEY: author_id；FOREIGN KEY: content_id；PRIMARY KEY: author_id,content_id。
- 索引：idx_rel_author_content_content_id。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `author_id` | `character varying(64)` | 否 | `—` | 作者ID，关联 dwd_author.author_id。 | ETL 标准化 | 作者ID，关联 dwd_author.author_id。 |
| `content_id` | `character varying(64)` | 否 | `—` | 内容ID，关联 dwd_content.content_id。 | ETL 标准化 | 内容ID，关联 dwd_content.content_id。 |
| `platform` | `character varying(64)` | 是 | `—` | 平台。来自 dwd_content.platform，用于辅助查询。 | ETL 标准化 | 平台。来自 dwd_content.platform，用于辅助查询。 |
| `published_at` | `timestamp without time zone` | 是 | `—` | 内容发布时间。来自 dwd_content.published_at，便于按作者追踪内容时间线。 | ETL 标准化 | 内容发布时间。来自 dwd_content.published_at，便于按作者追踪内容时间线。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 关系创建时间。系统生成。 | ETL 标准化 | 关系创建时间。系统生成。 |
### `rel_event_content` — 事件与内容关系

- 用途：事件与内容关系。
- 生产与更新：标准化 ETL。
- 主要消费者：事件查询与聚合。
- 上游：dwd_event、dwd_content；下游：ADS、看板。
- 约束：FOREIGN KEY: content_id；FOREIGN KEY: event_id；PRIMARY KEY: event_id,content_id。
- 索引：idx_rel_event_content_content_id。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID，关联 dwd_event.event_id。 | ETL 标准化 | 事件ID，关联 dwd_event.event_id。 |
| `content_id` | `character varying(64)` | 否 | `—` | 内容ID，关联 dwd_content.content_id。 | ETL 标准化 | 内容ID，关联 dwd_content.content_id。 |
| `match_type` | `character varying(32)` | 是 | `'manual'::character varying` | 匹配方式。第一版固定为 manual，表示使用者上传内容时已明确 raw_event_id 或 event_id。 | ETL 标准化 | 匹配方式。第一版固定为 manual，表示使用者上传内容时已明确 raw_event_id 或 event_id。 |
| `match_score` | `numeric(8,4)` | 是 | `1` | 匹配置信度。第一版人工指定关系默认为1。 | ETL 标准化 | 匹配置信度。第一版人工指定关系默认为1。 |
| `is_primary_event` | `boolean` | 是 | `true` | 是否为内容主事件。第一版默认 true。 | ETL 标准化 | 是否为内容主事件。第一版默认 true。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 关系创建时间。系统生成。 | ETL 标准化 | 关系创建时间。系统生成。 |

## DB-ADS 事件分析层

### `ads_event_content_rank` — 事件内容排行

- 用途：事件内容排行。
- 生产与更新：聚合 ETL。
- 主要消费者：热门内容与证据。
- 上游：DWD、REL；下游：看板、报告。
- 约束：FOREIGN KEY: content_id；FOREIGN KEY: event_id；PRIMARY KEY: rank_id。
- 索引：idx_ads_event_content_rank_event_type。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `rank_id` | `character varying(128)` | 否 | `—` | 排行记录ID。聚合ETL生成，通常由 event_id + rank_type + content_id 生成。 | 规则计算 | 排行记录ID。聚合ETL生成，通常由 event_id + rank_type + content_id 生成。 |
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID。来自 dwd_content.event_id。 | 规则计算 | 事件ID。来自 dwd_content.event_id。 |
| `content_id` | `character varying(64)` | 否 | `—` | 内容ID。来自 dwd_content。 | 规则计算 | 内容ID。来自 dwd_content。 |
| `rank_type` | `character varying(64)` | 否 | `—` | 排行类型。聚合ETL生成，如 engagement、comment、kol_content。 | 规则计算 | 排行类型。聚合ETL生成，如 engagement、comment、kol_content。 |
| `rank_no` | `integer` | 否 | `—` | 排名序号。聚合ETL生成，从1开始。 | 规则计算 | 排名序号。聚合ETL生成，从1开始。 |
| `platform` | `character varying(64)` | 是 | `—` | 平台。来自 dwd_content。 | 规则计算 | 平台。来自 dwd_content。 |
| `title` | `text` | 是 | `—` | 内容标题。来自 dwd_content。 | 规则计算 | 内容标题。来自 dwd_content。 |
| `author_name` | `character varying(255)` | 是 | `—` | 作者名称。聚合ETL通过 dwd_content.author_id 关联 dwd_author 生成。 | 规则计算 | 作者名称。聚合ETL通过 dwd_content.author_id 关联 dwd_author 生成。 |
| `is_kol` | `boolean` | 是 | `false` | 是否KOL内容。聚合ETL通过 dwd_content.author_id 关联 dwd_author.is_kol 生成。 | 规则计算 | 是否KOL内容。聚合ETL通过 dwd_content.author_id 关联 dwd_author.is_kol 生成。 |
| `published_at` | `timestamp without time zone` | 是 | `—` | 发布时间。来自 dwd_content。 | 规则计算 | 发布时间。来自 dwd_content。 |
| `engagement_total` | `bigint` | 是 | `0` | 综合互动量。来自 dwd_content.engagement_total。 | 规则计算 | 综合互动量。来自 dwd_content.engagement_total。 |
| `comment_cnt` | `bigint` | 是 | `0` | 平台显示评论数。来自 dwd_content.comment_cnt。 | 直接统计 | 平台显示评论数。来自 dwd_content.comment_cnt。 |
| `source_url` | `text` | 是 | `—` | 原始链接。来自 dwd_content。 | 规则计算 | 原始链接。来自 dwd_content。 |
| `data_lineage_json` | `jsonb` | 是 | `—` | 数据血缘。聚合ETL生成，记录来源表和公式说明。 | 规则计算 | 数据血缘。聚合ETL生成，记录来源表和公式说明。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ADS更新时间。聚合ETL生成。 | 规则计算 | ADS更新时间。聚合ETL生成。 |
### `ads_event_location_distribution` — 事件评论地域分布

- 用途：事件评论地域分布。
- 生产与更新：聚合 ETL。
- 主要消费者：市场与销售看板。
- 上游：dwd_comment、REL；下游：看板、报告。
- 约束：FOREIGN KEY: event_id；PRIMARY KEY: event_id,location。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID。聚合ETL通过 dwd_comment.content_id 关联 dwd_content.event_id 得到。 | 规则计算 | 事件ID。聚合ETL通过 dwd_comment.content_id 关联 dwd_content.event_id 得到。 |
| `location` | `character varying(128)` | 否 | `—` | 位置。来自 dwd_comment.location，表示平台显示的位置、IP属地或城市文本。 | 规则计算 | 位置。来自 dwd_comment.location，表示平台显示的位置、IP属地或城市文本。 |
| `comment_cnt` | `bigint` | 是 | `0` | 评论明细数。聚合ETL生成，公式：按 event_id + location 统计 count(distinct comment_id)。 | 直接统计 | 评论明细数。聚合ETL生成，公式：按 event_id + location 统计 count(distinct comment_id)。 |
| `data_lineage_json` | `jsonb` | 是 | `—` | 数据血缘。聚合ETL生成，记录来源表和公式说明。 | 规则计算 | 数据血缘。聚合ETL生成，记录来源表和公式说明。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ADS更新时间。聚合ETL生成。 | 规则计算 | ADS更新时间。聚合ETL生成。 |
### `ads_event_overview` — 事件总览指标

- 用途：事件总览指标。
- 生产与更新：聚合 ETL。
- 主要消费者：首页与事件看板。
- 上游：DWD、REL；下游：页面指标、Agent 工具。
- 约束：FOREIGN KEY: event_id；PRIMARY KEY: event_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID。来自 dwd_event。 | 规则计算 | 事件ID。来自 dwd_event。 |
| `event_name` | `character varying(255)` | 是 | `—` | 事件名称。来自 dwd_event。 | 规则计算 | 事件名称。来自 dwd_event。 |
| `event_type` | `character varying(64)` | 是 | `—` | 事件类型。来自 dwd_event。 | 规则计算 | 事件类型。来自 dwd_event。 |
| `brand_name` | `character varying(128)` | 是 | `—` | 品牌名称。来自 dwd_event。 | 规则计算 | 品牌名称。来自 dwd_event。 |
| `model_name` | `character varying(128)` | 是 | `—` | 车型名称。来自 dwd_event。 | 规则计算 | 车型名称。来自 dwd_event。 |
| `start_time` | `timestamp without time zone` | 是 | `—` | 事件开始时间。来自 dwd_event。 | 规则计算 | 事件开始时间。来自 dwd_event。 |
| `end_time` | `timestamp without time zone` | 是 | `—` | 事件结束时间。来自 dwd_event。 | 规则计算 | 事件结束时间。来自 dwd_event。 |
| `event_status` | `character varying(32)` | 是 | `—` | 事件状态。来自 dwd_event。 | 规则计算 | 事件状态。来自 dwd_event。 |
| `platform_list` | `jsonb` | 是 | `—` | 平台列表。聚合ETL生成，事件相关内容覆盖的平台去重列表。 | 规则计算 | 平台列表。聚合ETL生成，事件相关内容覆盖的平台去重列表。 |
| `content_cnt` | `bigint` | 是 | `0` | 内容数。聚合ETL生成，公式：count(distinct content_id)。 | 直接统计 | 内容数。聚合ETL生成，公式：count(distinct content_id)。 |
| `comment_cnt` | `bigint` | 是 | `0` | 评论明细数。聚合ETL生成，公式：count(distinct comment_id)。 | 直接统计 | 评论明细数。聚合ETL生成，公式：count(distinct comment_id)。 |
| `author_cnt` | `bigint` | 是 | `0` | 作者数。聚合ETL生成，公式：基于 rel_author_content count(distinct author_id)。 | 直接统计 | 作者数。聚合ETL生成，公式：基于 rel_author_content count(distinct author_id)。 |
| `kol_content_cnt` | `bigint` | 是 | `0` | KOL内容数。聚合ETL生成，公式：内容关联作者中 dwd_author.is_kol=true 的内容数。 | 直接统计 | KOL内容数。聚合ETL生成，公式：内容关联作者中 dwd_author.is_kol=true 的内容数。 |
| `total_engagement` | `bigint` | 是 | `0` | 总互动量。聚合ETL生成，公式：sum(dwd_content.engagement_total)。 | 直接统计 | 总互动量。聚合ETL生成，公式：sum(dwd_content.engagement_total)。 |
| `top_platform_json` | `jsonb` | 是 | `—` | 平台分布TopN。聚合ETL生成，JSON数组，元素包含 label 和 value。 | 规则计算 | 平台分布TopN。聚合ETL生成，JSON数组，元素包含 label 和 value。 |
| `top_author_json` | `jsonb` | 是 | `—` | 作者分布TopN。聚合ETL生成，JSON数组，元素包含 label 和 value。 | 规则计算 | 作者分布TopN。聚合ETL生成，JSON数组，元素包含 label 和 value。 |
| `data_lineage_json` | `jsonb` | 是 | `—` | 数据血缘。聚合ETL生成，记录来源表和公式说明。 | 规则计算 | 数据血缘。聚合ETL生成，记录来源表和公式说明。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ADS更新时间。聚合ETL生成。 | 规则计算 | ADS更新时间。聚合ETL生成。 |
### `ads_event_trend_daily` — 事件日趋势

- 用途：事件日趋势。
- 生产与更新：聚合 ETL。
- 主要消费者：趋势图与报告。
- 上游：DWD、REL；下游：看板、报告。
- 约束：FOREIGN KEY: event_id；PRIMARY KEY: event_id,stat_date。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `event_id` | `character varying(64)` | 否 | `—` | 事件ID。来自 dwd_event。 | 规则计算 | 事件ID。来自 dwd_event。 |
| `stat_date` | `date` | 否 | `—` | 统计日期。聚合ETL生成，取内容发布时间或评论发布时间的日期。 | 规则计算 | 统计日期。聚合ETL生成，取内容发布时间或评论发布时间的日期。 |
| `content_cnt` | `bigint` | 是 | `0` | 当日内容数。聚合ETL生成，公式：当日发布内容数。 | 直接统计 | 当日内容数。聚合ETL生成，公式：当日发布内容数。 |
| `comment_cnt` | `bigint` | 是 | `0` | 当日评论数。聚合ETL生成，公式：当日发布评论数。 | 直接统计 | 当日评论数。聚合ETL生成，公式：当日发布评论数。 |
| `engagement_cnt` | `bigint` | 是 | `0` | 当日互动量。聚合ETL生成，公式：当日内容互动量 + 可用的评论互动量。 | 直接统计 | 当日互动量。聚合ETL生成，公式：当日内容互动量 + 可用的评论互动量。 |
| `data_lineage_json` | `jsonb` | 是 | `—` | 数据血缘。聚合ETL生成，记录来源表和公式说明。 | 规则计算 | 数据血缘。聚合ETL生成，记录来源表和公式说明。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | ADS更新时间。聚合ETL生成。 | 规则计算 | ADS更新时间。聚合ETL生成。 |

## DB-TASK 任务与质量

### `calc_task` — 计算任务定义

- 用途：计算任务定义。
- 生产与更新：系统配置/用户维护。
- 主要消费者：计算调度。
- 上游：无；下游：calc_task_run。
- 约束：PRIMARY KEY: task_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `task_id` | `character varying(64)` | 否 | `—` | 计算任务ID。系统维护，主键。 | 系统配置 | 计算任务ID。系统维护，主键。 |
| `task_name` | `character varying(255)` | 否 | `—` | 计算任务名称。系统维护，用于页面展示。 | 系统配置 | 计算任务名称。系统维护，用于页面展示。 |
| `task_group` | `character varying(64)` | 否 | `—` | 任务分组。系统维护，如 标准化ETL、VOC看事件。 | 系统配置 | 任务分组。系统维护，如 标准化ETL、VOC看事件。 |
| `task_desc` | `text` | 是 | `—` | 任务说明。系统维护。 | 系统配置 | 任务说明。系统维护。 |
| `script_path` | `text` | 否 | `—` | 任务脚本路径。系统维护。 | 系统配置 | 任务脚本路径。系统维护。 |
| `module_path` | `text` | 是 | `—` | 任务模块路径。系统维护，用于 Python 动态加载。 | 系统配置 | 任务模块路径。系统维护，用于 Python 动态加载。 |
| `entry_func` | `character varying(64)` | 否 | `—` | 任务入口函数。系统维护，通常为 run。 | 系统配置 | 任务入口函数。系统维护，通常为 run。 |
| `input_tables_json` | `jsonb` | 否 | `—` | 输入表列表。系统维护，JSON数组。 | 系统配置 | 输入表列表。系统维护，JSON数组。 |
| `output_tables_json` | `jsonb` | 否 | `—` | 输出表列表。系统维护，JSON数组。 | 系统配置 | 输出表列表。系统维护，JSON数组。 |
| `run_mode` | `character varying(32)` | 否 | `—` | 运行方式。系统维护，如 manual、schedule。 | 系统配置 | 运行方式。系统维护，如 manual、schedule。 |
| `is_enabled` | `boolean` | 是 | `true` | 是否启用。系统维护。 | 系统配置 | 是否启用。系统维护。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 任务定义创建时间。系统生成。 | 系统配置 | 任务定义创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 任务定义更新时间。系统生成。 | 系统配置 | 任务定义更新时间。系统生成。 |
### `calc_task_run` — 计算任务运行记录

- 用途：计算任务运行记录。
- 生产与更新：任务执行服务。
- 主要消费者：任务中心。
- 上游：calc_task；下游：计算结果与错误追踪。
- 约束：FOREIGN KEY: task_id；PRIMARY KEY: run_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `run_id` | `character varying(64)` | 否 | `—` | 运行ID。系统生成，主键。 | ETL 标准化 | 运行ID。系统生成，主键。 |
| `task_id` | `character varying(64)` | 否 | `—` | 计算任务ID。关联 calc_task.task_id。 | ETL 标准化 | 计算任务ID。关联 calc_task.task_id。 |
| `run_status` | `character varying(32)` | 否 | `—` | 运行状态。系统生成，如 running、success、failed。 | ETL 标准化 | 运行状态。系统生成，如 running、success、failed。 |
| `trigger_type` | `character varying(32)` | 否 | `—` | 触发方式。系统生成，如 manual、schedule。 | ETL 标准化 | 触发方式。系统生成，如 manual、schedule。 |
| `started_at` | `timestamp without time zone` | 否 | `—` | 开始时间。系统生成。 | ETL 标准化 | 开始时间。系统生成。 |
| `finished_at` | `timestamp without time zone` | 是 | `—` | 结束时间。系统生成。 | ETL 标准化 | 结束时间。系统生成。 |
| `duration_ms` | `integer` | 是 | `—` | 运行耗时，单位毫秒。系统生成。 | ETL 标准化 | 运行耗时，单位毫秒。系统生成。 |
| `processed_rows` | `bigint` | 是 | `0` | 处理输入行数。ETL返回。 | ETL 标准化 | 处理输入行数。ETL返回。 |
| `output_rows` | `bigint` | 是 | `0` | 输出结果行数。ETL返回。 | ETL 标准化 | 输出结果行数。ETL返回。 |
| `error_message` | `text` | 是 | `—` | 错误信息。失败时系统记录。 | ETL 标准化 | 错误信息。失败时系统记录。 |
| `log_path` | `text` | 是 | `—` | 日志路径。系统记录，可为空。 | ETL 标准化 | 日志路径。系统记录，可为空。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 运行记录创建时间。系统生成。 | ETL 标准化 | 运行记录创建时间。系统生成。 |
### `import_job` — 导入作业

- 用途：导入作业。
- 生产与更新：导入服务。
- 主要消费者：任务中心。
- 上游：import_template；下游：ODS 与 ETL。
- 约束：FOREIGN KEY: template_id；PRIMARY KEY: job_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `job_id` | `character varying(64)` | 否 | `—` | 导入任务ID。系统生成，主键；也可作为 ODS 的 ingest_batch_id 使用。 | ETL 标准化 | 导入任务ID。系统生成，主键；也可作为 ODS 的 ingest_batch_id 使用。 |
| `source_key` | `character varying(64)` | 否 | `—` | 数据源类型编码。来自导入请求，如 event_upload、content_upload、comment_upload。 | ETL 标准化 | 数据源类型编码。来自导入请求，如 event_upload、content_upload、comment_upload。 |
| `template_id` | `character varying(64)` | 否 | `—` | 使用的模板ID。来自 import_template。 | ETL 标准化 | 使用的模板ID。来自 import_template。 |
| `file_name` | `character varying(255)` | 否 | `—` | 上传文件名。系统记录。 | ETL 标准化 | 上传文件名。系统记录。 |
| `file_format` | `character varying(16)` | 否 | `—` | 上传文件格式。系统记录，如 xlsx、csv。 | ETL 标准化 | 上传文件格式。系统记录，如 xlsx、csv。 |
| `operator` | `character varying(128)` | 否 | `—` | 操作人。上传时填写或系统记录。 | ETL 标准化 | 操作人。上传时填写或系统记录。 |
| `status` | `character varying(32)` | 否 | `—` | 导入状态。系统生成，如 running、success、failed。 | ETL 标准化 | 导入状态。系统生成，如 running、success、failed。 |
| `inserted_rows` | `bigint` | 是 | `0` | 成功写入ODS的行数。系统生成。 | ETL 标准化 | 成功写入ODS的行数。系统生成。 |
| `rejected_rows` | `bigint` | 是 | `0` | 拒绝写入ODS的行数。系统生成。 | ETL 标准化 | 拒绝写入ODS的行数。系统生成。 |
| `message` | `text` | 是 | `—` | 导入结果说明或错误信息。系统生成。 | ETL 标准化 | 导入结果说明或错误信息。系统生成。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 任务创建时间。系统生成。 | ETL 标准化 | 任务创建时间。系统生成。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 任务更新时间。系统生成。 | ETL 标准化 | 任务更新时间。系统生成。 |
### `import_template` — 导入模板定义

- 用途：导入模板定义。
- 生产与更新：系统配置/用户维护。
- 主要消费者：导入任务。
- 上游：无；下游：import_job。
- 约束：PRIMARY KEY: template_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `template_id` | `character varying(64)` | 否 | `—` | 模板ID。系统维护，主键。 | 系统配置 | 模板ID。系统维护，主键。 |
| `source_key` | `character varying(64)` | 否 | `—` | 数据源类型编码。系统维护，如 event_upload、content_upload、comment_upload。 | 系统配置 | 数据源类型编码。系统维护，如 event_upload、content_upload、comment_upload。 |
| `source_name` | `character varying(128)` | 否 | `—` | 数据源名称。系统维护，如事件上传、内容上传、评论上传。 | 系统配置 | 数据源名称。系统维护，如事件上传、内容上传、评论上传。 |
| `file_name` | `character varying(255)` | 否 | `—` | 模板文件名。系统维护。 | 系统配置 | 模板文件名。系统维护。 |
| `file_format` | `character varying(16)` | 否 | `—` | 模板文件格式。系统维护，如 xlsx、csv。 | 系统配置 | 模板文件格式。系统维护，如 xlsx、csv。 |
| `target_table` | `character varying(128)` | 否 | `—` | 目标ODS表。系统维护，如 ods_event_upload、ods_content_upload、ods_comment_upload。 | 系统配置 | 目标ODS表。系统维护，如 ods_event_upload、ods_content_upload、ods_comment_upload。 |
| `description` | `text` | 是 | `—` | 模板说明。系统维护。 | 系统配置 | 模板说明。系统维护。 |
| `required_fields_json` | `jsonb` | 否 | `—` | 必填字段列表。系统维护，JSON数组。 | 系统配置 | 必填字段列表。系统维护，JSON数组。 |
| `optional_fields_json` | `jsonb` | 是 | `—` | 可选字段列表。系统维护，JSON数组。 | 系统配置 | 可选字段列表。系统维护，JSON数组。 |
| `download_path` | `text` | 否 | `—` | 模板下载路径。系统维护。 | 系统配置 | 模板下载路径。系统维护。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 模板记录创建时间。系统生成。 | 系统配置 | 模板记录创建时间。系统生成。 |
### `rejected_comment` — 评论拒绝记录

- 用途：评论拒绝记录。
- 生产与更新：ETL 校验。
- 主要消费者：导入质量排查。
- 上游：ods_comment_upload；下游：任务中心。
- 约束：PRIMARY KEY: batch_id,row_no。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `batch_id` | `character varying(64)` | 否 | `—` | 导入批次ID。来自工作台任务批次。 | ETL 标准化 | 导入批次ID。来自工作台任务批次。 |
| `row_no` | `integer` | 否 | `—` | 拒绝行序号。系统生成，从1开始。 | ETL 标准化 | 拒绝行序号。系统生成，从1开始。 |
| `reason` | `text` | 是 | `—` | 拒绝原因。标准化ETL生成。 | ETL 标准化 | 拒绝原因。标准化ETL生成。 |
| `payload_json` | `jsonb` | 是 | `—` | 拒绝行原始数据JSON。系统生成，用于排错。 | ETL 标准化 | 拒绝行原始数据JSON。系统生成，用于排错。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 记录创建时间。系统生成。 | ETL 标准化 | 记录创建时间。系统生成。 |
### `rejected_content` — 内容拒绝记录

- 用途：内容拒绝记录。
- 生产与更新：ETL 校验。
- 主要消费者：导入质量排查。
- 上游：ods_content_upload；下游：任务中心。
- 约束：PRIMARY KEY: batch_id,row_no。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `batch_id` | `character varying(64)` | 否 | `—` | 导入批次ID。来自工作台任务批次。 | ETL 标准化 | 导入批次ID。来自工作台任务批次。 |
| `row_no` | `integer` | 否 | `—` | 拒绝行序号。系统生成，从1开始。 | ETL 标准化 | 拒绝行序号。系统生成，从1开始。 |
| `reason` | `text` | 是 | `—` | 拒绝原因。标准化ETL生成。 | ETL 标准化 | 拒绝原因。标准化ETL生成。 |
| `payload_json` | `jsonb` | 是 | `—` | 拒绝行原始数据JSON。系统生成，用于排错。 | ETL 标准化 | 拒绝行原始数据JSON。系统生成，用于排错。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 记录创建时间。系统生成。 | ETL 标准化 | 记录创建时间。系统生成。 |

## DB-COMPETITOR 竞品数据

### `competitor_account` — 竞品账号

- 用途：竞品账号。
- 生产与更新：竞品 Excel 导入/维护。
- 主要消费者：竞品库与报告。
- 上游：外部竞品数据；下游：competitor_work。
- 约束：PRIMARY KEY: account_id；UNIQUE: account_key。
- 索引：competitor_account_account_key_key、idx_competitor_account_brand_type。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `account_id` | `character varying(128)` | 否 | `—` | 竞品账号ID。系统根据账号主页URL或账号名称生成，主键。 | 原始录入 | 竞品账号ID。系统根据账号主页URL或账号名称生成，主键。 |
| `account_key` | `character varying(128)` | 否 | `—` | 竞品账号自然键。用于去重和 upsert。 | 原始录入 | 竞品账号自然键。用于去重和 upsert。 |
| `account_name` | `character varying(255)` | 否 | `—` | 账号名称。来自作者表。 | 原始录入 | 账号名称。来自作者表。 |
| `account_home_url` | `text` | 是 | `—` | 账号主页URL。来自作者表，优先用于账号去重。 | 原始录入 | 账号主页URL。来自作者表，优先用于账号去重。 |
| `account_type` | `character varying(64)` | 是 | `—` | 账号类型。来自作者表，如官方、经销商等。 | 原始录入 | 账号类型。来自作者表，如官方、经销商等。 |
| `is_official` | `boolean` | 是 | `false` | 是否官方号。来自作者表。 | 原始录入 | 是否官方号。来自作者表。 |
| `brand_name` | `character varying(128)` | 是 | `—` | 品牌。来自作者表。 | 原始录入 | 品牌。来自作者表。 |
| `is_enabled` | `boolean` | 是 | `true` | 是否启用采集。来自作者表。 | 原始录入 | 是否启用采集。来自作者表。 |
| `remark` | `text` | 是 | `—` | 备注。来自作者表。 | 原始录入 | 备注。来自作者表。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
### `competitor_work` — 竞品作品

- 用途：竞品作品。
- 生产与更新：竞品 Excel 导入/维护。
- 主要消费者：竞品动态与报告。
- 上游：competitor_account；下游：competitor_work_insight、竞品报告。
- 约束：PRIMARY KEY: work_id；UNIQUE: work_key。
- 索引：competitor_work_work_key_key、idx_competitor_work_author、idx_competitor_work_brand_type、idx_competitor_work_published_at。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `work_id` | `character varying(128)` | 否 | `—` | 作品ID。优先来自抖音作品ID，主键。 | 原始录入 | 作品ID。优先来自抖音作品ID，主键。 |
| `work_key` | `character varying(128)` | 否 | `—` | 作品自然键。用于去重和 upsert。 | 原始录入 | 作品自然键。用于去重和 upsert。 |
| `title` | `text` | 是 | `—` | 作品标题或正文摘要。来自作品底表。 | 原始录入 | 作品标题或正文摘要。来自作品底表。 |
| `author_name` | `character varying(255)` | 是 | `—` | 作者账号名称。来自作品底表。 | 原始录入 | 作者账号名称。来自作品底表。 |
| `brand_name` | `character varying(128)` | 是 | `—` | 品牌。来自作品底表。 | 原始录入 | 品牌。来自作品底表。 |
| `account_type` | `character varying(64)` | 是 | `—` | 账号类型。来自作品底表，如官方、经销商等。 | 原始录入 | 账号类型。来自作品底表，如官方、经销商等。 |
| `is_official` | `boolean` | 是 | `false` | 是否官方号。来自作品底表。 | 原始录入 | 是否官方号。来自作品底表。 |
| `home_like_cnt` | `bigint` | 是 | `0` | 首页点赞数。来自作品底表。 | 原始录入 | 首页点赞数。来自作品底表。 |
| `interaction_like_cnt` | `bigint` | 是 | `0` | 互动点赞数。来自作品底表。 | 原始录入 | 互动点赞数。来自作品底表。 |
| `comment_cnt` | `bigint` | 是 | `0` | 评论数。来自作品底表。 | 原始录入 | 评论数。来自作品底表。 |
| `favorite_cnt` | `bigint` | 是 | `0` | 收藏数。来自作品底表。 | 原始录入 | 收藏数。来自作品底表。 |
| `share_cnt` | `bigint` | 是 | `0` | 分享数。来自作品底表。 | 原始录入 | 分享数。来自作品底表。 |
| `published_at` | `timestamp without time zone` | 是 | `—` | 发布时间。用于按一周、一个月或自定义日期范围筛选竞品动态。 | 原始录入 | 发布时间。用于按一周、一个月或自定义日期范围筛选竞品动态。 |
| `is_pinned` | `boolean` | 是 | `false` | 是否置顶。来自作品底表。 | 原始录入 | 是否置顶。来自作品底表。 |
| `video_url` | `text` | 是 | `—` | 视频链接。来自作品底表。 | 原始录入 | 视频链接。来自作品底表。 |
| `cover_url` | `text` | 是 | `—` | 封面图URL。来自作品底表。 | 原始录入 | 封面图URL。来自作品底表。 |
| `topic_tags` | `text` | 是 | `—` | 话题标签。来自作品底表。 | 原始录入 | 话题标签。来自作品底表。 |
| `source_file` | `text` | 是 | `—` | 来源文件。来自采集脚本生成的中间文件名。 | 原始录入 | 来源文件。来自采集脚本生成的中间文件名。 |
| `first_seen_at` | `timestamp without time zone` | 是 | `—` | 首次发现时间。表示系统第一次采集到该作品的时间。 | 原始录入 | 首次发现时间。表示系统第一次采集到该作品的时间。 |
| `last_seen_at` | `timestamp without time zone` | 是 | `—` | 最近更新时间。表示系统最近一次更新该作品互动数据的时间。 | 原始录入 | 最近更新时间。表示系统最近一次更新该作品互动数据的时间。 |
| `run_id` | `character varying(64)` | 是 | `—` | 采集运行ID。来自采集脚本。 | 原始录入 | 采集运行ID。来自采集脚本。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
### `competitor_work_insight` — 竞品作品人工解读

- 用途：竞品作品人工解读。
- 生产与更新：竞品库编辑。
- 主要消费者：竞品报告 Top3 解读。
- 上游：competitor_work；下游：competitor_report_agent_run。
- 约束：FOREIGN KEY: work_id；PRIMARY KEY: work_id。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `work_id` | `text` | 否 | `—` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
| `insight_markdown` | `text` | 否 | `''::text` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
| `updated_at` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 原始录入 | 代码未明确说明 |
| `updated_by` | `text` | 是 | `—` | 代码未明确说明 | 原始录入 | 代码未明确说明 |

## DB-PROFILE 用户画像

### `user_profile_comment_label_score` — 评论用户标签评分

- 用途：评论用户标签评分。
- 生产与更新：画像结果拆分。
- 主要消费者：画像筛选与统计。
- 上游：user_profile_comment_result；下游：页面与看板。
- 约束：PRIMARY KEY: comment_user_id,profile_batch,dimension,label。
- 索引：除主键/唯一约束自动索引外无独立索引。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `comment_user_id` | `character varying(128)` | 否 | `—` | 系统内评论用户ID。 | 规则计算 | 系统内评论用户ID。 |
| `profile_batch` | `character varying(128)` | 否 | `—` | 画像批次。 | LLM 标签 | 画像批次。 |
| `dimension` | `character varying(128)` | 否 | `—` | 标签维度。来自LLM证据JSON。 | LLM 标签 | 标签维度。来自LLM证据JSON。 |
| `label` | `character varying(255)` | 否 | `—` | 标签名称。来自LLM证据JSON。 | LLM 标签 | 标签名称。来自LLM证据JSON。 |
| `final_score` | `numeric(8,2)` | 是 | `—` | 最终得分。由Python汇总规则计算。 | 规则计算 | 最终得分。由Python汇总规则计算。 |
| `feature_level` | `character varying(64)` | 是 | `—` | 特征强度等级。由Python汇总规则根据得分生成。 | 规则计算 | 特征强度等级。由Python汇总规则根据得分生成。 |
| `confidence_level` | `character varying(64)` | 是 | `—` | 置信等级。由Python汇总规则根据得分和支持评论数生成。 | 规则计算 | 置信等级。由Python汇总规则根据得分和支持评论数生成。 |
| `support_count` | `bigint` | 是 | `0` | 支持该标签的评论证据数量。 | LLM 标签 | 支持该标签的评论证据数量。 |
| `evidence_examples_json` | `jsonb` | 是 | `—` | 证据示例JSON。用于页面或导出展示简要原因。 | 规则计算 | 证据示例JSON。用于页面或导出展示简要原因。 |
| `evidence_details_json` | `jsonb` | 是 | `—` | 证据明细JSON。用于追溯每条评论、证据文本、原因和权重。 | 规则计算 | 证据明细JSON。用于追溯每条评论、证据文本、原因和权重。 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |
### `user_profile_comment_raw` — 评论用户画像原始聚合

- 用途：评论用户画像原始聚合。
- 生产与更新：画像任务。
- 主要消费者：LLM 画像生成。
- 上游：dwd_comment；下游：user_profile_comment_result。
- 约束：PRIMARY KEY: raw_profile_id；UNIQUE: comment_user_id,profile_batch。
- 索引：idx_user_profile_comment_raw_batch、user_profile_comment_raw_comment_user_id_profile_batch_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `raw_profile_id` | `bigint` | 否 | `nextval('data_asset.user_profile_comment_raw_raw_profile_id_seq'::regclass)` | 评论用户画像原始记录ID。系统生成。 | 规则计算 | 评论用户画像原始记录ID。系统生成。 |
| `comment_user_id` | `character varying(128)` | 否 | `—` | 系统内评论用户ID。由平台、评论昵称、位置生成，来自评论样本导出文件。 | 规则计算 | 系统内评论用户ID。由平台、评论昵称、位置生成，来自评论样本导出文件。 |
| `profile_batch` | `character varying(128)` | 否 | `'default'::character varying` | 画像批次。用于区分不同时间、不同提示词或不同实验版本的打标结果。 | 规则计算 | 画像批次。用于区分不同时间、不同提示词或不同实验版本的打标结果。 |
| `prompt_version` | `character varying(128)` | 是 | `—` | 提示词版本。使用者上传，便于比较不同提示词效果。 | 规则计算 | 提示词版本。使用者上传，便于比较不同提示词效果。 |
| `llm_result_json` | `jsonb` | 否 | `—` | LLM输出原始JSON。包含评论级证据、维度、标签、原因和分数。 | 规则计算 | LLM输出原始JSON。包含评论级证据、维度、标签、原因和分数。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 上传画像结果文件名。 | 规则计算 | 上传画像结果文件名。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |
### `user_profile_comment_result` — 评论用户画像结果

- 用途：评论用户画像结果。
- 生产与更新：画像 Agent。
- 主要消费者：用户画像库与销售看板。
- 上游：user_profile_comment_raw；下游：user_profile_comment_label_score。
- 约束：FOREIGN KEY: source_raw_profile_id；PRIMARY KEY: comment_user_profile_id；UNIQUE: comment_user_id,profile_batch。
- 索引：idx_user_profile_comment_result_batch、idx_user_profile_comment_result_label、user_profile_comment_result_comment_user_id_profile_batch_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `comment_user_profile_id` | `bigint` | 否 | `nextval('data_asset.user_profile_comment_result_comment_user_profile_id_seq'::regclass)` | 代码未明确说明 | LLM 标签 | 代码未明确说明 |
| `comment_user_id` | `character varying(128)` | 否 | `—` | 系统内评论用户ID。用于上传回灌时精准匹配评论用户。 | 规则计算 | 系统内评论用户ID。用于上传回灌时精准匹配评论用户。 |
| `platform` | `character varying(64)` | 是 | `—` | 平台。来自该评论用户在评论明细中的平台。 | 规则计算 | 平台。来自该评论用户在评论明细中的平台。 |
| `comment_author_name` | `character varying(255)` | 是 | `—` | 评论用户昵称。来自 dwd_comment.comment_author_name。 | 规则计算 | 评论用户昵称。来自 dwd_comment.comment_author_name。 |
| `location` | `character varying(128)` | 是 | `—` | 位置。来自 dwd_comment.location，可为空。 | 规则计算 | 位置。来自 dwd_comment.location，可为空。 |
| `total_comments` | `bigint` | 是 | `0` | 参与画像计算的评论总数。来自LLM结果。 | LLM 标签 | 参与画像计算的评论总数。来自LLM结果。 |
| `valid_comments` | `bigint` | 是 | `0` | 有效评论数。来自LLM结果，表示可用于画像判断的评论数量。 | LLM 标签 | 有效评论数。来自LLM结果，表示可用于画像判断的评论数量。 |
| `main_dimension` | `character varying(128)` | 是 | `—` | 主标签所属维度。由Python汇总规则选取得分最高标签得到。 | LLM 标签 | 主标签所属维度。由Python汇总规则选取得分最高标签得到。 |
| `main_label` | `character varying(255)` | 是 | `—` | 主标签。由Python汇总规则选取得分最高标签得到。 | LLM 标签 | 主标签。由Python汇总规则选取得分最高标签得到。 |
| `main_score` | `numeric(8,2)` | 是 | `—` | 主标签分数。由Python汇总规则计算。 | LLM 标签 | 主标签分数。由Python汇总规则计算。 |
| `label_scores_json` | `jsonb` | 是 | `—` | 全部标签得分和证据JSON。保留每个标签的得分、置信、证据示例和原因。 | LLM 标签 | 全部标签得分和证据JSON。保留每个标签的得分、置信、证据示例和原因。 |
| `profile_batch` | `character varying(128)` | 否 | `'default'::character varying` | 画像批次。用于对比不同提示词或不同时间的画像结果。 | LLM 标签 | 画像批次。用于对比不同提示词或不同时间的画像结果。 |
| `prompt_version` | `character varying(128)` | 是 | `—` | 提示词版本。来自上传文件。 | 规则计算 | 提示词版本。来自上传文件。 |
| `source_raw_profile_id` | `bigint` | 是 | `—` | 来源LLM原始结果ID，关联 user_profile_comment_raw.raw_profile_id。 | LLM 标签 | 来源LLM原始结果ID，关联 user_profile_comment_raw.raw_profile_id。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 上传画像结果文件名。 | LLM 标签 | 上传画像结果文件名。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |
### `user_profile_kol` — KOL 画像结果

- 用途：KOL 画像结果。
- 生产与更新：画像计算任务。
- 主要消费者：KOL 画像库与看板。
- 上游：dwd_author；下游：页面与 Agent。
- 约束：FOREIGN KEY: author_id；PRIMARY KEY: kol_profile_id；UNIQUE: author_id,profile_batch。
- 索引：idx_user_profile_kol_author、idx_user_profile_kol_batch、user_profile_kol_author_id_profile_batch_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `kol_profile_id` | `bigint` | 否 | `nextval('data_asset.user_profile_kol_kol_profile_id_seq'::regclass)` | KOL画像记录ID。系统生成。 | LLM 标签 | KOL画像记录ID。系统生成。 |
| `author_id` | `character varying(64)` | 否 | `—` | 系统内作者ID。关联 dwd_author.author_id，上传画像时用于精准匹配KOL。 | LLM 标签 | 系统内作者ID。关联 dwd_author.author_id，上传画像时用于精准匹配KOL。 |
| `kol_main_type` | `character varying(64)` | 是 | `—` | KOL主类型。枚举：车型实测测评KOL/新车资讯爆料KOL/用车养车科普KOL/二手车KOL/导购优惠探店KOL/自驾出行生活KOL/行业宏观评论KOL/商单广告博主/综合杂谈类KOL。 | 规则计算 | KOL主类型。枚举：车型实测测评KOL/新车资讯爆料KOL/用车养车科普KOL/二手车KOL/导购优惠探店KOL/自驾出行生活KOL/行业宏观评论KOL/商单广告博主/综合杂谈类KOL。 |
| `content_tendency` | `character varying(64)` | 是 | `—` | 内容倾向。枚举：偏客观实测/偏种草营销/偏吐槽负面。 | 规则计算 | 内容倾向。枚举：偏客观实测/偏种草营销/偏吐槽负面。 |
| `car_focus` | `character varying(64)` | 是 | `—` | 车型关注。枚举：燃油车专注/新能源专注/全品类通吃。 | 规则计算 | 车型关注。枚举：燃油车专注/新能源专注/全品类通吃。 |
| `remark` | `text` | 是 | `—` | 简要判定依据。建议一句话说明近7日内容占比。 | 规则计算 | 简要判定依据。建议一句话说明近7日内容占比。 |
| `profile_batch` | `character varying(128)` | 否 | `'default'::character varying` | 画像批次或提示词版本。用于对比不同prompt版本的打标效果。 | LLM 标签 | 画像批次或提示词版本。用于对比不同prompt版本的打标效果。 |
| `source_file_name` | `character varying(255)` | 是 | `—` | 上传画像结果文件名。 | LLM 标签 | 上传画像结果文件名。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 规则计算 | 代码未明确说明 |

## DB-AI AI 与报告资产

### `competitor_report_agent_run` — 竞品动态报告资产

- 用途：竞品动态报告资产。
- 生产与更新：竞品报告 Agent。
- 主要消费者：AI 对话与报告资产库。
- 上游：竞品账号、作品、解读；下游：HTML 报告查看。
- 约束：PRIMARY KEY: report_run_id。
- 索引：idx_competitor_report_agent_run_scope_time。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `report_run_id` | `bigint` | 否 | `nextval('data_asset.competitor_report_agent_run_report_run_id_seq'::regclass)` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `brand_name` | `text` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `start_date` | `date` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `end_date` | `date` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `generated_at` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `status` | `text` | 否 | `'completed'::text` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `error_message` | `text` | 是 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `prompt_version` | `text` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `html` | `text` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `summary_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `context_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `rendered_prompt` | `text` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
### `event_report_agent_run` — 事件综合报告资产

- 用途：事件综合报告资产。
- 生产与更新：报告 Agent。
- 主要消费者：AI 对话与报告资产库。
- 上游：事件数据与证据；下游：报告查看。
- 约束：PRIMARY KEY: report_run_id。
- 索引：idx_event_report_agent_run_event_time。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `report_run_id` | `bigint` | 否 | `nextval('data_asset.event_report_agent_run_report_run_id_seq'::regclass)` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `event_id` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `prompt_version` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `generated_at` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `summary_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `context_json` | `jsonb` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `rendered_prompt` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `market_report_agent_run` — 市场看板 AI 总结缓存

- 用途：市场看板 AI 总结缓存。
- 生产与更新：市场总结 Agent。
- 主要消费者：市场看板。
- 上游：事件市场数据；下游：摘要/图表模式。
- 约束：PRIMARY KEY: report_run_id。
- 索引：idx_market_report_agent_run_event_time。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `report_run_id` | `bigint` | 否 | `nextval('data_asset.market_report_agent_run_report_run_id_seq'::regclass)` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `event_id` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `prompt_version` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `generated_at` | `timestamp without time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `summary_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `context_json` | `jsonb` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `rendered_prompt` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `product_report_agent_run` — 产品看板 AI 总结缓存

- 用途：产品看板 AI 总结缓存。
- 生产与更新：产品总结 Agent。
- 主要消费者：产品看板。
- 上游：事件产品数据；下游：摘要/图表模式。
- 约束：PRIMARY KEY: report_run_id。
- 索引：idx_product_report_agent_run_event_time。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `report_run_id` | `bigint` | 否 | `nextval('data_asset.product_report_agent_run_report_run_id_seq'::regclass)` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `event_id` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `prompt_version` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `generated_at` | `timestamp without time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `summary_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `context_json` | `jsonb` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `rendered_prompt` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `sales_report_agent_run` — 销售看板 AI 总结缓存

- 用途：销售看板 AI 总结缓存。
- 生产与更新：销售总结 Agent。
- 主要消费者：销售看板。
- 上游：事件销售数据；下游：摘要/图表模式。
- 约束：PRIMARY KEY: report_run_id。
- 索引：idx_sales_report_agent_run_event_time。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `report_run_id` | `bigint` | 否 | `nextval('data_asset.sales_report_agent_run_report_run_id_seq'::regclass)` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `event_id` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `prompt_version` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `generated_at` | `timestamp without time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `summary_json` | `jsonb` | 否 | `—` | 代码未明确说明 | LLM 总结 | 代码未明确说明 |
| `context_json` | `jsonb` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `rendered_prompt` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |

## DB-SYSTEM 系统配置

### `system_ai_config` — AI 运行配置

- 用途：AI 运行配置。
- 生产与更新：系统设置。
- 主要消费者：全部 Agent。
- 上游：管理员维护；下游：模型调用。
- 约束：PRIMARY KEY: ai_config_id；UNIQUE: config_name。
- 索引：idx_system_ai_config_default、system_ai_config_config_name_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `ai_config_id` | `bigint` | 否 | `nextval('data_asset.system_ai_config_ai_config_id_seq'::regclass)` | AI参数配置记录ID。系统生成。 | 系统配置 | AI参数配置记录ID。系统生成。 |
| `config_name` | `character varying(128)` | 否 | `'default'::character varying` | 配置名称。第一版默认使用 default，后续可扩展多套模型配置。 | 系统配置 | 配置名称。第一版默认使用 default，后续可扩展多套模型配置。 |
| `base_url` | `text` | 否 | `—` | OpenAI兼容接口地址。可以填写到 /v1 或 /v1/chat/completions，系统会自动补齐。 | 系统配置 | OpenAI兼容接口地址。可以填写到 /v1 或 /v1/chat/completions，系统会自动补齐。 |
| `api_key` | `text` | 是 | `—` | AI接口密钥。仅后端运行时读取，前端接口不返回明文。 | 系统配置 | AI接口密钥。仅后端运行时读取，前端接口不返回明文。 |
| `model_name` | `character varying(128)` | 否 | `—` | 模型名称。用于 chat completions 请求的 model 字段。 | 系统配置 | 模型名称。用于 chat completions 请求的 model 字段。 |
| `timeout_seconds` | `integer` | 否 | `60` | AI请求超时时间，单位秒。 | 系统配置 | AI请求超时时间，单位秒。 |
| `is_enabled` | `boolean` | 否 | `true` | 是否启用该配置。关闭后不允许发起AI画像打标。 | 系统配置 | 是否启用该配置。关闭后不允许发起AI画像打标。 |
| `is_default` | `boolean` | 否 | `true` | 是否默认配置。第一版只使用默认配置。 | 系统配置 | 是否默认配置。第一版只使用默认配置。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `system_emoji_mapping` — Emoji 语义映射

- 用途：Emoji 语义映射。
- 生产与更新：系统设置。
- 主要消费者：文本处理与展示。
- 上游：管理员维护；下游：标准化语义。
- 约束：PRIMARY KEY: emoji_id；UNIQUE: emoji_code。
- 索引：idx_system_emoji_mapping_enabled、system_emoji_mapping_emoji_code_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `emoji_id` | `bigint` | 否 | `nextval('data_asset.system_emoji_mapping_emoji_id_seq'::regclass)` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `emoji_code` | `character varying(128)` | 否 | `—` | 原始表情文本，例如[666]、[捂脸]。原文不改，只在展示层匹配替换。 | 系统配置 | 原始表情文本，例如[666]、[捂脸]。原文不改，只在展示层匹配替换。 |
| `emoji_type` | `character varying(32)` | 否 | `'emoji'::character varying` | 表情类型。emoji表示字符表情，image表示图片地址。 | 系统配置 | 表情类型。emoji表示字符表情，image表示图片地址。 |
| `emoji_value` | `text` | 否 | `—` | 替换后的展示值。emoji类型填写字符，image类型填写图片URL或静态资源路径。 | 系统配置 | 替换后的展示值。emoji类型填写字符，image类型填写图片URL或静态资源路径。 |
| `display_name` | `character varying(128)` | 是 | `—` | 表情展示名称，后台维护和搜索使用。 | 系统配置 | 表情展示名称，后台维护和搜索使用。 |
| `is_enabled` | `boolean` | 否 | `true` | 是否启用。关闭后前端不替换该表情。 | 系统配置 | 是否启用。关闭后前端不替换该表情。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `system_prompt_template` — Prompt 模板版本

- 用途：Prompt 模板版本。
- 生产与更新：系统设置。
- 主要消费者：对应 Agent。
- 上游：管理员维护；下游：模型调用。
- 约束：PRIMARY KEY: prompt_id；UNIQUE: prompt_scene,prompt_version。
- 索引：idx_system_prompt_template_scene、system_prompt_template_prompt_scene_prompt_version_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `prompt_id` | `bigint` | 否 | `nextval('data_asset.system_prompt_template_prompt_id_seq'::regclass)` | 提示词模板ID。系统生成。 | 系统配置 | 提示词模板ID。系统生成。 |
| `prompt_name` | `character varying(128)` | 否 | `—` | 提示词名称。面向使用者展示，例如评论用户画像提示词。 | 系统配置 | 提示词名称。面向使用者展示，例如评论用户画像提示词。 |
| `prompt_scene` | `character varying(64)` | 否 | `—` | 提示词场景。第一版使用 comment_user_profile，表示评论用户画像AI打标。 | 系统配置 | 提示词场景。第一版使用 comment_user_profile，表示评论用户画像AI打标。 |
| `prompt_version` | `character varying(128)` | 否 | `—` | 提示词版本。用于区分不同prompt实验版本，并写入画像结果表追溯。 | 系统配置 | 提示词版本。用于区分不同prompt实验版本，并写入画像结果表追溯。 |
| `prompt_content` | `text` | 否 | `—` | 提示词正文。系统会把用户ID和评论列表拼接到该模板中。 | 系统配置 | 提示词正文。系统会把用户ID和评论列表拼接到该模板中。 |
| `is_default` | `boolean` | 否 | `false` | 是否默认提示词。同一场景下默认只应有一个默认版本。 | 系统配置 | 是否默认提示词。同一场景下默认只应有一个默认版本。 |
| `is_enabled` | `boolean` | 否 | `true` | 是否启用该提示词。关闭后不作为运行候选。 | 系统配置 | 是否启用该提示词。关闭后不作为运行候选。 |
| `created_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `updated_time` | `timestamp without time zone` | 是 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |

## DB-LINEAGE 数据血缘

### `system_lineage_edge` — 业务输出级血缘关系

- 用途：业务输出级血缘关系。
- 生产与更新：血缘服务初始化/维护。
- 主要消费者：数据血缘详情。
- 上游：system_lineage_node；下游：上下游关系展示。
- 约束：FOREIGN KEY: downstream_code；FOREIGN KEY: upstream_code；PRIMARY KEY: edge_id；UNIQUE: upstream_code,downstream_code,relation_type。
- 索引：system_lineage_edge_unique。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `edge_id` | `bigint` | 否 | `nextval('data_asset.system_lineage_edge_edge_id_seq'::regclass)` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `upstream_code` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `downstream_code` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `relation_type` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `relation_description` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `is_system` | `boolean` | 否 | `false` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `created_time` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `updated_time` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
### `system_lineage_node` — 业务输出级血缘节点

- 用途：业务输出级血缘节点。
- 生产与更新：血缘服务初始化/维护。
- 主要消费者：数据血缘页面。
- 上游：系统内指标、规则、标签、总结；下游：system_lineage_edge。
- 约束：PRIMARY KEY: lineage_id；UNIQUE: lineage_code。
- 索引：system_lineage_node_lineage_code_key。

| 字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径 |
|---|---|---|---|---|---|---|
| `lineage_id` | `bigint` | 否 | `nextval('data_asset.system_lineage_node_lineage_id_seq'::regclass)` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `lineage_code` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `lineage_name` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `node_kind` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `generation_type` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `business_domain` | `text` | 否 | `—` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `business_definition` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `calculation_logic` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `implementation_ref` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `prompt_scene` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `owner` | `text` | 否 | `''::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `status` | `text` | 否 | `'active'::text` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `is_system` | `boolean` | 否 | `false` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `created_time` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |
| `updated_time` | `timestamp with time zone` | 否 | `CURRENT_TIMESTAMP` | 代码未明确说明 | 系统配置 | 代码未明确说明 |

## 关键数据关系

1. 事件主链：`ods_event_upload` → `dwd_event` → `rel_event_content` → 事件 ADS 与三个看板。
2. 内容与作者主链：`ods_content_upload` 拆分为 `dwd_content`、`dwd_author`，通过 `rel_author_content` 保留账号与作品关系。
3. 评论与画像主链：`ods_comment_upload` → `dwd_comment` → `user_profile_comment_raw` → `user_profile_comment_result` → `user_profile_comment_label_score`。
4. 报告资产链：事件或竞品数据由 Agent 工具查询，运行结果分别写入对应 `*_report_agent_run`，报告资产库读取并提供查看。
5. 竞品链：`competitor_account` → `competitor_work` → `competitor_work_insight`，共同作为竞品动态报告的确定性数据输入。
6. 血缘链：`system_lineage_node` 保存业务输出节点，`system_lineage_edge` 通过上下游 code 构成关系图。

## 实库与代码差异

- 表集合：核对时实库 36 张表与代码声明集合一致，没有仅存在于单侧的表。
- 运行时补建：`system_lineage_node`、`system_lineage_edge` 由血缘服务保障存在；各报告运行表同时有 schema 定义和运行时兼容建表逻辑。
- 字段差异：本文字段、类型、可空性和默认值以本次实库元数据为准；中文含义优先采用数据库列注释，缺少注释时明确写为“代码未明确说明”。
- 注意：文档不记录实时行数，因此不会因导入、生成报告或任务执行而立刻失效。


## 账号与会话

独立的 `ai_workspace` 由 `schema/ai_workspace.sql` 定义，初始化方式见根目录 README。以下五张表不计入 36 张业务表。

| 表 | 用途 |
|---|---|
| `users` | 登录名、显示名、部门、角色、密码哈希、账号开关与登录状态 |
| `sessions` | 登录令牌摘要、账号和过期时间 |
| `conversations` | 所有人、标题、最后更新时间及个人删除标记 |
| `agent_runs` | 使用者、会话、能力、状态、耗时、步骤和报告关联。看板摘要调用不关联聊天会话 |
| `messages` | 按执行记录保存提问、回答与展示数据。历史对话会恢复关联报告和执行进度 |
