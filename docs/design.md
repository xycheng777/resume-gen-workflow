# 软件设计说明书（resume_gen v2.0）

> 对应个人大作业「② 软件设计」阶段。需求依据：[requirements.md](requirements.md)、[prompt_contract.md](prompt_contract.md) 的 D1–D17。
> 本版只在 v1.0（`loader → renderer → cli`）基础上**新增一个纯函数渲染器，并给 CLI 加一个格式开关**，校验、排序、写文件逻辑全部复用。

## 1. 设计目标与约束

- 运行时零第三方依赖（Python 3.12 标准库）；新增的 HTML 转义用标准库 `html.escape`。
- **规则只有一份**：md 与 html 共享同一套"过滤空条目 → 按 `start` 稳定倒序 → 逐条渲染"逻辑，HTML 只替换"长什么样"。
- **转义集中在渲染出口**：`html_renderer` 中所有用户文本经 `_esc()`，不在调用方或 CLI 里拼 HTML。
- **失败路径先于成功路径**：延续 v1.0 的写前校验——`load_profile → validate_profile → 渲染` 全部完成才打开输出文件。
- **写死输出契约**：文档结构、类名、标签、默认文件名都写在 `prompt_contract.md`，便于测试断言，也便于 AI 产出被核对。

## 2. 系统架构图

```mermaid
flowchart LR
    A["profile.json<br/>(UTF-8 JSON)"] --> B["cli.main(argv)<br/>argparse：--input / --format / --output"]
    B --> C["loader.load_profile(path)<br/>读取 + json.loads"]
    C --> D["loader.validate_profile(obj)<br/>类型 / 日期 / highlights 校验<br/>收集全部 errors"]
    D -->|通过| E{"--format ?"}
    E -->|md| F["renderer.render(profile)<br/>过滤空条目 → sort_by_start → Markdown 文本"]
    E -->|html| G["html_renderer.render_html(profile)<br/>共用 过滤 + 稳定倒序 → HTML 文本<br/>所有文本经 _esc() 转义"]
    F --> H["写文件：UTF-8 / LF<br/>缺省 resume.md（或 --output）"]
    G --> I["写文件：UTF-8 / LF<br/>缺省 resume.html（或 --output）"]
    D -->|ValidationError| X["stderr: resume_gen: 输入错误: …<br/>return 2 · 不写文件"]
    C -->|ValidationError| X
    H -->|OSError| X
    I -->|OSError| X
```

**数据流**：`JSON 文件 → dict → 校验后的 dict →（按 --format 选择渲染器）→ 文本 → 文件`。

**失败路径**：`load_profile` / `validate_profile` 抛 `ValidationError(errors)`，`cli.main` 逐条写 stderr 并返回 2；渲染完成前不会打开输出文件，因此任何输入错误都不创建、不覆盖输出。`--format` 的取值由 `argparse` 的 `choices` 在解析阶段拦截（退出码 2）。

## 3. 模块职责

| 模块 | 职责 | 关键接口 | 依赖 |
|---|---|---|---|
| `src/resume_gen/__init__.py` | 包版本 | `__version__ = "0.2.0"` | 无 |
| `src/resume_gen/__main__.py` | `python -m resume_gen` 入口 | `raise SystemExit(main())` | `cli.main` |
| `src/resume_gen/loader.py` | 读 JSON、校验、收集全部错误（**v1.0 不变**） | `ValidationError(errors)`、`load_profile(path) -> dict`、`validate_profile(obj) -> dict`、`is_blank(v)` | `json`、`re`、`pathlib` |
| `src/resume_gen/renderer.py` | 过滤 / 稳定倒序 / Markdown 渲染（**v1.0 不变**，同时向 html 渲染器提供共享的预处理函数） | `sort_by_start(entries)`、`render(profile) -> str`、内部共享：`_iter_entries` / `_highlights` / `_date_range` / `_text` / `ENTRY_PARTS` / `LABEL_SEPARATOR` / `INFO_SEPARATOR` | `loader.is_blank` |
| `src/resume_gen/html_renderer.py` | **v2.0 新增**：把已校验资料渲染为单文件 HTML | `render_html(profile: dict) -> str`、内部 `_esc(s)`、`_entry_html(entry, section)`、`_label(entry, section)` | `html`、`renderer` 的共享函数 |
| `src/resume_gen/cli.py` | **v2.0 调整**：解析参数、按格式选渲染器、错误处理、写文件 | `build_parser()`、`main(argv) -> int`、`FORMATS = ("md", "html")` | `loader`、`renderer`、`html_renderer`、`argparse` |

### 3.1 关键内部设计

- **共享前处理**：`render_html` 对三个栏目调用 `_iter_entries(profile, section)` 过滤非对象与空条目，再 `sort_by_start()` 稳定倒序，与 `render()` 是同一组函数——D13 的"规则只有一份"由此保证。
- **转义出口唯一**：`_entry_html` 把"标签 + 日期"拼成一个字符串后整体 `_esc()`，`<li>`、`<h1>`、`<p class="info">`、`<title>` 同样只走 `_esc()`；不存在"某处忘了转义"的旁路。
- **与 Markdown 文本对齐**：HTML 的 `<h3>` 文本 = Markdown 的 `### ` 标题文本、`<p class="info">` 文本 = Markdown 信息行文本、`<li>` 文本 = Markdown 列表项文本；因此断言可以同时对照两种格式。
- **文档骨架固定**：`<!DOCTYPE html>` → `<html lang="zh-CN">` → `<head>`（charset、viewport、`<title>`、内联 `<style>`）→ `<body>` 内依次是 `<header>`、`<section id="summary">`、`<section id="education">`、`<section id="experience">`、`<section id="projects">`，以 `</html>\n` 结束。
- **空结果一致**：没有任何可输出块时 `render_html` 返回 `""`（与 `render` 一致），CLI 写出空文件并返回 0。
- **输出文件名解析（D17）**：`--output` 缺省时按格式取 `resume.md` / `resume.html`；显式给出时严格按路径写，不自动改扩展名。

## 4. 接口与数据结构

### 4.1 `html_renderer.render_html(profile: dict) -> str`

- **入参**：已经过 `validate_profile` 的 dict（函数本身不做校验，假设输入合法；与 `render` 的约定一致）。
- **返回**：完整 HTML 文本（以 `</html>\n` 结尾）；无任何可输出内容时返回 `""`；不抛业务异常（写盘、失败由 `cli` 处理）。
- **不做**：不读文件、不写文件、不访问网络、不修改入参。

### 4.2 `cli.build_parser()` 参数

| 参数 | 必填 | 默认 | 说明 |
|---|---|---|---|
| `--input PATH` | 是 | — | 输入 JSON |
| `--format {md,html}` | 否 | `md` | 输出格式；非法值由 argparse 以退出码 2 拒绝 |
| `--output PATH` | 否 | 随格式（D17） | 输出路径；显式给出时按原路径写，存在则覆盖 |

### 4.3 HTML 输出骨架（结构契约）

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{姓名 | 简历}</title>
<style>/* 内联样式：仅排版，无外链 */</style>
</head>
<body>
<header>
<h1>{姓名}</h1>
<p class="info">{title ｜ email ｜ phone ｜ location 的有值项}</p>
</header>
<section id="summary">
<h2>摘要</h2>
<p>{摘要}</p>
</section>
<section id="education">            <!-- 空则整节省略 -->
<h2>教育</h2>
<article>
<h3>{school · degree · major（start – end）}</h3>
</article>
</section>
<section id="experience">           <!-- 空则整节省略 -->
<h2>工作经历</h2>
<article>
<h3>{company · role（start – end）}</h3>
<ul>
<li>{highlight}</li>
</ul>
</article>
</section>
<section id="projects">             <!-- 空则整节省略 -->
<h2>项目</h2>
<article>
<h3>{name · role（start – end）}</h3>
<ul>
<li>{highlight}</li>
</ul>
</article>
</section>
</body>
</html>
```

以上所有 `{…}` 中的用户文本都必须被 `html.escape(value, quote=True)` 转义。`<header>` 中缺姓名时省略 `<h1>`；信息行为空时省略 `<p class="info">`；`summary` 为空白时省略整节。

## 5. 设计取舍

| 取舍点 | 选择 | 理由 | 代价 / 应对 |
|---|---|---|---|
| 复用还是重写排序 / 过滤 | **复用** `renderer` 的预处理函数 | 两个格式语义必须一致（D13），重写一遍迟早会出现"md 隐藏空节、html 却输出空节"这种漂移 | `html_renderer` 引用了 `renderer` 的下划线函数；已在两边 docstring 注明它们是包内共享实现细节，包外不依赖 |
| 模板引擎 | **不引入** jinja2 等 | 运行时零依赖（NFR-01）；结构固定、无循环嵌套逻辑，字符串拼接足够 | 拼接带来的转义风险由"唯一出口 `_esc()`"兜住，并有 AC-09 测试 |
| 转义放在哪 | **渲染器出口统一转义** | 只在拼 HTML 的地方转义一次，避免"上游转、下游又拼标签"的错位 | 每次新增输出字段必须记得过 `_esc()`；代码审查清单里单列一条 |
| 默认输出文件名 | **随格式变化**（D17） | `--format html` 写进 `resume.md` 是明显的误用坑；按格式给默认名更符合直觉 | 与 v1.0 文档描述的"默认 resume.md"有出入——已在 v2.0 规格里明确写死，并加 AC-13 |
| `summary` 中的换行 | **不转 `<br>`**，按 HTML 默认折叠 | 保持实现简单、输出可预测（NFR-02）；多行排版不属于本期范围 | 在 Out 与 D15 中写明限制 |
| 样式 | **一个内联 `<style>`，极小排版** | 单文件离线可看、可打印；不做主题系统 | 自定义样式模板留到后续需求，已列入 Out |

## 6. 原型（设计阶段产物）

`prototype/prototype_html.py`：单文件脚本，不导入正式包，用 3 组虚构数据打印 HTML 骨架，用于设计阶段确认"长什么样、转义是否生效"：

1. 完整资料（姓名、联系方式、摘要、一条工作经历含 highlights）；
2. 缺失场景（只有姓名 + 邮箱）；
3. 边界场景（姓名含 `A&B <script>…`，highlight 含 `&` 与引号）。

原型的范围裁剪（有意为之，正式实现已补全）：原型只渲染 `summary` 与 `experience` 两节、默认不实现空条目过滤与数据校验、不做默认文件名逻辑。设计评审时据此确认：正式实现必须覆盖 `education` / `experience` / `projects` 三节并复用 v1.0 的校验与过滤——这一点记录在 [ai-collaboration.md](ai-collaboration.md)。

## 7. 测试与验收的对应关系

| 设计点 | 验证方式 |
|---|---|
| HTML 文档结构、栏目顺序、无脚本无外链 | AC-08 → `test_html_full_profile_structure` |
| 用户文本全部转义 | AC-09 → `test_html_escapes_user_text` |
| 空节隐藏、空结果返回空串 | AC-10 → `test_html_hides_empty_sections` |
| 非法 `--format` 在解析阶段拒绝且不写文件 | AC-11 → `test_html_invalid_format_*` |
| 写入失败路径与 md 一致 | AC-12 → `test_html_invalid_profile_does_not_overwrite` |
| 默认输出文件名随格式 | AC-13 → `test_html_default_output_name` |
| Markdown 不回归 | AC-01–AC-07 → 原 8 个用例全部保持通过 |

**判断：设计阶段把"哪些规则共用一份实现、哪些文本必须转义、输出文件名怎么推导"写成可断言的契约，后面的编码与审查才有的放矢。**
