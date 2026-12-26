# resume-gen-workflow

**「AI 时代的软件开发工作流构建与实践」个人大作业** —— 用一套自己定义的 7 阶段工作流，把已有项目 [resume-gen](https://github.com/zhaoyangchneg-lab/resume-gen)（v1.0）做成 v2.0：为命令行工具新增 `--format html` 单文件 HTML 简历输出，并完整留下需求、设计、代码、测试、审查、CI 与交付记录。

- 运行时零第三方依赖（Python ≥ 3.12 标准库；`pytest` 仅用于测试）
- 7 阶段工作流：需求分析 → 软件设计 → 编码实现 → 版本管理 → 软件测试 → 质量保障 → 软件交付
- 过程文档在 [`docs/`](docs/)，原始证据在 [`evidence/`](evidence/)，工作流说明见 [docs/workflow.md](docs/workflow.md)

> **当前状态**：v2.0 全部完成，本地 **14 passed**、CI（Python 3.12 / 3.13）全绿；代码审查中发现并修复了 1 个与 D17 / AC-13 不符的缺陷（Issue #4 → PR #5）。

## 仓库地图

| 位置 | 内容 |
|---|---|
| [docs/workflow.md](docs/workflow.md) | 任务一核心：7 阶段工作流（输入 / 操作 / 输出 / 验收条件 / 工具 / 自动化衔接 / AI 角色 / 人工门禁）+ 流程图 |
| [docs/toolchain.md](docs/toolchain.md) | 工具链、插件清单、环境配置、自动化衔接与凭据管理 |
| [docs/requirements.md](docs/requirements.md) | 需求规格说明书 v2.0：FR / NFR、数据结构、D10–D17、AC-01–AC-13、变更记录 |
| [docs/design.md](docs/design.md) | 软件设计说明书：架构图、模块职责、接口、HTML 结构契约、设计取舍、原型说明 |
| [docs/coding-standards.md](docs/coding-standards.md) | 编码规范、测试规范、代码审查清单、Git 提交规范、AI 参与方式 |
| [docs/testing.md](docs/testing.md) | 测试策略、用例与 AC 追踪表、本地运行记录、CI 记录、审查与缺陷记录 |
| [docs/ai-collaboration.md](docs/ai-collaboration.md) | AI 协作方式、关键提示词、交互时间线、人工复核与纠正、贡献比例估算 |
| [docs/contribution.md](docs/contribution.md) | 个人贡献说明与实践总结（基线来源 vs 本人增量） |
| [docs/reflection.md](docs/reflection.md) | 项目实践总结与个人反思 |
| [prompt_contract.md](docs/prompt_contract.md) | 全局 AI 协作契约与冻结决策 D1–D17 |
| [prototype/prototype_html.py](prototype/prototype_html.py) | 设计阶段单文件原型（三组虚构场景） |
| [evidence/](evidence/) | 真实运行记录（pytest 输出、人工验收记录、CI 导出） |
| [src/resume_gen/](src/resume_gen/) | 实现：`loader.py`、`renderer.py`、`html_renderer.py`、`cli.py` |
| [tests/](tests/) | 14 个 pytest 用例（v1.0 的 8 个 + v2.0 新增 6 个） |
| [examples/](examples/) | 三份虚构样例：完整 / 极简 / 非法日期 |

## 快速开始

要求：Python ≥ 3.12、Git。以下命令在仓库根目录（Git Bash / Linux / macOS）执行。

```bash
python -m venv .venv && source .venv/Scripts/activate   # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Markdown（默认）→ resume.md
PYTHONPATH=src python -m resume_gen --input examples/profile_full.json

# HTML → resume.html
PYTHONPATH=src python -m resume_gen --input examples/profile_full.json --format html

# 指定输出路径
PYTHONPATH=src python -m resume_gen --input examples/profile_full.json --format html --output out.html
```

> PowerShell 里用 `$env:PYTHONPATH="src"; python -m resume_gen ...`；已执行 `python -m pip install -e .` 时可省略 `PYTHONPATH`。

| 参数 | 必填 | 默认 | 说明 |
|---|---|---|---|
| `--input PATH` | 是 | — | 输入 JSON 路径（UTF-8） |
| `--format {md,html}` | 否 | `md` | 输出格式：Markdown 或单文件 HTML |
| `--output PATH` | 否 | `resume.md`（md）/ `resume.html`（html） | 输出路径；已存在则静默覆盖；显式给出时不改扩展名 |

错误行为：任何输入错误或非法 `--format` 都以退出码 2 结束，错误信息写到 stderr，**不创建、不覆盖输出文件**。

### 样例输出

`examples/profile_minimal.json`（仅姓名 + 邮箱）→ `resume.md` 只有两行，空栏目整节省略：

```markdown
# 李娜
lina@example.com
```

`examples/profile_full.json` → `--format html` 输出的骨架（节选）：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>张伟</title>
<style>/* 内联样式，无外链 */</style>
</head>
<body>
<header>
<h1>张伟</h1>
<p class="info">后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海</p>
</header>
<section id="experience">
<h2>工作经历</h2>
<article>
<h3>云帆数据 · 高级后端工程师（2021-03 – 至今）</h3>
<ul><li>设计可观测性平台，覆盖 20+ 核心服务</li></ul>
</article>
</section>
</body>
</html>
```

任何来自 JSON 的文本（姓名、摘要、公司、highlights 等）都会先经 `html.escape(..., quote=True)` 转义再写入 HTML。

## 测试

```bash
python -m pytest -q
```

本地实际结果（2026-12-26，Python 3.13.14 · pytest 9.2.0）：`14 passed in 1.87s`（详见 [docs/testing.md](docs/testing.md)；PR #3 时为 13 passed，PR #5 补入 `test_html_default_output_name` 后为 14 passed，两次原始输出见 `evidence/pytest-local.txt` 与 `evidence/pytest-after-fix.txt`）。CI 在 Python 3.12 / 3.13 双版本上运行同一套用例。

## 验收对照表

| 验收标准 | 覆盖用例 / 证据 | 状态 |
|---|---|---|
| AC-01 完整资料 Markdown 栏目顺序 | `test_full_profile_section_order` | ✅ |
| AC-02 稳定倒序 | `test_stable_desc_sort` | ✅ |
| AC-03 空栏目隐藏（md） | `test_hide_empty_sections` | ✅ |
| AC-04 仅邮箱信息行 | `test_contact_single_email` | ✅ |
| AC-05 非法日期报路径、不覆盖 | `test_invalid_start_report_path`、`test_cli_error_does_not_overwrite` | ✅ |
| AC-06 非法月份 / 截止日期 / `至今` | `test_invalid_month_13` | ✅ |
| AC-07 默认静默覆盖 | `test_cli_default_output_overwrites_silently` | ✅ |
| AC-08 HTML 文档结构 | `test_html_full_profile_structure`、`evidence/acceptance-local.txt` §验收 8 | ✅ |
| AC-09 HTML 转义 | `test_html_escapes_user_text`、`evidence/acceptance-local.txt` §验收 9 | ✅ |
| AC-10 HTML 空栏目隐藏 | `test_html_hides_empty_sections` | ✅ |
| AC-11 非法 `--format` 不写文件 | `test_html_invalid_format_exits_without_writing` | ✅ |
| AC-12 HTML 非法输入不覆盖 | `test_html_invalid_profile_does_not_overwrite` | ✅ |
| AC-13 默认输出文件名随格式 | `test_html_default_output_name`（PR #5）、`evidence/pytest-after-fix.txt` | ✅ |

## GitHub 记录

| 记录 | 链接 |
|---|---|
| Issue #1 需求规格 v2.0 | https://github.com/xycheng777/resume-gen-workflow/issues/1 |
| PR #2 设计文档与原型（docs/v2-spec-design） | https://github.com/xycheng777/resume-gen-workflow/pull/2 |
| PR #3 HTML 输出实现（feat/html-output） | https://github.com/xycheng777/resume-gen-workflow/pull/3 |
| Issue #4 缺陷：HTML 默认输出文件名与 D17 不符 | https://github.com/xycheng777/resume-gen-workflow/issues/4 |
| PR #5 缺陷修复（fix/html-default-output） | https://github.com/xycheng777/resume-gen-workflow/pull/5 |
| Actions 运行记录（PR 与 main） | https://github.com/xycheng777/resume-gen-workflow/actions |
| Release v2.0 | https://github.com/xycheng777/resume-gen-workflow/releases/tag/v2.0 |

## 基线声明与范围

- v1.0 代码、既有 8 个用例与 v1.0 需求契约来自小组项目 [resume-gen](https://github.com/zhaoyangchneg-lab/resume-gen)，仅作本个人项目的起点，来源已在 [docs/contribution.md](docs/contribution.md) 说明；本仓库的 v2.0 增量与全部流程产物为本人独立完成。
- 已知限制（Out 范围）：不做 PDF 导出、自定义样式模板、头像图片、多语言、Web 界面；`summary` 中的换行在 HTML 中按浏览器默认折叠，不转 `<br>`。
- AI 协作：本轮使用 AI 编码助手按 [prompt_contract.md](docs/prompt_contract.md) 起草文档与代码初稿，所有提交、审查、合并与验收由本人完成；AI 贡献比例估算约 70%（见 `docs/ai-collaboration.md`）。

**判断：工作流的价值不只在把项目做完，更在于让每一步都留下能被核对、能被复现、能被追责的证据——这是 AI 时代软件工程最值得提前练熟的能力。**
