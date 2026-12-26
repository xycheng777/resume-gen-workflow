# 需求规格说明书与验收标准（resume_gen v2.0）

> 基线：小组项目 resume-gen v1.0（需求契约见小组仓库 Issue，冻结决策 D1–D9）。
> 本版为个人大作业的增量版本：在 v1.0 基线上**新增 `--format html` 单文件 HTML 简历输出**，并按 7 阶段工作流重新确认规格、设计、实现与验收。
> 原则：**先确认需求规格和验收标准，再设计、编码和测试；需求变化时更新规格并留变更记录。**

## 1. 背景与目标

v1.0 已能把一份 JSON 个人资料渲染成 Markdown 简历。实际使用中，Markdown 适合放进 Git 仓库或继续编辑，但**直接发给招聘方时仍需要对方按 Markdown 阅读**。v2.0 增加一个不依赖任何外部资源的单文件 HTML 输出：双击即可在浏览器里查看、可直接打印或转 PDF，且与 Markdown 版共享同一套校验、排序与栏目规则。

**一句话目标**：`JSON 个人资料 → 校验 → 稳定排序 → 按 --format 渲染 Markdown 或单文件 HTML → UTF-8 文件`。

## 2. 范围

| 类别 | 内容 |
|---|---|
| **In（v1.0 已有，本版保持）** | 读取单个 JSON；隐藏空栏目；三类经历按 `start` 稳定倒序；`YYYY-MM` 日期校验；`--input` / `--output`；出错精确报路径、退出码 2、不写输出；默认静默覆盖 |
| **In（v2.0 新增）** | `--format {md,html}`（默认 `md`）；单文件 HTML 文档（内联样式、无脚本、无外链）；用户文本全部 HTML 转义；HTML 的条目/空节/排序规则与 Markdown 一致；默认输出文件名随格式（D17）；错误契约对 html 同样成立 |
| **Out（明确不做）** | PDF 导出；自定义样式模板 / 主题；头像图片；多语言；Web 界面；多文件合并；Markdown 语法高亮；把 `summary` 中的换行转成 `<br>` |

> 注：v1.0 的范围表里 HTML 导出属于 Out；v2.0 通过正式的需求变更把它移入 In（见第 9 节变更记录与 Issue #1）。

## 3. 用户与使用场景

- **场景 A（Markdown）**：用户维护 `profile.json`，运行 `python -m resume_gen --input profile.json`，得到当前目录的 `resume.md`。
- **场景 B（HTML，新增）**：用户投递简历前运行 `python -m resume_gen --input profile.json --format html`，得到当前目录的 `resume.html`，浏览器打开即可查看 / 打印。
- **场景 C（缺失）**：只填了姓名和邮箱，其余为空 —— Markdown 与 HTML 都只输出能输出的内容，不出现空栏目，也不出现「暂无」。
- **场景 D（边界）**：日期写错（如 `2023年3月`）或 `--format pdf` —— 报错到 stderr、退出码 2、不创建也不覆盖输出文件。
- **场景 E（安全）**：姓名或公司名里带 `<script>alert(1)</script>`、`&`、引号 —— 在 HTML 中被转义为普通文本，不会被浏览器当作标签或脚本执行。

## 4. 功能需求

| 编号 | 需求 | 版本 |
|---|---|---|
| FR-01 | 命令行入口：`python -m resume_gen --input <file> [--format md\|html] [--output <file>]`；`--input` 必填；`--format` 缺省 `md`；`--output` 缺省随格式（见 FR-17） | v2.0 调整 |
| FR-02 | 读取 UTF-8（允许 BOM）JSON，顶层必须是对象；文件 / 编码 / 语法 / 顶层类型错误走 stderr，退出码 2 | v1.0 |
| FR-03 | 类型校验：顶层 `name`/`title`/`summary` 为字符串或 `null`；`contact` 为对象或 `null`；`education`/`experience`/`projects` 为数组或 `null`，元素必须是对象 | v1.0 |
| FR-04 | 日期校验：`start` 必须 `YYYY-MM`（01–12）；`end` 为空、同格式或精确 `"至今"` | v1.0 |
| FR-05 | 条目与空值：完全为空条目整条忽略不校验；非空条目必须有合法 `start`；`highlights` 接受字符串数组或单个字符串 | v1.0 |
| FR-06 | Markdown 顶部信息：`# {name}`（空则省略）；信息行按 `title, email, phone, location` 顺序取有值项，用 ` ｜ ` 连接 | v1.0 |
| FR-07 | Markdown 摘要与固定栏目；空节整节不输出，且不出现「暂无」 | v1.0 |
| FR-08 | Markdown 条目格式：`### 标签（start – end）` + `- highlight`；缺失字段跳过；括号全角、范围连接 ` – ` | v1.0 |
| FR-09 | 教育 / 工作 / 项目分别先过滤空条目、再按 `start` 稳定倒序；同月保持输入顺序 | v1.0 |
| FR-10 | 写文件：校验与渲染都完成后才打开输出文件；UTF-8 / LF；非空结果末尾恰一个 `\n`；无内容时写空字符串并返回 0 | v1.0 |
| FR-11 | 输出路径已存在时直接覆盖，无询问、无备份 | v1.0 |
| FR-12 | 错误契约：stderr 每条一行 `resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`；输入类错误退出码 2，且不创建 / 不覆盖输出文件（对 md 与 html 均成立） | v1.0 扩展 |
| **FR-13** | **格式选择**：`--format` 只接受 `md`、`html`，缺省 `md`；其他值由 argparse 报 `invalid choice` 并以退出码 2 结束，不创建任何输出文件 | v2.0 |
| **FR-14** | **HTML 文档契约**：输出为完整单文件 HTML —— `<!DOCTYPE html>`、`<html lang="zh-CN">`、`<head>` 内含 `<meta charset="utf-8">`、viewport、`<title>`（取姓名，无姓名取「简历」）和唯一一个内联 `<style>`；文档中不得出现 `<script>`、外部样式 / 字体 / 图片链接或任何 `http://` / `https://` 地址 | v2.0 |
| **FR-15** | **HTML 结构与文本**：`<h1>姓名</h1>`（有姓名时）→ `<p class="info">title ｜ email ｜ phone ｜ location（有值项）</p>` → `<section id="summary"><h2>摘要</h2><p>摘要</p></section>` → `<section id="education">` / `<section id="experience">` / `<section id="projects">`，各节内 `##` 级标题为 `<h2>`，条目为 `<article>`，条目标题为 `<h3>标签（start – end）</h3>`（标签与日期文本与 Markdown 完全一致，无标签时退化为 `（start – end）`），`highlights` 为 `<ul><li>…</li></ul>`，`education` 不输出 highlights；空节不输出 `<section>`，不出现「暂无」 | v2.0 |
| **FR-16** | **HTML 转义**：所有来自 JSON 的文本（姓名、title、email、phone、location、summary、条目各字段、highlights，以及 `<title>` 中的姓名）在进入 HTML 前必须经 `html.escape(..., quote=True)` 转义；渲染结果不得包含未转义的用户文本 | v2.0 |
| **FR-17** | **默认输出文件名随格式**：未传 `--output` 时，`--format md` 写当前目录 `resume.md`，`--format html` 写当前目录 `resume.html`；传入 `--output` 时严格按给定路径，不自动改扩展名；目标已存在时静默覆盖 | v2.0 |
| **FR-18** | **Markdown 不回归**：不带 `--format`（或 `--format md`）时，全部输出行为与 v1.0 完全一致 | v2.0 |

## 5. 输入数据规格

与 v1.0 相同：顶层 `name`、`title`、`contact{email, phone, location}`、`summary`、`education[]`、`experience[]`、`projects[]`；教育条目字段 `school/degree/major/start/end`，工作条目字段 `company/role/start/end/highlights`，项目条目字段 `name/role/start/end/highlights`。未列出的键忽略；缺失数组等同空数组；缺失 `contact` 等同空对象。

三份虚构样例（放 `examples/`）：`profile_full.json`（完整）、`profile_minimal.json`（仅姓名 + 邮箱、空经历、空白摘要）、`profile_invalid_date.json`（`experience[1].start = "2023年3月"` 非法）。

**HTML 输出样例（节选，来自 `examples/profile_full.json`）**：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>张伟</title>
<style>
body { max-width: 720px; margin: 2rem auto; padding: 0 1rem; ... }
</style>
</head>
<body>
<header>
<h1>张伟</h1>
<p class="info">后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海</p>
</header>
<section id="summary">
<h2>摘要</h2>
<p>热爱工程实践的后端工程师，关注可测试、可维护的服务设计。</p>
</section>
<section id="experience">
<h2>工作经历</h2>
<article>
<h3>云帆数据 · 高级后端工程师（2021-03 – 至今）</h3>
<ul>
<li>设计可观测性平台，覆盖 20+ 核心服务</li>
<li>推动代码评审清单落地</li>
</ul>
</article>
</section>
</body>
</html>
```

## 6. 非功能需求

| 编号 | 需求 |
|---|---|
| NFR-01 | 运行时仅依赖 Python 3.12 标准库（HTML 转义用标准库 `html.escape`）；`pytest` 仅为开发测试依赖 |
| NFR-02 | 输出确定性：同样的输入得到逐字节相同的输出；UTF-8、LF 行尾；非空时末尾恰一个换行 |
| NFR-03 | 不访问网络、不执行用户数据中的任何代码；HTML 中不含脚本 |
| NFR-04 | 排序 / 过滤规则在 md 与 html 之间**只有一份实现**（共用 `renderer` 的预处理），避免两处规则漂移 |
| NFR-05 | 可复现：本地（Windows + Python 3.13）与 GitHub Actions（ubuntu + Python 3.12 / 3.13）运行同一套用例结果一致 |
| NFR-06 | HTML 自包含：单个文件即可离线浏览器打开、打印；不引用外部 CSS / JS / 字体 / 图片 |
| NFR-07 | 可测试：核心逻辑以纯函数形式提供（`render_html(profile) -> str`），CLI 行为通过 `main(argv)` 测试 |

## 7. 冻结的边界决策（v2.0 新增，D1–D9 见 `prompt_contract.md`）

| 编号 | 最终决策 |
|---|---|
| D10 | `--format` 只接受 `md` / `html`，缺省 `md`；非法值退出码 2，不写文件 |
| D11 | HTML 为完整单文件文档，含 charset / viewport / `<title>` / 单个内联 `<style>`，无 `<script>`、无外链 |
| D12 | 所有用户文本经 `html.escape(value, quote=True)` 转义 |
| D13 | HTML 的过滤、空节隐藏、稳定倒序与 Markdown 共用同一套实现、结果一致 |
| D14 | HTML 结构固定（`<header>` / `<section id>` / `<article>` / `<h3>` / `<ul><li>`），标题文本与 Markdown 一致 |
| D15 | HTML 同样 UTF-8 / LF、末尾一个 `\n`；无内容返回空串；`<title>` 取姓名或「简历」；`summary` 换行按 HTML 默认折叠 |
| D16 | 错误契约对 html 不变（退出码 2、stderr 格式、不写输出） |
| D17 | 缺省输出文件名随格式：`resume.md` / `resume.html`；显式 `--output` 优先且不改扩展名 |

## 8. 验收标准（Given-When-Then）

### 8.1 v1.0 沿用（详细步骤与人工验收见 `docs/testing.md`）

| # | Given | When | Then | 自动化用例 |
|---|---|---|---|---|
| AC-01 | 完整虚构样例 `profile_full.json` | 渲染 Markdown | 依次出现 `# 张伟`、信息行、`## 摘要`、`## 教育`、`## 工作经历`、`## 项目`；首行 `# 张伟`、第二行以 `后端工程师` 开头；以单个换行结尾 | `test_full_profile_section_order` |
| AC-02 | 三条工作经历 `start` 为 `2020-01`、`2021-03`、`2020-01` | 渲染 / 调用 `sort_by_start` | 顺序为 2021-03、2020-01（第一条）、2020-01（第二条）；同月保持输入顺序、不修改入参 | `test_stable_desc_sort` |
| AC-03 | `projects: []`、`summary: "   "` | 渲染 Markdown | 不含 `## 项目`、`## 摘要`、「暂无」；空资料返回空串 | `test_hide_empty_sections` |
| AC-04 | 只提供 `contact.email` | 渲染 Markdown | 信息行就是该邮箱本身，无多余 `｜`；无姓名时也是第一行 | `test_contact_single_email` |
| AC-05 | `experience[1].start = "2023年3月"` | 校验 / 运行 CLI | 错误含 `experience[1].start` 与 `YYYY-MM`；CLI 退出码 2；输出文件未被创建 / 覆盖 | `test_invalid_start_report_path`、`test_cli_error_does_not_overwrite` |
| AC-06 | `start="2023-13"`；`end="2023-06-01"`；`end="至今"` | 校验 | 前两者报错且含路径与 `YYYY-MM`；`至今` 合法；多个错误一并上报 | `test_invalid_month_13` |
| AC-07 | 输出文件已存在 | 合法输入不带 `--output` 运行；非法输入运行 | 合法：退出码 0、静默覆盖、不询问；非法：退出码 2、原文件字节不变、不新建 | `test_cli_default_output_overwrites_silently`、`test_cli_error_does_not_overwrite` |

### 8.2 v2.0 新增

| # | Given（前置） | When（操作） | Then（期望） | 自动化用例 |
|---|---|---|---|---|
| AC-08 | `examples/profile_full.json` | 调用 `render_html` | 以 `<!DOCTYPE html>\n<html lang="zh-CN">` 开头，含 `<meta charset="utf-8">`；`<title>张伟</title>`；下列片段按顺序出现：`<h1>张伟</h1>`、`<p class="info">后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海</p>`、`<section id="summary">`、`<h2>摘要</h2>`、`<section id="education">`、`<h3>华东师范大学 · 本科 · 计算机科学与技术（2015-09 – 2019-06）</h3>`、`<section id="experience">`、`<h3>云帆数据 · 高级后端工程师（2021-03 – 至今）</h3>`、`<li>负责订单服务重构，接口延迟下降 30%</li>`、`<section id="projects">`；以 `</html>\n` 结尾；不含 `<script`、`http://`、`https://` | `test_html_full_profile_structure` |
| AC-09 | 姓名 = `A&B <script>alert(1)</script>`；`experience[0].company` = `<b>星河</b> & "科技"`；`highlights` = `["use <div> & 'quotes'"]` | 调用 `render_html` | 输出不含 `<script`；含 `A&amp;B &lt;script&gt;alert(1)&lt;/script&gt;`、`&lt;b&gt;星河&lt;/b&gt; &amp; &quot;科技&quot;`、`use &lt;div&gt; &amp; &#x27;quotes&#x27;` | `test_html_escapes_user_text` |
| AC-10 | `examples/profile_minimal.json`（仅姓名 + 邮箱）；以及空对象 `{}` | 调用 `render_html` | 极简资料：含 `<h1>李娜</h1>`，不含 `<section id="education">`、`<section id="experience">`、`<section id="projects">`、`<section id="summary">`、不含「摘要」「暂无」；空对象：返回空字符串 | `test_html_hides_empty_sections` |
| AC-11 | 合法输入，`--format pdf` | 运行 CLI | 进程以 `SystemExit(2)` 结束（命令行退出码 2）；stderr 含 `invalid choice`；输出文件未被创建 | `test_html_invalid_format_exits_without_writing` |
| AC-12 | `examples/profile_invalid_date.json`；`resume.html` 已存在且内容为 `KEEP\n` | 运行 `--format html --output resume.html` | 返回码 2；`resume.html` 内容仍为 `KEEP\n` | `test_html_invalid_profile_does_not_overwrite` |
| AC-13 | 当前目录不存在 `resume.html` / `resume.md`，不传 `--output` | 分别运行 `--format html` 与不带 `--format` | html：生成 `resume.html`，不生成 `resume.md`；md：生成 `resume.md`，不生成 `resume.html`；传 `--output out.html` 时写到 `out.html` 且不改名 | `test_html_default_output_name`（见 Issue #4 / PR #5） |

## 9. 变更记录

| 日期 | 版本 | 变更 | 原因 / 关联 |
|---|---|---|---|
| 2026-12-24 | v1.0 | 小组阶段需求契约（FlowKit 五阶段），冻结 D1–D9，AC-01–AC-07 | 小组仓库 Issue |
| 2026-12-26 | v2.0 | 个人增量：新增 `--format html`（FR-13–FR-18、D10–D17、AC-08–AC-13）；HTML 从 Out 移入 In；默认输出名改为随格式（D17） | 个人仓库 Issue #1、PR #2 |
| 2026-12-26 | v2.0.1 | 修复 Issue #4：`--format html` 未传 `--output` 时仍写入 `resume.md`，与 D17 / AC-13 不符；`--output` 缺省改为按 `--format` 推导，补用例 `test_html_default_output_name` | PR #5（`Fixes #4`）；缺陷记录见 `docs/testing.md` 第 6 节 |
