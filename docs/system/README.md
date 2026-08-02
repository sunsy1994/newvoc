# AutoVOC 系统文档

> 核对日期：2026-08-02
> 基线：`codex/system-documentation` 分支，以当日 PostgreSQL 元数据和仓库代码为证据。后续结构或功能变化应同步更新本文档。

本目录面向产品、研发、测试和后续维护人员，记录当前系统已经落地的数据结构与功能边界。文档依据数据库定义、运行代码和页面入口交叉核对，不以演示数据推断业务能力。

## 文档入口

- [数据库表字典](database-dictionary.md)：字段级口径、生产方式、上下游关系与数据库差异。
- [系统功能说明](functional-overview.md)：页面、业务模块、接口依赖和四类 AI 能力。

## 数据索引

- `DB-OVERVIEW`：数据库总览
- `DB-ODS`：原始上传层
- `DB-DWD`：标准明细层
- `DB-REL`：业务关系层
- `DB-ADS`：事件分析层
- `DB-TASK`：导入、计算与质量任务
- `DB-COMPETITOR`：竞品数据
- `DB-PROFILE`：用户画像
- `DB-AI`：AI 与报告运行资产
- `DB-SYSTEM`：系统配置
- `DB-LINEAGE`：数据血缘

## 功能索引

- `FN-HOME`：首页与 AI 工作区
- `FN-VOC-MARKET`、`FN-VOC-PRODUCT`、`FN-VOC-SALES`：三类事件看板
- `FN-ASSET`：资产库
- `FN-COMPETITOR`：竞品库
- `FN-PROFILE`：画像库
- `FN-TASK`：任务中心
- `FN-SYSTEM`：系统设置
- `AI-DATA`、`AI-QA`、`AI-REPORT`、`AI-INSIGHT`：四类 AI 能力

业务流程图、功能流程图和数据流程图将作为后续独立任务交付；本次不创建空占位文件。
