"""v2.0 设计阶段原型：验证「单文件 HTML 输出」的最小结构与转义行为。

设计阶段产物，不随包发布，也不被测试导入；正式实现见
``src/resume_gen/html_renderer.py``。运行：``python prototype/prototype_html.py``。

三组虚构场景（与 docs/design.md 对应）：
1. 完整资料：所有栏目齐全；
2. 缺失场景：只有姓名 + 邮箱，其余栏目为空；
3. 边界场景：字段里含 ``<script>``、``&``、引号，验证全部被转义。
"""

from __future__ import annotations

import html

FULL = {
    "name": "张伟",
    "title": "后端工程师",
    "contact": {"email": "zhangwei@example.com", "phone": "138-0000-0000", "location": "上海"},
    "summary": "热爱工程实践的后端工程师。",
    "experience": [
        {"company": "云帆数据", "role": "高级后端工程师", "start": "2021-03", "end": "至今",
         "highlights": ["设计可观测性平台"]},
    ],
}

MINIMAL = {"name": "李娜", "contact": {"email": "lina@example.com"}}

ESCAPE = {
    "name": "A&B <script>alert(1)</script>",
    "summary": 'quotes: " 与 \'',
    "experience": [
        {"company": "<b>星河</b>", "role": "实习", "start": "2020-01", "end": "2020-06",
         "highlights": ["use <div> & 'quotes'"]},
    ],
}

STYLE = "body { max-width: 720px; margin: 2rem auto; font-family: sans-serif; }\n"


def esc(value: str) -> str:
    """用户文本一律经过此函数进入 HTML。"""

    return html.escape(value, quote=True)


def label_of(entry: dict) -> str:
    return " · ".join(part for part in (entry.get("company", ""), entry.get("role", "")) if part)


def prototype(profile: dict) -> str:
    """把已校验的资料拼成单文件 HTML 字符串。"""

    blocks: list[str] = []
    name = (profile.get("name") or "").strip()
    head_lines: list[str] = []
    if name:
        head_lines.append(f"<h1>{esc(name)}</h1>")
    contact = profile.get("contact") or {}
    info = " ｜ ".join(v for v in (contact.get("email"), contact.get("phone"), contact.get("location")) if v)
    if info:
        head_lines.append(f'<p class="info">{esc(info)}</p>')
    if head_lines:
        blocks.append("<header>\n" + "\n".join(head_lines) + "\n</header>")

    summary = (profile.get("summary") or "").strip()
    if summary:
        blocks.append(f'<section id="summary">\n<h2>摘要</h2>\n<p>{esc(summary)}</p>\n</section>')

    entries = profile.get("experience") or []
    if entries:
        articles: list[str] = []
        for entry in entries:
            dates = f'{entry["start"]} – {entry.get("end") or ""}'.strip()
            title = f"{label_of(entry)}（{dates}）"
            lines = ["<article>", f"<h3>{esc(title)}</h3>"]
            highlights = entry.get("highlights") or []
            if highlights:
                lines.append("<ul>")
                lines.extend(f"<li>{esc(item)}</li>" for item in highlights)
                lines.append("</ul>")
            lines.append("</article>")
            articles.append("\n".join(lines))
        blocks.append('<section id="experience">\n<h2>工作经历</h2>\n' + "\n".join(articles) + "\n</section>")

    if not blocks:
        return ""
    title = esc(name) if name else "简历"
    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        f"<title>{title}</title>\n"
        f"<style>\n{STYLE}</style>\n"
        "</head>\n"
        "<body>\n" + "\n".join(blocks) + "\n</body>\n</html>\n"
    )


if __name__ == "__main__":
    for title, sample in (("场景1 完整资料", FULL), ("场景2 缺失场景", MINIMAL), ("场景3 边界场景", ESCAPE)):
        print(f"===== {title} =====")
        print(prototype(sample))
