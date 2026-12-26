"""--format html 的渲染与 CLI 行为测试（v2.0 新增）。"""

from __future__ import annotations

import copy
import json

import pytest

from resume_gen.cli import main
from resume_gen.html_renderer import render_html


def test_html_full_profile_structure(full_profile: dict) -> None:
    text = render_html(full_profile)
    assert text.startswith('<!DOCTYPE html>\n<html lang="zh-CN">')
    assert '<meta charset="utf-8">' in text
    assert "<title>张伟</title>" in text
    markers = [
        "<h1>张伟</h1>",
        '<p class="info">后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海</p>',
        '<section id="summary">',
        "<h2>摘要</h2>",
        '<section id="education">',
        "<h3>华东师范大学 · 本科 · 计算机科学与技术（2015-09 – 2019-06）</h3>",
        '<section id="experience">',
        "<h3>云帆数据 · 高级后端工程师（2021-03 – 至今）</h3>",
        "<li>负责订单服务重构，接口延迟下降 30%</li>",
        '<section id="projects">',
    ]
    positions = [text.index(marker) for marker in markers]
    assert positions == sorted(positions)
    assert text.endswith("</html>\n")
    assert "<script" not in text
    assert "http://" not in text and "https://" not in text


def test_html_escapes_user_text(full_profile: dict) -> None:
    profile = copy.deepcopy(full_profile)
    profile["name"] = "A&B <script>alert(1)</script>"
    profile["experience"][0]["company"] = '<b>星河</b> & "科技"'
    profile["experience"][0]["highlights"] = ["use <div> & 'quotes'"]
    text = render_html(profile)
    assert "<script" not in text
    assert "A&amp;B &lt;script&gt;alert(1)&lt;/script&gt;" in text
    assert "&lt;b&gt;星河&lt;/b&gt; &amp; &quot;科技&quot;" in text
    assert "use &lt;div&gt; &amp; &#x27;quotes&#x27;" in text


def test_html_hides_empty_sections(minimal_profile: dict) -> None:
    text = render_html(minimal_profile)
    assert "<h1>李娜</h1>" in text
    assert '<section id="education">' not in text
    assert '<section id="experience">' not in text
    assert '<section id="projects">' not in text
    assert '<section id="summary">' not in text
    assert "摘要" not in text
    assert "暂无" not in text
    assert render_html({}) == ""


def test_html_invalid_format_exits_without_writing(
    full_profile: dict, tmp_path, capsys
) -> None:
    source = tmp_path / "profile.json"
    source.write_text(json.dumps(full_profile, ensure_ascii=False), encoding="utf-8")
    output = tmp_path / "out.md"
    with pytest.raises(SystemExit) as excinfo:
        main(["--input", str(source), "--format", "pdf", "--output", str(output)])
    assert excinfo.value.code == 2
    assert not output.exists()
    assert "invalid choice" in capsys.readouterr().err


def test_html_invalid_profile_does_not_overwrite(
    full_profile: dict, tmp_path
) -> None:
    profile = copy.deepcopy(full_profile)
    profile["experience"][1]["start"] = "2023年3月"
    source = tmp_path / "bad.json"
    source.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
    output = tmp_path / "resume.html"
    before = "KEEP\n"
    output.write_text(before, encoding="utf-8", newline="\n")

    code = main(["--input", str(source), "--format", "html", "--output", str(output)])

    assert code == 2
    assert output.read_text(encoding="utf-8") == before


def test_html_default_output_name(full_profile: dict, tmp_path, monkeypatch) -> None:
    source = tmp_path / "profile.json"
    source.write_text(json.dumps(full_profile, ensure_ascii=False), encoding="utf-8")

    # --format html 未传 --output：写 resume.html，不产生 resume.md。
    html_dir = tmp_path / "html"
    html_dir.mkdir()
    monkeypatch.chdir(html_dir)
    assert main(["--input", str(source), "--format", "html"]) == 0
    generated = html_dir / "resume.html"
    assert generated.exists()
    assert not (html_dir / "resume.md").exists()
    assert generated.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")

    # 默认格式仍写 resume.md，不产生 resume.html。
    md_dir = tmp_path / "md"
    md_dir.mkdir()
    monkeypatch.chdir(md_dir)
    assert main(["--input", str(source)]) == 0
    assert (md_dir / "resume.md").exists()
    assert not (md_dir / "resume.html").exists()

    # 显式 --output 优先，不按格式改名。
    target = tmp_path / "custom.md"
    assert main(["--input", str(source), "--format", "html", "--output", str(target)]) == 0
    assert target.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
