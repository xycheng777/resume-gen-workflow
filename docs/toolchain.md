# 工具链、插件清单与环境配置

> 对应个人大作业「任务一：工具链集成及自动化程度（15%）」。
> 说明本仓库实际使用的工具、版本、配置方式，以及它们之间靠什么衔接、哪些步骤自动执行、哪些保留人工。

## 1. 工具与插件清单

| 工具 / 插件 | 版本 | 在本工作流中的用途 | 对应阶段 | 关键配置 / 说明 |
|---|---|---|---|---|
| Git | 2.55.0（Windows） | 本地版本管理、分支、提交、打 tag | ③④⑦ | `.gitattributes` 全仓库统一 LF；提交信息用 Conventional Commits |
| GitHub（Issues / PR / Actions / Releases） | 云端 | 需求规约、代码审查、合并门禁、CI、发布 | ①④⑥⑦ | 空仓库起步；`main` 开启分支保护 |
| Python | 3.13.14（本机）／3.12（CI 矩阵） | 运行与测试语言 | ③⑤⑥ | 运行时只用标准库；`pyproject.toml` 中 `requires-python = ">=3.12"` |
| venv | 标准库 | 隔离测试依赖 | ③⑤ | `.venv/` 已被 `.gitignore` 忽略，不入库 |
| pip | 自带 | 安装开发依赖 | ③⑤ | 只安装 `requirements.txt` 里的 `pytest>=8.0` |
| pytest | 9.2.0 | 单元测试与 CLI 集成测试 | ③⑤⑥ | `[tool.pytest.ini_options]` 指定 `pythonpath = ["src"]`、`testpaths = ["tests"]` |
| GitHub Actions | 云端 | 自动运行测试、拦截不绿的 PR | ⑥ | `.github/workflows/ci.yml` |
| `actions/checkout@v4`、`actions/setup-python@v5` | v4 / v5 | CI 中拉取代码、安装 Python | ⑥ | 矩阵 `python-version: ["3.12", "3.13"]` |
| AI 编码助手（WorkBuddy） | — | 起草需求、设计、代码、测试、文档初稿 | ①②③⑤⑦ | 受 `prompt_contract.md` 约束；**不执行 git 写操作** |
| 模板类"插件"（仓库内文件） | — | PR 模板、issue 模板、禁止提交清单 | ④⑥ | `.github/pull_request_template.md`、`.gitignore`、`.gitattributes` |

> 本机没有安装 VS Code Copilot 扩展，也没有把小组的 FlowKit 平台纳入个人仓库的工具链；个人流程中 AI 只以"编码助手"角色出现，**它的输出必须经过同一套人审 + 测试 + CI**，见 `prompt_contract.md`。

## 2. 环境配置（照抄可复现）

前置：Git、Python ≥ 3.12。

```bash
# 1) 获取仓库
git clone https://github.com/<你的用户名>/resume-gen-workflow.git
cd resume-gen-workflow

# 2) 创建并激活虚拟环境
python -m venv .venv
# Git Bash / Linux / macOS
source .venv/Scripts/activate   # Windows Git Bash；Linux/macOS 用 source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows cmd:        .venv\Scripts\activate.bat

# 3) 安装开发/测试依赖（运行时零第三方依赖）
python -m pip install -r requirements.txt

# 4) 确认环境
python --version          # >= 3.12
python -m pytest --version
```

项目本身**不需要** `pip install -e .`：`pyproject.toml` 已为 pytest 配置 `pythonpath = ["src"]`；直接运行 CLI 时用 `PYTHONPATH` 指向 `src`（见 README 用法）。

仓库内与配置相关的文件：

| 文件 | 作用 | 关键设置 |
|---|---|---|
| `pyproject.toml` | 项目元数据 + pytest 配置 | `requires-python = ">=3.12"`、`dependencies = []`、`[tool.pytest.ini_options]` 中 `pythonpath = ["src"]`、`testpaths = ["tests"]` |
| `requirements.txt` | 开发/测试依赖 | 仅 `pytest>=8.0` |
| `.gitattributes` | 统一换行 | `* text=auto eol=lf`，二进制文件标记 binary |
| `.gitignore` | 防止污染仓库 | 忽略 `.venv/`、`__pycache__/`、`.pytest_cache/`、本地产物 `resume.md` 等 |
| `.github/workflows/ci.yml` | CI 定义 | 触发：`push`/`pull_request` 到 `main`；矩阵 3.12 与 3.13 |
| `.github/pull_request_template.md` | PR 固定检查项 | 关联 Issue、改动、测试验证、AI 贡献比例、验收自检 |
| `prompt_contract.md` | AI 协作契约 | 角色边界、冻结决策 D1–D17、验收标准 |

## 3. 工具之间如何衔接（自动化链）

```mermaid
flowchart LR
    A["本地 Edit<br/>（AI 起草 / 人工复核）"] --> B["git add / commit<br/>Conventional Commits"]
    B --> C["git push 特性分支"]
    C --> D["GitHub 开 PR<br/>模板自动带出检查清单"]
    C --> E["Actions 自动触发<br/>ci.yml：3.12 / 3.13 矩阵"]
    D --> E
    E --> F{"test 检查<br/>全绿？"}
    F -- "红" --> A
    F -- "绿" --> G["代码审查（人）"]
    G -- "要求修改" --> A
    G -- "通过" --> H["分支保护放行<br/>Create a merge commit"]
    H --> I["Issue 自动关闭<br/>main 触发 CI"]
    I --> J["tag / Release<br/>干净环境按 README 复跑"]
```

| 衔接点 | 机制 | 自动 / 人工 |
|---|---|---|
| 提交前跑测试 | 本地 `python -m pytest -q`（开发者自行执行） | 半自动（命令固定，尚未加 pre-commit 钩子） |
| push / PR 触发测试 | `ci.yml` 的 `on.push` / `on.pull_request` | 自动 |
| PR 必须过测试才能合并 | 仓库分支保护，Required check = `test` | 自动拦截 |
| 合并后自动关闭 Issue | PR 正文 `Closes #` / `Fixes #` | 自动 |
| PR 自检项不漏 | `.github/pull_request_template.md` | 自动填充、人工填写 |
| 变更通知 | GitHub 邮件 / 页面通知 | 自动 |
| 需求冻结、代码审查、合并、验收 | 人做决定 | **人工，不自动化** |

## 4. 凭据与安全

- 推送认证使用 Git for Windows 自带的凭据管理器（或 GitHub CLI 登录），**令牌、密码一律不入库、不写进脚本**。
- CI 只使用仓库级 `GITHUB_TOKEN` 的默认只读权限（`permissions: contents: read`），不配置任何密钥。
- 仓库内所有 JSON 样例都是**虚构人物数据**，不含真实手机号、邮箱。
- `.gitignore` 明确忽略本地输出（`resume.md`），避免把渲染产物误提交成"代码"。

## 5. 自动化程度的边界

**已自动化**：测试执行（每次 push / PR）→ 合并门禁（分支保护）→ Issue 关闭（关键字）→ PR 自检提示（模板）→ CI 双版本回归。

**仍为人工**：需求确认与冻结、设计评审、逐条 diff 复核、代码审查意见、决定合并、缺陷定级与关闭、最终按 AC 验收。这些不是"懒得自动化"，而是这类判断本身就是工程师的工作；把它们写成清单和门禁，是为了让 AI 能参与执行，但不能替人签字。

**判断：工具链的价值不在于把多少步骤变成自动，而在于把"能自动验证的部分"全部自动、把"必须由人负责的判断"固定在明确的门禁上。**
