# prompt_contract.md — resume_gen 的 AI 协作规范与冻结需求契约（v2.0）

> 本文件是 AI 助手与本人协作时的**全局约束**，也是需求契约的冻结版本。
> 每次开始工作（写需求、设计、编码、测试、写文档）之前先对照本文件；AI 产出与本文件冲突时，**以本文件为准**，并按第 6 节走变更流程。

## 1. 角色与协作约定

- **AI 是实现者 / 起草者**：按"先契约、再测试、后实现"的小步方式工作；每次只做一个可复核的改动；不扩大需求范围。
- **人是需求方与审核者**：确认需求、冻结决策、审查代码差异、核对测试断言、执行 Git 写操作与合并，并对最终交付负责。
- **AI 不得执行 `git add` / `git commit` / `git push` / 建分支 / 合并 / 打 tag**，只能给出建议的提交信息与操作步骤。
- **不得虚构执行结果**：未实际运行的命令不能声称通过；CI 状态、测试数量、审查意见未知时写"待填"，等真实结果出来再回填。
- **运行时零第三方依赖**：只用 Python 3.12 标准库；`pytest>=8.0` 仅是开发/测试依赖。
- **编码规范**：遵循 `docs/coding-standards.md`；错误消息格式、输出格式与 `docs/requirements.md` 一致。
- **范围纪律**：只实现本文件第 2 节 "In" 中的内容；"Out" 中的功能不实现，也不在注释/文档里承诺。
- **引用来源**：v2.0 构建在小组项目 resume-gen v1.0 之上（链接见 README），v1.0 契约 D1–D9 继续有效；本版本新增 D10–D17。

## 2. 范围（v2.0）

- **In**：`--format {md,html}`（默认 `md`）；HTML 为单文件、离线可开、含内联样式；用户文本全部 HTML 转义；条目过滤 / 空节隐藏 / 稳定倒序与 Markdown 一致；默认输出文件名随格式（`resume.md` / `resume.html`）；错误契约不变；Markdown 行为不回归。
- **Out**：PDF 导出、自定义样式模板 / 主题、头像图片、多语言、Web 界面、多文件合并、Markdown 语法高亮、对 `summary` 换行做 `<br>` 转换。

## 3. 冻结的契约决策

### 3.1 v1.0 沿用（D1–D9，摘要）

| 编号 | 决策 |
|---|---|
| D1 | `start` 必须匹配 `YYYY-MM`（月 01–12）；`end` 为 `YYYY-MM`、`"至今"` 或空 |
| D2 | 排序键 `start` 倒序且稳定（同月保持输入顺序） |
| D3 | `name` 为空不报错，仅省略 `# 姓名`；无任何可输出内容时写出空文件并返回 0 |
| D4 | `highlights` 接受字符串数组或单个字符串；其他类型报错 |
| D5 | 条目必须是对象；完全为空条目整条忽略不校验；非空条目必须有合法 `start` |
| D6 | `contact` 只识别 `email`、`phone`、`location`，顺序固定 |
| D7 | 错误到 stderr：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`；输入类错误退出码 2，成功 0 |
| D8 | 所有校验完成后才渲染与写文件；任何错误不创建 / 不覆盖输出 |
| D9 | 固定节标题：`## 摘要`、`## 教育`、`## 工作经历`、`## 项目` |

### 3.2 v2.0 新增（D10–D17）

| 编号 | 决策 | 对应 |
|---|---|---|
| D10 | 新增 `--format {md,html}`，缺省 `md`；非法值由 argparse 报告（退出码 2），不写任何输出文件 | FR-13 / AC-11 |
| D11 | HTML 是完整单文件文档：`<!DOCTYPE html>`、`<html lang="zh-CN">`、head 里含 `meta charset`、viewport、`<title>` 和一个内联 `<style>`；**不含 `<script>`、不引用任何外部资源、不访问网络** | FR-14 / NFR-06 |
| D12 | **所有用户文本一律经 `html.escape(value, quote=True)` 转义**：姓名、信息行、摘要、条目各字段、highlights、`<title>` 中的姓名，一个都不能漏 | FR-16 / AC-09 |
| D13 | HTML 的条目过滤、空节隐藏、稳定倒序与 Markdown **完全一致**（复用 `_iter_entries`、`sort_by_start`、`_highlights`），只是渲染形式不同；空节不输出 `<section>`，不出现「暂无」 | FR-15 / AC-10 |
| D14 | HTML 结构与文本固定：`<h1>姓名</h1>` → `<p class="info">title ｜ email ｜ phone ｜ location</p>` → `<section id="summary"><h2>摘要</h2><p>…</p></section>` → `<section id="education">` / `experience` / `projects`，每节内条目为 `<article><h3>标签（start – end）</h3>[<ul><li>…</li></ul>]</article>`；标签与日期文本与 Markdown 标题一致；无标签时退化为 `<h3>（start – end）</h3>`；education 不输出 highlights | FR-15 / AC-08 |
| D15 | HTML 输出 UTF-8 / LF，非空时以 `</html>\n` 结束且末尾恰好一个换行；无任何可输出内容时返回空字符串并写出空文件、退出码 0（与 md 一致）；`<title>` 取姓名，无姓名时取「简历」；`summary` 内的换行按 HTML 默认折叠为空白，不转 `<br>` | FR-14 / FR-15 |
| D16 | 错误契约不变（D7 / D8）：`--format html` 下的输入错误同样退出码 2、不创建 / 不覆盖输出文件，stderr 格式相同 | FR-12 / AC-12 |
| D17 | 未显式给 `--output` 时，输出文件名随格式：`md` → `resume.md`，`html` → `resume.html`（当前目录，存在则静默覆盖）；显式 `--output` 时按给定路径，不自动改扩展名 | FR-17 / AC-13 |

## 4. 模块职责与接口

```python
# src/resume_gen/loader.py（沿用 v1.0）
class ValidationError(Exception):
    def __init__(self, errors: list[str]): ...
def load_profile(path: Path) -> dict: ...
def validate_profile(profile: object) -> dict: ...   # 收集全部错误后一次性抛出

# src/resume_gen/renderer.py（沿用 v1.0）
def sort_by_start(entries: list[dict]) -> list[dict]: ...   # 稳定倒序，返回新列表
def render(profile: dict) -> str: ...                       # Markdown；无内容返回 ""

# src/resume_gen/html_renderer.py（v2.0 新增）
def render_html(profile: dict) -> str: ...                  # 单文件 HTML；无内容返回 ""

# src/resume_gen/cli.py（v2.0 调整）
def build_parser() -> ArgumentParser: ...   # --input（必填）、--format（md|html，默认 md）、--output（默认随格式）
def main(argv: Sequence[str] | None = None) -> int: ...   # 0 成功；2 输入类错误
```

- **流程**：`load_profile → validate_profile →（按 --format 选择 render / render_html）→ 打开输出文件写入`。
- **`html_renderer` 复用 `renderer` 的 `_iter_entries` / `sort_by_start` / `_highlights` / `_date_range` / `_text`**，以保证两个格式的排序、过滤规则只有一份实现；这些下划线函数是包内共享实现细节，包外不导入。
- **转义只做一次**：`html_renderer` 中所有文本出口都经过 `_esc()`，不在别处手工拼接未转义字符串。

## 5. 验收标准（摘要；GWT 全文见 `docs/requirements.md` 第 8 节）

| 编号 | 主题 | 版本 |
|---|---|---|
| AC-01 ~ AC-07 | 完整资料顺序、稳定倒序、隐藏空栏目、仅邮箱、非法日期路径、非法月份 / 截止日期、错误不覆盖 / 默认覆盖 | v1.0 沿用 |
| AC-08 | HTML 完整资料的文档结构、栏目顺序、无脚本无外链 | v2.0 |
| AC-09 | HTML 转义：`&`、`<`、`>`、`"`、`'` 全部转义，不出现未转义 `<script` | v2.0 |
| AC-10 | HTML 空栏目隐藏：不输出空 `<section>`、不出现「摘要」「暂无」；空对象返回空串 | v2.0 |
| AC-11 | 非法 `--format`：退出码 2、stderr 含 `invalid choice`、不写文件 | v2.0 |
| AC-12 | HTML 非法输入不覆盖已有输出：退出码 2、原文件内容不变 | v2.0 |
| AC-13 | 默认输出文件名随格式：html → `resume.html`，md → `resume.md`；显式 `--output` 优先 | v2.0 |

## 6. 需求变更流程

1. 新建 Issue 说明变更动机与影响范围；
2. 更新 `docs/requirements.md`（FR / NFR / AC / 变更记录）与本文件的冻结决策；
3. 若影响设计，同步更新 `docs/design.md`；
4. 再按 7 阶段流程（设计 → 编码 → 测试 → 版本管理 → 质量保障 → 交付）执行。

**判断：把约定写进契约、把契约接上自动化验证，AI 才能持续产出可信的结果——契约本身就是人机协作的接口。**
