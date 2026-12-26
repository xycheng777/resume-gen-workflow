"""resume_gen 的命令行入口：解析参数 → 读取校验 → 渲染 → 写文件。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .html_renderer import render_html
from .loader import ValidationError, load_profile, validate_profile
from .renderer import render

FORMATS = ("md", "html")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume_gen",
        description="读取 JSON 个人资料，生成 Markdown 或单文件 HTML 简历；输入非法时不写入、不覆盖输出文件。",
    )
    parser.add_argument("--input", required=True, type=Path, help="输入 JSON 文件的路径")
    parser.add_argument(
        "--format",
        choices=FORMATS,
        default="md",
        help="输出格式：md（默认，Markdown）或 html（单文件 HTML）",
    )
    parser.add_argument(
        "--output",
        default=None,
        type=Path,
        help="输出文件路径（缺省：md 为 resume.md，html 为 resume.html；已存在则直接覆盖）",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # D17：未显式给出 --output 时，默认输出文件名随格式变化。
    output = args.output if args.output is not None else Path(f"resume.{args.format}")

    try:
        profile = load_profile(args.input)
        validate_profile(profile)
        content = render_html(profile) if args.format == "html" else render(profile)
        # 只有全部校验通过并且渲染完成后，才打开输出文件。
        with output.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    except ValidationError as exc:
        for message in exc.errors:
            print(message, file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"resume_gen: 输入错误: {exc}", file=sys.stderr)
        return 2
    return 0
