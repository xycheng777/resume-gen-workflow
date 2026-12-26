# 测试策略、测试报告与质量记录（resume_gen v2.0）

> 对应个人大作业「⑤ 软件测试」与「⑥ 质量保障」。测试的验收依据是 [requirements.md](requirements.md) 第 8 节的 AC-01–AC-13。

## 1. 测试策略

| 层次 | 做什么 | 工具 / 位置 |
|---|---|---|
| 单元测试 | 校验规则（`loader`）、Markdown 渲染与稳定排序（`renderer`）、HTML 渲染与转义（`html_renderer`） | `tests/test_loader.py`、`test_renderer.py`、`test_html.py`（渲染部分） |
| CLI 集成测试 | 参数解析、退出码、stderr 内容、**失败时不写 / 不覆盖输出文件**、默认输出文件名 | `tests/test_cli.py`、`test_html.py`（CLI 部分） |
| 人工验收 | 在干净目录按 AC 逐条运行命令，对照实际输出 | 本文件第 5 节、`evidence/acceptance-local.txt` |
| 持续集成 | 每次 push / PR 在 Python 3.12 与 3.13 上自动重跑全部用例 | `.github/workflows/ci.yml`、Actions 运行记录 |

测试设计原则：**契约驱动**（每条用例能指出它守的是哪条 AC / 哪个 D）、**离线**（不访问网络、不依赖本机路径）、**测行为不测实现**（断言输出文本、退出码、文件是否存在，而不是私有变量）、**错误路径与成功路径同等重要**。

运行方式：

```bash
python -m pytest -q      # 全部用例
python -m pytest -v      # 带用例名的详细输出（归档用）
python -m pytest tests/test_html.py -v
```

## 2. 用例清单与 AC 追踪

`pyproject.toml` 已配置 `pythonpath = ["src"]`、`testpaths = ["tests"]`，在仓库根目录执行即可。

| # | 用例 | 覆盖 | 断言要点 |
|---|---|---|---|
| 1 | `test_renderer.py::test_full_profile_section_order` | AC-01 | 栏目顺序递增；首行 `# 张伟`；以单个换行结尾 |
| 2 | `test_renderer.py::test_stable_desc_sort` | AC-02 | 2021-03 在前；两条 2020-01 保持输入顺序；不修改入参 |
| 3 | `test_renderer.py::test_hide_empty_sections` | AC-03 | 无空节标题、无「暂无」；空资料返回 `""` |
| 4 | `test_renderer.py::test_contact_single_email` | AC-04 | 仅邮箱时信息行无多余 `｜`；无姓名时仍是首行 |
| 5 | `test_loader.py::test_invalid_start_report_path` | AC-05 | 错误含 `experience[1].start` 与 `YYYY-MM` |
| 6 | `test_loader.py::test_invalid_month_13` | AC-06 | `2023-13`、`2023-06-01` 报错；`至今` 合法；多错误一并上报 |
| 7 | `test_cli.py::test_cli_error_does_not_overwrite` | AC-05 / AC-07 | 退出码 2、stderr 含路径、已有文件不变、不新建 |
| 8 | `test_cli.py::test_cli_default_output_overwrites_silently` | AC-07 | 退出码 0、静默覆盖 `resume.md`、不调用 `input()` |
| 9 | `test_html.py::test_html_full_profile_structure` | AC-08 | 文档头、`<title>`、`<h1>`/信息行/三个 `<section>`/`<h3>`/`<li>` 顺序；结尾 `</html>\n`；无 `<script`、无 `http(s)://` |
| 10 | `test_html.py::test_html_escapes_user_text` | AC-09 | 姓名 / 公司 / highlights 的 `& < > " '` 全被转义；无未转义 `<script` |
| 11 | `test_html.py::test_html_hides_empty_sections` | AC-10 | 极简资料不输出空 `<section>`、无「摘要」「暂无」；空对象返回 `""` |
| 12 | `test_html.py::test_html_invalid_format_exits_without_writing` | AC-11 | `--format pdf` 抛 `SystemExit(2)`、stderr 含 `invalid choice`、不写文件 |
| 13 | `test_html.py::test_html_invalid_profile_does_not_overwrite` | AC-12 | 非法输入返回 2，已有 `resume.html` 内容不变 |
| 14 | `test_html.py::test_html_default_output_name` | AC-13 | `--format html` 不传 `--output` 时写 `resume.html` 且不产生 `resume.md`；默认格式写 `resume.md`；显式 `--output` 优先且不改扩展名（PR #5 补入） |

**覆盖情况（如实记录）**：PR #3 合入时，AC-01–AC-12 有自动化用例，**AC-13（默认输出文件名随格式）既无用例、实现也与 D17 不符**——是在核对本追踪表时发现的，记为缺陷 Issue #4（见第 6 节）；PR #5 先补失败用例（第 14 条）再修实现。修复后 14 条用例覆盖 AC-01–AC-13 全部验收标准。

## 3. 测试运行记录（本地）

- 时间：2026-12-26
- 环境：Windows 11 · Git Bash · Python 3.13.14 · pytest 9.2.0 · pluggy 1.7.0
- 命令：`python -m pytest -v`
- 结果：**14 passed in 1.87s**（PR #5 修复后；PR #3 提交时为 13 passed in 0.42s，两次记录分别保存在 `evidence/pytest-after-fix.txt` 与 `evidence/pytest-local.txt`）

```text
tests/test_cli.py::test_cli_error_does_not_overwrite PASSED              [  7%]
tests/test_cli.py::test_cli_default_output_overwrites_silently PASSED    [ 14%]
tests/test_html.py::test_html_full_profile_structure PASSED              [ 21%]
tests/test_html.py::test_html_escapes_user_text PASSED                   [ 28%]
tests/test_html.py::test_html_hides_empty_sections PASSED                [ 35%]
tests/test_html.py::test_html_invalid_format_exits_without_writing PASSED [ 42%]
tests/test_html.py::test_html_invalid_profile_does_not_overwrite PASSED  [ 50%]
tests/test_html.py::test_html_default_output_name PASSED                 [ 57%]
tests/test_loader.py::test_invalid_start_report_path PASSED              [ 64%]
tests/test_loader.py::test_invalid_month_13 PASSED                       [ 71%]
tests/test_renderer.py::test_full_profile_section_order PASSED           [ 78%]
tests/test_renderer.py::test_hide_empty_sections PASSED                  [ 85%]
tests/test_renderer.py::test_contact_single_email PASSED                 [ 92%]
tests/test_renderer.py::test_stable_desc_sort PASSED                     [100%]
============================= 14 passed in 1.87s =============================
```

## 4. 持续集成（CI）记录

工作流：`.github/workflows/ci.yml` —— `push` / `pull_request` 到 `main` 触发；矩阵 `python-version: ["3.12", "3.13"]`；步骤：checkout → setup-python → `pip install -r requirements.txt` → `python -m pytest -q`。合并前为 `main` 开启分支保护，要求 `test` 检查通过。

| 运行 | 触发 | 结果 | 链接 |
|---|---|---|---|
| PR #2（docs/v2-spec-design，8 passed） | pull_request | ✅ test (3.12) / test (3.13) 通过 | [Actions run 51942969460](https://github.com/xycheng777/resume-gen-workflow/actions/runs/51942969460) |
| PR #3（feat/html-output，13 passed） | pull_request | ✅ test (3.12) / test (3.13) 通过 | [Actions run 51943109290](https://github.com/xycheng777/resume-gen-workflow/actions/runs/51943109290) |
| main（PR #3 合并后，13 passed） | push | ✅ test (3.12) / test (3.13) 通过 | [Actions run 51943201130](https://github.com/xycheng777/resume-gen-workflow/actions/runs/51943201130) |
| PR #5（fix/html-default-output，14 passed） | pull_request | ✅ test (3.12) / test (3.13) 通过 | [Actions run 51943308656](https://github.com/xycheng777/resume-gen-workflow/actions/runs/51943308656) |
| main（PR #5 合并后，14 passed） | push | ✅ test (3.12) / test (3.13) 通过 | [Actions run 51943378980](https://github.com/xycheng777/resume-gen-workflow/actions/runs/51943378980) |

> 原始日志已归档：`evidence/ci-pr2.txt`、`ci-pr3.txt`、`ci-main-pr3.txt`、`ci-pr5.txt`、`ci-main-pr5.txt`（头部含 run 与 job 链接，正文为 `Run tests` 步骤输出）。

## 5. 人工验收（对照 AC，本地实测）

详细命令与实际输出见 `evidence/acceptance-local.txt`（2026-12-26 在空目录中执行）。摘要：

| 验收点 | 命令要点 | 实际结果 |
|---|---|---|
| AC-01 / AC-02（Markdown 完整资料） | `--input examples/profile_full.json --output out1.md` | 退出码 0；`# 张伟` → 摘要 → 教育 → 工作经历（云帆 2021-03 → 星河 2020-01 → 晨光 2020-01）→ 项目 |
| AC-03 / AC-04（Markdown 极简资料） | `--input examples/profile_minimal.json --output out3.md` | 退出码 0；输出仅两行 `# 李娜` 与 `lina@example.com`；「暂无」出现 0 次 |
| AC-08（HTML 完整资料） | `--format html --output out8.html` | 退出码 0；1941 字节；`<title>张伟</title>`、`<h1>`、`<p class="info">`、各 `<section>` 符合契约 |
| AC-09（HTML 转义） | 姓名 = `A&B <script>alert(1)</script>`，highlight 含 `&` 与引号 | 退出码 0；`<title>` 与 `<h1>` 为 `A&amp;B &lt;script&gt;alert(1)&lt;/script&gt;`；`<li>` 中 `&` 转义为 `&amp;`、引号为 `&#x27;`；未转义 `<script` 出现 0 次 |
| AC-11（非法 `--format`） | `--format pdf --output out11.md` | 退出码 2；stderr：`argument --format: invalid choice: 'pdf' (choose from 'md', 'html')`；`out11.md` 不存在 |
| AC-12（HTML 非法输入不覆盖） | 已存在 `keep.html` 内容 `KEEP`，输入 `profile_invalid_date.json` | 退出码 2；stderr 含 `experience[1].start = "2023年3月"，期望格式 YYYY-MM`；`keep.html` 仍为 `KEEP` |
| AC-13（默认输出文件名） | 修复后：不传 `--output` 运行 `--format html` / 不带 `--format` / 显式 `--output` | 通过：html 生成 `resume.html` 且不生成 `resume.md`；默认生成 `resume.md`；显式 `--output` 按原路径写（Issue #4 → PR #5，`test_html_default_output_name`） |

## 6. 代码审查与缺陷记录

### 6.1 代码审查（PR #3）

| 审查要点 | 意见 | 处理 |
|---|---|---|
| 契约一致性 | `--format html` 的默认输出文件名与 D17 / AC-13 不一致（`--output` 默认写死 `resume.md`） | 记缺陷 **Issue #4**，不在本 PR 里悄悄改；由 PR #5 走 `fix/` 分支修复并补测试 |
| 测试断言 | 新增 5 个用例断言的是输出文本、退出码、文件状态，符合"测行为"原则；未发现对实现细节的断言 | 通过 |
| 错误路径 | 非法 `--format` 与非法输入两条路径都断言了"不写文件" | 通过 |
| 依赖边界 | 仅用标准库 `html`；整型 / 列表等结构复用 v1.0 预处理函数，无第三方依赖 | 通过 |
| 文档同步 | README、requirements、design、testing 已随 PR 更新 | 通过 |

> PR 页面上的实际审查评论：[PR #2 审查意见](https://github.com/xycheng777/resume-gen-workflow/pull/2#pullrequestreview-6514182807)（文档与原型）、[PR #3 审查意见](https://github.com/xycheng777/resume-gen-workflow/pull/3#pullrequestreview-6514187878)（发现 AC-13 缺陷）、[PR #5 审查意见](https://github.com/xycheng777/resume-gen-workflow/pull/5#pullrequestreview-6514194648)（修复复验）；评论原文已归档至 `evidence/pr-reviews.md`。

### 6.2 缺陷记录（Issue #4）

| 项目 | 内容 |
|---|---|
| 编号 | Issue #4（bug） |
| 现象 | 运行 `python -m resume_gen --input examples/profile_full.json --format html`（不传 `--output`）后，当前目录生成的是 `resume.md`（内容为 HTML），而不是 `resume.html` |
| 影响 | 违反 D17 / AC-13；用户按文档找不到 `resume.html`，或误把 HTML 当 Markdown 打开 |
| 根因 | ① 实现：`--output` 的 `default` 仍写死 `Path("resume.md")`，没有按 `--format` 推导默认文件名；② 测试：`pr#3` 的 5 个用例都在 `--output` 显式给出的前提下测试，缺少默认文件名的用例，漏掉了这条 AC |
| 修复方案 | 先写 `test_html_default_output_name` 复现失败 → `--output` 默认改为 `None`，未给出时按 `f"resume.{args.format}"` 解析 → 全部 14 个用例通过 → CI 双版本绿后合并 |
| 关联 | 修复分支 `fix/html-default-output`，PR #5（`Fixes #4`）；修复后 `main` 上 Issue 自动关闭 |
| 状态 | **已修复并关闭**（PR #5 `Fixes #4`，合并后 Issue 自动关闭） |
| 复验结果 | 2026-12-26：`--format html` 不传 `--output` 生成 `resume.html`（不生成 `resume.md`）；`test_html_default_output_name` 通过，本地 14 passed；Actions 3.12 / 3.13 均绿 |

**判断：测试不是"证明代码能跑"，而是把每条验收标准钉死成可重复的检查——漏一条 AC 的用例，缺陷就会从缝里漏出去。**
