# 组织架构管理系统

前后端分离：`org_frontend`（Vue 3 + Vite，5173） / `org_backend`（Django 4 + DRF，8000），数据库 MySQL。

## 本地启动

### 后端

```powershell
cd org_backend
python -m venv .venv
.\.venv\Scripts\pip install django djangorestframework djangorestframework-simplejwt django-cors-headers django-filter drf-spectacular Pillow openpyxl pymysql
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 8000
```

可选初始化：`seed_init`、`sync_permissions`、`seed_configs`

### 前端

```powershell
cd org_frontend
pnpm install
pnpm dev
```

访问：http://localhost:5173/

## 环境变量

见仓库根目录 `.env.example`，敏感信息只放本机，不要提交 Git。

## 版本管理（Git）

| 操作 | 命令 |
|------|------|
| 保存当前进度 | `git add .` → `git commit -m "说明"` → `git push` |
| 查看历史 | `git log --oneline` |
| 回到某版本（仅本地） | `git checkout <commit>` 或 `git reset --hard <commit>` |
| 打里程碑 | `git tag -a v1.0.0 -m "说明"` → `git push origin v1.0.0` |

**MySQL 数据不在 Git 里**，需单独备份：

```powershell
mysqldump -u root -p org_module > backup_org_module_YYYYMMDD.sql
```

## 目录说明

- `org_frontend/src` — 前端页面与路由
- `org_backend/org_module` — 业务模型、接口、权限
- `org_backend/org_module/migrations` — 数据库结构变更（需提交）

## 设计文档

| 文档 | 说明 |
|------|------|
| [组织架构模块设计方案.md](组织架构模块设计方案.md) | 主系统总体设计（v3.0） |
| [第二模块-NL2SQL智能分析设计方案.md](第二模块-NL2SQL智能分析设计方案.md) | 第二模块 NL2SQL 智能分析（v2.0 独立设计文档） |
| [docs/GIT-工作流.md](docs/GIT-工作流.md) | Git 提交、备份与协作说明 |

NL2SQL 模块初始化：`python manage.py seed_nl2sql`（菜单、权限、演示数据源）→ `python manage.py seed_db_analysis`（业务库 `db_analysis`）
