# Git 最佳可行工作流（本仓库）

## 1. 一次性准备

1. 安装 [Git for Windows](https://git-scm.com/download/win)，重启终端后执行 `git --version`。
2. 配置身份（一次即可）：

```powershell
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"
```

3. 在 **Gitee 或 GitHub 创建私有空仓库**（不要勾选自动生成 README，避免 push 冲突）。

## 2. 首次纳入版本库

在 `e:\zz` 执行：

```powershell
cd e:\zz
git init
git add .
git status
# 确认列表中没有 .venv、node_modules、.env、media、dist
git commit -m "初始提交：组织架构管理系统前后端"
git branch -M main
git remote add origin https://gitee.com/你的用户名/org-mgmt.git
git push -u origin main
```

## 3. 日常习惯（最重要）

- **小步提交**：每完成一个功能点就 commit，说明写「做了什么」。
- **先 pull 再改**（多人协作时）：`git pull` → 改代码 → `git add .` → `git commit` → `git push`。
- **大版本打标签**：上线前 `git tag -a v1.0.0 -m "权限加固版"`，`git push origin v1.0.0`。

## 4. 回退怎么选

| 场景 | 推荐做法 |
|------|----------|
| 只想撤销未提交的修改 | Cursor 源代码管理里「放弃更改」，或 `git restore <文件>` |
| 撤销最近一次提交，保留文件 | `git reset --soft HEAD~1` |
| 回到某个旧版本（本机、未 push） | `git log --oneline` 查 id → `git reset --hard <id>` |
| 已 push 到远程，要「反做」某次提交 | `git revert <commit-id>`（安全，不改历史） |
| 查看旧代码但不改分支 | `git checkout <tag或commit>`，看完 `git checkout main` |

**不要**对 `main` 使用 `git push --force`，除非只有你一人用仓且明确知道后果。

## 5. 与数据库的关系

- Git 只保存**代码**和**迁移文件**。
- 回退代码后若表结构不一致：在后端目录执行 `python manage.py migrate`。
- 业务数据回退靠 **mysqldump 备份**，与 Git 分开做。

## 6. 分支（可选，功能变多时用）

```powershell
git checkout -b feature/忘记密码
# ... 开发 ...
git checkout main
git merge feature/忘记密码
git push
```

功能试验失败可直接删分支，不影响 `main`。
