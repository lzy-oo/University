# NL2SQL 分析模块设计方案（第二模块）

> 版本：**v2.0**  
> 最后更新：**2026-06-08**  
> 状态：**阶段 A～C 已落地**（MVP + `db_analysis` 业务库 + LLM-2 分析结论 + Markdown 导出）  
> 宿主系统：组织架构管理系统（`org_backend` + `org_frontend`）  
> 关联文档：[组织架构模块设计方案.md](组织架构模块设计方案.md) §1.4.7、[系统功能说明书.md](docs/系统功能说明书.md)  
> 参考界面：企业智能分析平台 — NL2SQL 分析（模型配置 / 数据源 / 自然语言查询 / 图表与分析结论）

---

## 目录

1. [模块定位与平台关系](#1-模块定位与平台关系)
2. [目标与范围](#2-目标与范围)
3. [双库架构：组织库 vs 业务分析库](#3-双库架构组织库-vs-业务分析库)
4. [总体技术架构](#4-总体技术架构)
5. [大模型配置：本地与远程](#5-大模型配置本地与远程)
6. [功能模块设计](#6-功能模块设计)
7. [数据库设计](#7-数据库设计)
8. [核心流程（NL2SQL）](#8-核心流程nl2sql)
9. [API 与权限](#9-api-与权限)
10. [前端设计](#10-前端设计)
11. [安全与审计](#11-安全与审计)
12. [分阶段实施计划](#12-分阶段实施计划)
13. [新手 FAQ 与配置速查](#13-新手-faq-与配置速查)
14. [附录](#14-附录)

---

## 1. 模块定位与平台关系

### 1.1 在企业级数字分析平台中的位置

大型企业级数字分析平台通常包含多个模块，**第二模块与第三模块在业务上紧密相关，但技术实现分离**：

| 模块 | 名称 | 数据形态 | 核心技术 | 本仓库状态 |
|------|------|----------|----------|------------|
| **第一模块** | 组织架构管理 | 系统元数据 | RBAC、JWT、部门树 | ✅ 已实现（`org_module`） |
| **第二模块** | **关系型数据库智能分析（NL2SQL）** | 结构化业务表 | 自然语言 → SQL → 执行 → 图表/报告 | ✅ MVP 已实现 |
| **第三模块** | 文档智能分析（RAG） | Excel/PDF/Word | 向量检索 + 生成 | ⏳ 未实现（侧栏「RAG 知识库」为后续） |

### 1.2 第二模块业务目标（对照需求图）

用**生成式大模型**辅助分析**关系型数据库**中的数据：

1. 用户用**自然语言**提问  
2. 大模型将问题转为 **SQL**  
3. 系统在受控环境中**执行 SQL** 取数  
4. 对结果进行**可视化**（表格、柱状/折线/饼图等）  
5. （v2.0 规划）生成**分析结论文本**（AI 分析师报告）  

传统方式要求分析人员精通 SQL + Excel；本模块降低门槛，**业务人员用中文提问即可查数**。

### 1.3 侧栏主菜单（对照参考图二）

```
NL2SQL分析（目录 path: nl2sql）
├── 自然语言查询    nl2sql/query        ← 核心交互页
├── 数据源管理      nl2sql/datasource   ← 连接 MySQL 业务库
├── 模型配置        nl2sql/model        ← 远程 API / 本地 Ollama
└── 查询历史        nl2sql/history      ← 收藏、导出、重跑

> 语义配置、看板管理、审计规则 UI 已暂缓，种子数据与内置安全规则仍保留在后台。
```

初始化命令：`python manage.py seed_nl2sql`

---

## 2. 目标与范围

### 2.1 已实现能力（v1.1 落地）

| 子功能 | 菜单 | 状态 |
|--------|------|------|
| 数据源管理 | 数据源管理 | ✅ CRUD、测试连接、表结构、表白名单 |
| 模型配置 | 模型配置 | ✅ 远程/本地、测试、默认模型、Key 加密 |
| 自然语言查询 | 自然语言查询 | ✅ NL→SQL→执行→表格/图表 |
| 查询历史 | 查询历史 | ✅ 分页、收藏 |
| 语义配置 | 语义配置 | ✅ |
| 看板管理 | 看板管理 | ✅ |
| 审计规则 | 审计规则 | ✅ |

### 2.2 v2.0 规划增强

| 项 | 说明 | 优先级 |
|----|------|--------|
| **分析结论（LLM-2）** | SQL 执行后再调大模型生成文字分析报告 | ✅ |
| **建议追问** | 根据结果推荐后续问题 chips | ✅ |
| **导出 Markdown/JSON/Excel** | 对齐参考图底部导出按钮 | ✅ |
| **独立业务库 `db_analysis`** | 销售/员工等演示表，与 `org_module` 分离 | ✅ `seed_db_analysis` |
| **DeepSeek / OpenAI 提供商预设** | 模型配置表单一键填充 api_base | ✅ |
| **流式输出** | OpenAI SSE / Ollama stream | P2 |

### 2.3 非目标

- 多租户独立数仓、跨库 JOIN  
- 写入型 SQL（INSERT/UPDATE/DELETE）  
- 自研大模型训练  
- 第三模块 RAG（独立后续文档）  

---

## 3. 双库架构：组织库 vs 业务分析库

> **新手必读**：模型配置管「大模型」；数据源管「数据库」。二者「本地/远程」含义不同，勿混淆。

### 3.1 两个库的职责

```
┌─────────────────────────┐       ┌─────────────────────────┐
│  org_module             │       │  db_analysis            │
│  （组织架构 / 系统库）    │       │  （业务分析库）          │
├─────────────────────────┤       ├─────────────────────────┤
│ Django ORM 读写          │       │ 仅 NL2SQL 只读 SELECT    │
│ 用户、角色、部门、菜单    │       │ 员工、订单、销售、产品…   │
│ NL2SQL 配置表也存于此    │       │ 供自然语言查业务数据      │
│ sys_user, sys_role…     │       │ employee, sales_order…  │
└─────────────────────────┘       └─────────────────────────┘
         ↑                                    ↑
   settings.DATABASES                  数据源管理里配置
```

| 库 | 谁连接 | 用途 |
|----|--------|------|
| **org_module** | Django 应用 | 系统运行、权限、NL2SQL 元数据（`nl2sql_*` 表） |
| **db_analysis**（推荐新建） | `schema_service` PyMySQL | 被查询的业务数据 |

### 3.2 阶段策略（新手路线）

| 阶段 | 是否新建 `db_analysis` | 说明 |
|------|------------------------|------|
| **学习 / 演示** | **必须** | 执行 `seed_db_analysis`，使用 `db_analysis` 业务库 |
| **生产环境** | **必须分离** | **禁止**将 `org_module` 配为分析数据源；NL2SQL 使用只读账号 `nl2sql_ro` 连接业务库 |

### 3.3 演示数据源（当前种子）

`seed_nl2sql` 自动创建：

| 项 | 值 |
|----|-----|
| 名称 | 本系统库（演示） |
| 库名 | 与 Django 默认库相同（`org_module`） |
| 表白名单 | `sys_user`, `sys_department`, `sys_role`, `sys_log`, `sys_config` |
| 语义别名 | 用户、部门、角色、操作日志等中文说明 |

**局限**：无销售、订单等业务表，无法演示参考图中的「员工业绩」类问题 → 需 `db_analysis`。

### 3.4 推荐：业务分析库 `db_analysis` 建库要点

```sql
CREATE DATABASE db_analysis DEFAULT CHARSET utf8mb4;

CREATE USER 'nl2sql_ro'@'%' IDENTIFIED BY '强密码';
GRANT SELECT ON db_analysis.* TO 'nl2sql_ro'@'%';
```

**数据源管理**中新增：

| 字段 | 示例 |
|------|------|
| 名称 | 本地业务库 |
| 主机 | localhost |
| 端口 | 3306 |
| 库名 | **db_analysis** |
| 用户 | nl2sql_ro |
| 表白名单 | employee, sales_order, product, customer（按实际表） |

**注意**：无需修改 Django `DATABASES`；业务库由 `schema_service._connect_ds()` 独立连接。

### 3.5 业务分析库演示表（建议）

| 表 | 用途 |
|----|------|
| `employee` | 员工（id, name, dept, position, salary, hire_date） |
| `sales_order` | 销售订单（employee_id, amount, order_date, product_id） |
| `product` | 产品（name, category） |
| `customer` | 客户 |

示例问题：「分析销售额最好的两名员工」「统计 2024 年各月销售额趋势」。

---

## 4. 总体技术架构

```
┌─────────────────────────────────────────────────────────────────┐
│  org_frontend                                                    │
│  配置：模型 / 数据源 / 语义 / 审计                                │
│  交互：自然语言查询（左历史 + 右对话/图表/分析报告）               │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS JSON  /api/nl2sql/*
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  org_backend / org_module                                        │
│  API      nl2sql_*_view.py（JWT + nl2sql:* 权限）                │
│  编排     nl2sql_service.py                                      │
│  LLM      llm_adapter.py（OpenAI 兼容 / Ollama）                  │
│  元数据   schema_service.py（information_schema + 语义）          │
│  安全     sql_guard.py + nl2sql_audit_rule                        │
│  存储     nl2sql_model / nl2sql_datasource / history（在 org_module）│
└──────────────┬──────────────────────────────┬───────────────────┘
               │                              │
               ▼                              ▼
    ┌──────────────────┐          ┌──────────────────┐
    │ LLM 服务          │          │ 业务 MySQL        │
    │ DeepSeek/OpenAI   │          │ db_analysis 等    │
    │ 或 Ollama 本地    │          │ 只读 + 白名单      │
    └──────────────────┘          └──────────────────┘
```

### 4.1 设计原则

| 原则 | 说明 |
|------|------|
| 出站调用 | 仅**后端**访问 LLM 与外部库；前端不持有 API Key |
| 协议分离 | 远程用 OpenAI Chat Completions；本地 Ollama 用 `/api/chat` |
| 执行隔离 | SQL 必须经 `sql_guard` 通过后才执行 |
| 密钥加密 | `NL2SQL_ENCRYPTION_KEY` 与 `SECRET_KEY` 解耦 |
| 默认拒绝 | 无表白名单或不在白名单内的表禁止查询 |

### 4.2 代码模块索引

| 文件 | 职责 |
|------|------|
| `llm_adapter.py` | 远程 OpenAI 兼容、本地 Ollama；`generate_sql`、`test_model_connection` |
| `schema_service.py` | PyMySQL 连接数据源、拉 schema、执行 SELECT |
| `sql_guard.py` | 仅 SELECT、表白名单、LIMIT |
| `nl2sql_service.py` | 查询编排、写 history |
| `nl2sql_crypto.py` | API Key / 数据源密码加密 |
| `seed_nl2sql.py` | 菜单、权限、演示数据源 |

---

## 5. 大模型配置：本地与远程

> 本节解答：模型配置里「本地」与「远程」的区别；有 DeepSeek API、无 Ollama 时如何配置。

### 5.1 概念区分（易混淆点）

| 配置页 | 连接对象 | 「本地/远程」指什么 |
|--------|----------|---------------------|
| **模型配置** | **大模型（LLM）** | 云端 API vs 本机 Ollama |
| **数据源管理** | **MySQL 数据库** | 本机 MySQL vs 远程服务器 MySQL |

二者可任意组合，例如：远程 DeepSeek + 本地 `db_analysis`。

### 5.2 远程 API（provider = `remote`）

**含义**：模型在云服务上，后端通过 **HTTPS** 调用厂商接口。

```
后端 ──HTTPS──▶ api.deepseek.com / api.openai.com / 百炼兼容地址
           Authorization: Bearer {API Key}
```

| 项 | 说明 |
|----|------|
| 协议 | **OpenAI Chat Completions** 兼容格式 |
| 端点 | `POST {api_base}/chat/completions` |
| 认证 | `Authorization: Bearer {api_key}` |
| API Key | **必填**，加密存入 `nl2sql_model.api_key_enc`，接口不回显 |
| 代码实现 | `llm_adapter._openai_chat()`；`api_base` 可自动补 `/v1` |

**适用厂商**：OpenAI、**DeepSeek**、阿里百炼（兼容模式）、DeepSeek、通义、千帆等（均填兼容地址）。

#### DeepSeek 推荐配置（无 Ollama 时首选）

| 字段 | 值 |
|------|-----|
| 配置名称 | DeepSeek-Chat |
| 提供商 | **远程 API**（`remote`） |
| 模型名称 | `deepseek-chat`（推理可用 `deepseek-reasoner`） |
| API 地址 | `https://api.deepseek.com` 或 `https://api.deepseek.com/v1` |
| API Key | DeepSeek 控制台 Key（`sk-...`） |
| 温度 | `0.1`（生成 SQL 宜低） |
| Max Token | `2000` |
| 默认模型 | 是 |

保存后点击 **测试**；失败常见原因：Key 错误、余额不足、网络超时。

### 5.3 本地 Ollama（provider = `ollama`）

**含义**：模型运行在本机或内网，通过 [Ollama](https://ollama.com) 提供服务。

```
后端 ──HTTP──▶ http://localhost:11434/api/chat
           一般无需 API Key
```

| 项 | 说明 |
|----|------|
| 协议 | Ollama 自有 JSON API（**非** OpenAI `/v1`） |
| 端点 | `POST {api_base}/api/chat` |
| API Key | 通常留空 |
| 前置条件 | 安装 Ollama + `ollama pull 模型名` |
| 代码实现 | `llm_adapter._ollama_chat()` |

**优点**：免费、数据不出本机、断网可用（模型已下载）  
**缺点**：占内存/显卡；需自行运维

### 5.4 对照表

| 对比项 | 远程 API | 本地 Ollama |
|--------|----------|-------------|
| 模型位置 | 云端 | 本机/内网 |
| 典型地址 | `https://api.deepseek.com/v1` | `http://localhost:11434` |
| API Key | 需要 | 通常不需要 |
| 费用 | 按量计费 | 耗本机资源 |
| 无 Ollama 能否用 | ✅ 仅用远程即可 | ❌ 需安装 Ollama |

### 5.5 网络与代理

| 环境变量 | 用途 |
|----------|------|
| `NL2SQL_ENCRYPTION_KEY` | 加密 API Key 与数据源密码（生产必设） |
| `HTTPS_PROXY` / `HTTP_PROXY` | 国内访问 OpenAI 等外网 API 时代理 |
| `NL2SQL_MAX_ROWS` | 默认 500 |
| `NL2SQL_QUERY_TIMEOUT_SEC` | 默认 10 |

后端发起 LLM 请求；浏览器不直连大模型。

### 5.6 与「AI 小助手」区别

| 维度 | AI 小助手 | NL2SQL 分析 |
|------|-----------|-------------|
| 权限 | `ai:use` | `nl2sql:*` |
| 数据 | 系统使用说明 | 业务数据源 |
| 输出 | 文本 | SQL + 数据 + 图表 +（规划）分析报告 |
| 模型来源 | 环境变量或内置指引 | **模型配置表** `nl2sql_model` |

---

## 6. 功能模块设计

### 6.1 模型配置

**页面**：`nl2sql/model` → `ModelList.vue`

| 能力 | 说明 |
|------|------|
| 列表 | 提供商标签、模型名、API 地址、温度、Max Token、默认、状态 |
| 新增/编辑 | 远程 / Ollama；Key 留空表示不修改 |
| 测试 | `POST .../model/{id}/test/` 发 ping |
| 设为默认 | 同 `model_purpose=chat` 仅一个默认 |

### 6.2 数据源管理

**页面**：`nl2sql/datasource` → `DataSourceList.vue`

| 能力 | 说明 |
|------|------|
| CRUD | 名称、MySQL 主机/端口/库/用户/密码（加密） |
| 测试连接 | `SELECT 1` |
| 表结构 | `GET .../tables/` 同步 information_schema |
| 表白名单 | JSON 数组；**生产强制配置** |
| 连接实现 | `schema_service._connect_ds()` PyMySQL |

### 6.3 自然语言查询（核心）

**页面**：`nl2sql/query` → `Nl2sqlQuery.vue`

**布局（对照参考图）**

```
┌────────────────────────────────────────────────────────────┐
│ 查询配置：数据源 [▼]  大模型 [▼]  图表类型 [▼]                │
├──────────────┬─────────────────────────────────────────────┤
│ 查询历史      │  对话区                                      │
│ · 问题/状态   │  · 用户问题                                  │
│ · 收藏筛选    │  · 生成 SQL（可复制）                         │
│              │  · 表格 / ECharts 图表                       │
│              │  · 【规划】分析结论、建议追问、导出              │
├──────────────┴─────────────────────────────────────────────┤
│ [请输入您的问题...]                              [发送]      │
└────────────────────────────────────────────────────────────┘
```

**图表类型**：`bar` 柱状、`line` 折线、`pie` 饼图、`table` 表格。

### 6.4 语义配置

为表/字段配置中文别名与描述，注入 LLM system prompt，显著提升 SQL 准确率。

### 6.5 查询历史、看板、审计

- **历史**：按用户分页；成功/失败、耗时、SQL、结果预览  
- **看板**：将查询固化为仪表盘 Widget  
- **审计**：默认规则禁系统库、敏感字段、行数 500 上限  

---

## 7. 数据库设计

### 7.1 NL2SQL 元数据表（存放在 `org_module`）

| 表 | 说明 |
|----|------|
| `nl2sql_model` | 大模型配置 |
| `nl2sql_datasource` | 数据源连接 |
| `nl2sql_semantic` | 语义别名 |
| `nl2sql_query_history` | 查询历史 |
| `nl2sql_audit_rule` | 审计规则 |
| `nl2sql_board_widget` | 看板卡片 |

迁移：`0007_nl2sql` 及后续。

### 7.2 `nl2sql_model` 字段

```text
model_name, provider(remote|ollama), api_base, api_key_enc,
model_purpose(chat|embedding), temperature, max_tokens,
is_default, status, remark
```

### 7.3 `nl2sql_datasource` 字段

```text
ds_name, db_type(mysql), host, port, database_name,
username, password_enc, table_whitelist(json),
status, last_test_at, last_test_ok, create_by
```

---

## 8. 核心流程（NL2SQL）

### 8.1 当前已实现流程（单阶段 LLM）

```mermaid
sequenceDiagram
  participant U as 用户
  participant F as 前端
  participant API as query/execute
  participant S as nl2sql_service
  participant L as LLM-1 Text2SQL
  participant G as sql_guard
  participant DB as 数据源

  U->>F: 选数据源+模型+图表，输入问题
  F->>API: POST execute
  API->>S: 鉴权 nl2sql:run
  S->>S: build_schema_text + 语义
  S->>L: generate_sql (OpenAI/Ollama)
  L-->>S: SQL 文本
  S->>G: 白名单 + SELECT only + LIMIT
  G->>DB: execute_select (PyMySQL)
  DB-->>S: rows
  S-->>F: sql + columns + rows + chartType
  S->>S: 写入 query_history
```

### 8.2 v2.0 规划：两阶段 LLM（对齐参考图「分析结论」）

```
用户提问
    → LLM-1：自然语言 → SQL（temperature=0.1）
    → sql_guard → 执行查询
    → LLM-2：问题 + 结果摘要 → 分析结论文本（temperature=0.3～0.5）
    → 返回：sql + 表格 + 图表 + analysis + suggestFollowups
```

| 阶段 | 输入 | 输出 |
|------|------|------|
| LLM-1 | schema + 语义 + 问题 | `SELECT ... LIMIT n` |
| LLM-2 | 原问题 + 前 50 行 JSON | 中文分析结论、建议追问 |

LLM-2 失败时不阻断主流程，仍返回表格数据。

### 8.3 SQL 守卫（必须）

| 规则 | 实现 |
|------|------|
| 仅 SELECT | `sql_guard.py` |
| 禁止多语句 | 拒绝 `;` |
| 表白名单 | 解析 SQL 表名与 `table_whitelist` 比对 |
| 行数上限 | 默认 500；审计规则可覆盖 |
| 超时 | `NL2SQL_QUERY_TIMEOUT_SEC` |

### 8.4 Prompt 要点（LLM-1）

```text
你是 MySQL 8 专家。根据库表结构与语义，仅生成一条 SELECT。
- 只使用提供的表与字段
- 必须 LIMIT ≤ {max_rows}
- 只输出 SQL，用 ```sql 包裹
```

---

## 9. API 与权限

路由前缀：`/api/nl2sql/`

### 9.1 主要接口

| 资源 | 关键动作 | 权限 |
|------|----------|------|
| model | CRUD、test、set-default | `nl2sql:model` |
| datasource | CRUD、test、tables | `nl2sql:ds` |
| query | execute | `nl2sql:run` |
| query/history | 列表、favorite、export | `nl2sql:view` / `nl2sql:export` |
| semantic | CRUD | `nl2sql:semantic` |
| board | CRUD | `nl2sql:board` |
| audit | CRUD | `nl2sql:audit` |

### 9.2 权限种子

```text
nl2sql:view, nl2sql:run, nl2sql:export,
nl2sql:model, nl2sql:ds, nl2sql:semantic,
nl2sql:board, nl2sql:audit
```

角色：`data_analyst` 默认拥有全部 `nl2sql:*`；执行 `seed_dept_roles` + `seed_nl2sql`。

### 9.3 execute 请求/响应

**请求**

```json
{
  "datasourceId": 1,
  "modelId": 2,
  "question": "统计各部门的用户数量",
  "chartType": "bar"
}
```

**响应（当前）**

```json
{
  "code": 200,
  "data": {
    "sql": "SELECT ... LIMIT 100",
    "columns": ["dept_name", "cnt"],
    "rows": [["研发", 5]],
    "chartType": "bar",
    "rowCount": 1,
    "durationMs": 128,
    "historyId": 1001
  }
}
```

**响应（v2.0 规划追加字段）**

```json
{
  "analysis": "分析结论：研发部门用户最多…",
  "suggestFollowups": ["查看禁用用户数量", "按角色统计"]
}
```

---

## 10. 前端设计

### 10.1 文件结构（已实现）

```text
org_frontend/src/
├── api/nl2sql.ts
├── types/nl2sql.ts
├── views/nl2sql/
│   ├── Nl2sqlQuery.vue
│   ├── ModelList.vue
│   ├── DataSourceList.vue
│   ├── QueryHistory.vue
│   ├── SemanticConfig.vue
│   ├── BoardManage.vue
│   └── AuditRuleList.vue
└── components/nl2sql/
    ├── ResultChart.vue
    └── BoardWidgetCard.vue
```

### 10.2 自然语言查询页要点

- 顶部：数据源、大模型、图表类型三下拉  
- 左侧：查询历史（全部/收藏）  
- 右侧：对话气泡 + SQL 块 + `ResultChart` + 表格  
- 底部：Enter 发送  

**注意**：界面所选数据源/模型 ID 须与 execute 请求一致，避免展示与执行环境不一致。

---

## 11. 安全与审计

| 风险 | 对策 |
|------|------|
| SQL 注入 / 删库 | 只读账号 + 仅 SELECT + 表白名单 |
| 越权查系统表 | 生产使用 `db_analysis`；演示白名单限制 |
| API Key 泄露 | `nl2sql_crypto` 加密；日志脱敏 |
| LLM 幻觉表名 | schema 白名单 + SQL 表名解析 |
| 大结果集 | LIMIT + history 仅存前 50 行 preview |
| 操作追溯 | `nl2sql_query_history` + `SysLog` |

**数据源账号**：独立 `nl2sql_ro`，仅 `SELECT`；禁止 root。

---

## 12. 分阶段实施计划

### 阶段 A：已完成（MVP）

- 菜单七子项、权限、模型/数据源/查询/历史/语义/看板/审计  
- `llm_adapter` 远程 + Ollama  
- 演示数据源「本系统库」  

### 阶段 B：当前推荐（1～2 周）

| 项 | 交付 |
|----|------|
| 业务库 | 创建 `db_analysis` + 演示表 + 只读用户 |
| 模型 | 配置 **DeepSeek** 远程 API 并测试通过 |
| 语义 | 为业务表配置中文别名 |
| 文档 | 本 v2.0 设计文档 + 功能说明书 NL2SQL 章节 |

### 阶段 C：体验对齐参考图（1～2 周）

- LLM-2 分析结论 + 建议追问  
- 导出 Markdown / JSON / Excel  
- 查询配置 localStorage 记忆  

### 阶段 D：企业增强（可选）

- 数据源按角色授权  
- 流式 SSE 输出  
- 连接池、异步长查询  
- 与第三模块 RAG 的菜单并列  

---

## 13. 新手 FAQ 与配置速查

### Q1：没有 Ollama，只有 DeepSeek API 能用吗？

**能。** 模型配置选 **远程 API**，填 DeepSeek 地址和 Key，无需安装 Ollama。

### Q2：要不要新建业务分析数据库？

- **学习阶段**：可先用「本系统库（演示）」  
- **完成模块二**：**建议新建 `db_analysis`**，与 `org_module` 分离  

### Q3：NL2SQL 配置表存在哪个库？

存在 **org_module**（`nl2sql_model` 等）；被查询的业务数据在 **数据源指向的库**。

### Q4：Django 数据库配置要改吗？

**不用。** Django 仍连 `org_module`；业务库仅在「数据源管理」配置。

### Q5：模型测试失败怎么办？

| 现象 | 排查 |
|------|------|
| 401 | API Key 错误或过期 |
| 连接超时 | 网络、代理 `HTTPS_PROXY` |
| 404 | api_base 地址错误 |
| Ollama 连接拒绝 | 未安装或未启动 Ollama（可改用 DeepSeek 远程） |

### Q6：初始化命令

```powershell
cd e:\zz\org_backend
.\.venv\Scripts\python.exe manage.py sync_permissions
.\.venv\Scripts\python.exe manage.py seed_nl2sql
.\.venv\Scripts\python.exe manage.py seed_dept_roles
```

给用户分配 `data_analyst` 或 `super_admin` 角色后，重新登录访问 NL2SQL 菜单。

---

## 14. 附录

### 附录 A：菜单种子（与代码一致）

见 `org_module/management/commands/seed_nl2sql.py` 中 `NL2SQL_MENUS`。

### 附录 B：本系统库演示问题

| 问题 | 能力 |
|------|------|
| 统计各部门的用户数量 | GROUP BY 部门 |
| 查询启用状态的用户 | status 过滤 |
| 统计各角色的用户数量 | 用户-角色关联 |
| 最近 7 天每日操作日志条数 | sys_log 按日聚合 |

### 附录 C：业务库演示问题（需 `db_analysis`）

| 问题 | 能力 |
|------|------|
| 销售额最高的两名员工 | ORDER BY + LIMIT |
| 2024 年各月销售额趋势 | 日期聚合 |
| 各产品类别销量占比 | GROUP BY category |

### 附录 D：变更日志

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-06-05 | 初版设计 |
| v1.1 | 2026-06-05 | P0～P2 落地：看板、审计、sql_guard |
| **v2.0** | **2026-06-08** | **对照今日对话修订**：明确第二模块平台定位；双库架构（org_module vs db_analysis）；大模型本地/远程详解；DeepSeek 配置速查；两阶段 LLM 规划；新手 FAQ；实施路线 B/C |
| **v2.1** | **2026-06-04** | **阶段 B/C 落地**：`seed_db_analysis` 业务库；`generate_analysis` LLM-2；分析结论/建议追问/Markdown 导出；查询配置 localStorage；DeepSeek/Ollama 预设 |

---

> **文档说明**：本文件为第二模块**独立设计文档**（权威版本）；实现细节以 `org_backend/org_module/` 下 `llm_adapter.py`、`nl2sql_service.py`、`schema_service.py` 为准；用户操作见 [系统功能说明书.md](docs/系统功能说明书.md) NL2SQL 章节。  
> **初始化**：`python manage.py seed_nl2sql` → `python manage.py seed_db_analysis` → 模型配置填写 DeepSeek API Key。
