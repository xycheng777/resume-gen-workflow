"""把已校验的 JSON 简历渲染成单文件 HTML（v2.0 新增，仅依赖标准库）。"""

from __future__ import annotations

import html

from .renderer import (
    ENTRY_PARTS,
    INFO_SEPARATOR,
    LABEL_SEPARATOR,
    _date_range,
    _highlights,
    _iter_entries,
    _text,
    sort_by_start,
)

FALLBACK_TITLE = "简历"
CONTACT_FIELDS = ("email", "phone", "location")
SECTION_TITLES = (
    ("education", "教育"),
    ("experience", "工作经历"),
    ("projects", "项目"),
)

# 内联样式：单文件交付，不引用任何外部资源（无字体链接、无脚本）。
STYLE = """\
body { max-width: 720px; margin: 2rem auto; padding: 0 1rem; color: #222; font-family: "Segoe UI", "Microsoft YaHei", sans-serif; line-height: 1.6; }
h1 { margin: 0 0 .25rem; font-size: 1.8rem; }
h2 { margin: 1.75rem 0 .5rem; font-size: 1.15rem; border-bottom: 1px solid #ddd; padding-bottom: .25rem; }
h3 { margin: 1rem 0 .25rem; font-size: 1rem; }
.info { margin: 0; color: #555; }
ul { margin: .25rem 0 0; padding-left: 1.25rem; }
"""


def _esc(value: str) -> str:
    """HTML 转义用户文本（& < > " '）。"""

    return html.escape(value, quote=True)


def _label(entry: dict, section: str) -> str:
    parts = (_text(entry.get(field)) for field in ENTRY_PARTS[section])
    return LABEL_SEPARATOR.join(part for part in parts if part)


def _entry_html(entry: dict, section: str) -> str:
    label = _label(entry, section)
    dates = _date_range(entry)
    title = f"{label}（{dates}）" if label else f"（{dates}）"
    lines = ["<article>", f"<h3>{_esc(title)}</h3>"]
    if section != "education":
        highlights = _highlights(entry)
        if highlights:
            lines.append("<ul>")
            lines.extend(f"<li>{_esc(item)}</li>" for item in highlights)
            lines.append("</ul>")
    lines.append("</article>")
    return "\n".join(lines)


def render_html(profile: dict) -> str:
    """渲染独立 HTML 简历；没有任何可输出内容时返回空字符串（与 Markdown 一致）。"""

    blocks: list[str] = []

    name = _text(profile.get("name"))
    contact = profile.get("contact")
    if not isinstance(contact, dict):
        contact = {}
    info_values = [_text(profile.get("title"))]
    info_values.extend(_text(contact.get(field)) for field in CONTACT_FIELDS)
    info_line = INFO_SEPARATOR.join(value for value in info_values if value)

    header_lines: list[str] = []
    if name:
        header_lines.append(f"<h1>{_esc(name)}</h1>")
    if info_line:
        header_lines.append(f'<p class="info">{_esc(info_line)}</p>')
    if header_lines:
        blocks.append("<header>\n" + "\n".join(header_lines) + "\n</header>")

    summary = _text(profile.get("summary"))
    if summary:
        blocks.append(
            '<section id="summary">\n<h2>摘要</h2>\n'
            f"<p>{_esc(summary)}</p>\n</section>"
        )

    for section, title in SECTION_TITLES:
        entries = sort_by_start(_iter_entries(profile, section))
        if not entries:
            continue
        body = "\n".join(_entry_html(entry, section) for entry in entries)
        blocks.append(f'<section id="{section}">\n<h2>{title}</h2>\n{body}\n</section>')

    if not blocks:
        return ""

    document_title = _esc(name) if name else FALLBACK_TITLE
    head = (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{document_title}</title>\n"
        "<style>\n"
        f"{STYLE}"
        "</style>\n"
        "</head>\n"
    )
    body = "\n".join(blocks)
    return f"{head}<body>\n{body}\n</body>\n</html>\n"
