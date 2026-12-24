# 使用指南（GUIDE）

这份指南覆盖两件事：**日常写卡上传**（每天都会用到）和**首次上传到 GitHub**（只需做一次）。

打开终端，先进入学习库目录：

```bash
cd /Users/zhangweihan/Desktop/pandababe3/pm-notebook
```

---

## 一、日常使用（3 步循环）

### 1. 新建一张空白卡片

文件名建议用英文或拼音（GitHub 链接干净），中文标题写在卡片顶部的 `title:` 里：

```bash
# 新建商业案例卡片
python3 scripts/new.py case luckin-coffee

# 新建 AI 知识/文章卡片
python3 scripts/new.py ai rag

# 新建面经记录（company 填厂牌，tags 填岗位和题型）
python3 scripts/new.py interview didi-pm-01

# 以后开始做 AI 项目时，新建过程日志
python3 scripts/new.py project my-ai-tool
```

然后用你顺手的编辑器（VS Code / Typora / Obsidian 等）打开刚生成的文件，填写内容即可。

> **标签提示**：标签写在卡片顶部的 `tags: [增长, 定价]` 里。如果要用新标签，先把它加进 `README.md` 的标签词表。面经的厂牌写在 `company:`，也要先加进词表。

### 2. 自动更新目录

写完或改完卡片后，运行：

```bash
python3 scripts/build_index.py
```

脚本会自动重新生成 `INDEX.md`。如果某张卡片漏填了标题/结论，或者用了词表外的标签，终端会给出温和提示。

### 3. 上传到 GitHub

每次想同步到 GitHub 时，依次运行这 3 条命令：

```bash
git add .
git commit -m "新增瑞幸商业案例卡片"
git push
```

- `git add .`：把你新增和修改的文件放进待提交区
- `git commit -m "说明"`：打包成一个版本，引号里写一句人话说明本次改了什么
- `git push`：推送到 GitHub 网上

---

## 二、首次上传到 GitHub（只需做一次）

本仓库已经在本地初始化过 git，并完成了首次提交。现在只需把它连到你的 GitHub 账号：

### 第 1 步：在 GitHub 网页新建空仓库

1. 登录 [github.com](https://github.com)，点右上角 **+** → **New repository**。
2. **Repository name** 填 `pm-notebook`（或你喜欢的名字）。
3. 可见性选 **Public**（方便放进简历让招聘方点开）。
4. **不要勾选** Add a README / .gitignore / license（因为本地已经有了）。
5. 点 **Create repository**，复制页面上给你的仓库地址，例如：
   `https://github.com/你的用户名/pm-notebook.git`

### 第 2 步：配置一次登录认证（二选一）

GitHub 现在不支持直接输账号密码推送，推荐用下面两种方法之一：

- **方法 A（推荐，最省事）：用 GitHub CLI 登录**
  1. 如果没装过 `gh`，先装一下：`brew install gh`
  2. 执行登录：`gh auth login`
     - 依次选：`GitHub.com` → `HTTPS` → `Yes`（用 GitHub 凭证） → `Login with a web browser`
     - 浏览器弹出来后确认授权，以后 `git push` 再也不用输密码。

- **方法 B：用 Personal Access Token（个人访问令牌）**
  1. 在 GitHub 网页点右上角头像 → **Settings** → 左侧最下方 **Developer settings** → **Personal access tokens** → **Tokens (classic)** → **Generate new token (classic)**。
  2. Note 填 `mac-git`，勾选 **repo**，点生成，**立刻复制保存**那串 `ghp_...` 字符（关掉页面就看不到了）。
  3. 下面执行 `git push` 时，Username 填你的 GitHub 用户名，Password 粘贴这串 Token（粘贴时屏幕不显示字符，直接回车即可）。

### 第 3 步：关联远程仓库并首次推送

把下面第一行的地址换成你刚才复制的地址：

```bash
git remote add origin https://github.com/你的用户名/pm-notebook.git
git branch -M main
git push -u origin main
```

推送成功后，刷新 GitHub 网页就能看到整个学习库。之后日常只需执行 `git add .` → `git commit -m "..."` → `git push`。

---

## 三、常用查看命令与报错速查

```bash
git status          # 看当前改了哪些文件（随时可敲，不改变任何东西）
git log --oneline   # 看历史提交记录
```

| 常见提示 / 问题 | 原因与处理 |
|---|---|
| `nothing to commit, working tree clean` | 所有改动都已经提交过了，不用管。 |
| `Permission denied` / `Authentication failed` | 登录认证没配好或 Token 过期，重新跑一次 `gh auth login` 或更新 Token。 |
| `rejected ... fetch first` | 网上仓库有你在网页上直接改过的内容。先运行 `git pull --rebase`，再 `git push`。 |
| `INDEX.md` 里没出现新卡片 | 忘了运行 `python3 scripts/build_index.py`，运行后再 `git add .` 提交即可。 |
| 想改仓库里某张卡的文件名 | 直接重命名文件，再运行 `python3 scripts/build_index.py` 重新生成目录。 |
| 提示 `[未收录厂牌]` | 面经的 `company` 写了词表里没有的公司：先加进 `README.md` 词表的「面经 · 厂牌」分组，再重新运行 `build_index.py`。 |
