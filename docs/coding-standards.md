# 编码规范（resume_gen v2.0）

> 对应「③ 编码实现」阶段：说明代码怎么组织、AI 如何参与实现、由谁审核。新增代码必须符合本规范；代码审查按第 6 节清单逐项核对。

## 1. 语言与依赖

- Python ≥ 3.12，开启 `from __future__ import annotations`，使用 `X | None` 写法。
- **运行时只用标准库**：新增第三方运行时依赖视为设计缺陷（必须回到需求 / 设计阶段评审）。
- `pytest>=8.0` 仅用于开发与测试，写在 `requirements.txt`。

## 2. 风格与命名

- 遵循 PEP 8；4 空格缩进；行宽尽量 ≤ 100 字符；字符串用双引号，内部引号冲突时用单引号。
- 模块、函数、变量：`snake_case`；常量：`UPPER_SNAKE_CASE`；类：`PascalCase`。
- 私有辅助函数以 `_` 开头（如 `_esc`、`_entry_html`、`_label`），只在包内使用。
- 每个模块、公开函数都要有中文 docstring，说明**做什么、返回什么、异常/副作用**；不写"显而易见"的废话注释。
- 函数只做一件事：`render_html` 负责组装文档，`_entry_html` 渲染一条经历，`_esc` 只转义。

## 3. 类型与接口

- 公开函数写全参数与返回类型：`def render_html(profile: dict) -> str:`。
- 纯函数优先：渲染函数不读文件、不写文件、不改入参、不访问网络、不依赖全局可变状态。
- 跨模块不引用其他模块的下划线函数，**例外**：`html_renderer` 复用 `renderer` 的 `_iter_entries` / `sort_by_start` / `_highlights` / `_date_range` / `_text`（共享实现细节，已在两处 docstring 说明；不对外暴露）。
- CLI 层只做"解析参数 → 调函数 → 处理异常 → 返回退出码"，不写业务规则。

## 4. 错误处理与输出

- 输入类错误统一为 `ValidationError(errors)`，每条错误可独立成行；消息格式固定：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`。
- CLI 捕获 `ValidationError` 与 `OSError`：逐条打印到 stderr，返回 2，**不触碰输出文件**。
- 只有校验与渲染全部完成后才打开输出文件（`newline="\n"`，`encoding="utf-8"`）。
- HTML 文本出口一律经 `html.escape(value, quote=True)`；**禁止**手工拼接未转义的用户文本。
- HTML 中不写 `<script>`、不引外链；样式只放在唯一的内联 `<style>` 中。

## 5. 测试规范

- 测试文件按模块命名：`test_loader.py`、`test_renderer.py`、`test_html.py`、`test_cli.py`；测试函数写"行为 + 期望"，不用无意义编号。
- 一条用例对应一条契约 / AC；一个测试里可以有多组断言，但必须围绕同一行为。
- 断言要**具体**：错误路径断言字段路径（`experience[1].start`）与格式提示（`YYYY-MM`）；正常路径断言关键文本、顺序、开头与结尾；安全相关断言 `"<script" not in text` 并断言转义后的文本形如 `&lt;script&gt;`。
- 不依赖网络、不依赖本机绝对路径；临时文件用 pytest 的 `tmp_path`；样例数据来自 `tests/conftest.py` 的夹具。
- 先写失败测试，再写实现；不通过就停在原地修，不改测试去迁就实现（除非契约本身要改，那要走需求变更流程）。

## 6. 代码审查清单（每次 PR 逐项核对）

1. 改动是否只对应这一条需求 / 这一张 Issue，有没有顺手改无关文件？
2. 是否引入第三方运行时依赖或外部网络资源？
3. 输出格式、错误消息、退出码是否与 `docs/requirements.md` 一致？
4. 所有进入 HTML 的用户文本是否都经过了转义函数？
5. 新增 / 修改的行为是否有对应用例，断言是否真的在测契约？
6. 失败路径（非法输入、非法参数）是否仍然"不写输出文件"？
7. 文档（README、requirements、testing）是否与实际行为同步？
8. PR 描述的测试结论是否来自真实运行结果（未跑的不打勾）？

## 7. Git 与提交规范

- 分支命名：`feat/<主题>`、`fix/<主题>`、`docs/<主题>`。
- 提交信息用 Conventional Commits：`feat:`、`fix:`、`test:`、`docs:`、`chore:`、`refactor:`；一行概括，必要时在正文说明动机。
- 小步提交：一个提交只做一件事；先测试后实现时拆成 `test:` 与 `feat:` 两条。
- 合并到 `main` 使用 **Create a merge commit**，保留分支历史；合并前必须 CI 绿。
- **AI 不得执行任何 git 写操作**（`add / commit / push / branch / merge / tag`），提交信息、PR 正文可由 AI 起草、人工确认后执行。

## 8. AI 参与方式与责任

- AI 负责：按契约起草需求条目、原型、实现代码、测试用例、文档初稿。
- 人负责：冻结决策、逐行复核 `git diff`、核对断言、决定是否接受 AI 输出、提交与合并。
- 任何 AI 产出在"测试真实跑绿 + 人工审查通过 + CI 绿"之前都不算完成；AI 声称"已完成 / 已通过"时，以本地输出与 Actions 结果为准。

**判断：AI 让写代码变便宜后，编码规范与审查清单就是质量的下限——重要的不是代码是谁敲的，而是每条改动都能被契约和测试对照检查。**
