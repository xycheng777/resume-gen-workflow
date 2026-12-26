# 审查意见归档（按 PR 页面实际评论复制）

## PR #2 review（COMMENTED，2026-12-26T11:45:41Z）

链接：https://github.com/xycheng777/resume-gen-workflow/pull/2#pullrequestreview-6514182807

> 抽看 docs/requirements.md 与 prompt_contract.md：D10–D17 与 AC-08–AC-13 一一对应，design.md 的 HTML 结构契约与 AC-08 断言顺序一致；原型 prototype_html.py 只覆盖摘要与工作经历两节，属设计阶段的范围裁剪，正式实现须按 FR-15 覆盖三个栏目。建议合并。

## PR #3 review（COMMENTED，2026-12-26T11:46:58Z）

链接：https://github.com/xycheng777/resume-gen-workflow/pull/3#pullrequestreview-6514187878

> 两点意见：
> 1）cli.py 中 --output 默认值仍是 Path("resume.md")，未按 D17 随 --format 推导；`--format html` 不传 --output 时会把 HTML 写进 resume.md，与 AC-13 不符。
> 2）tests/test_html.py 的 5 个用例都在显式传 --output 的前提下测试，缺 AC-13 的默认文件名用例，所以上面这个问题没被拦住。
> 按流程不在本 PR 顺手改：另开 Issue #4 跟踪，由 fix 分支先补失败用例再修实现。其余部分：转义集中在 _esc()、错误路径不写文件、无第三方依赖，符合契约。

## PR #5 review（COMMENTED，2026-12-26T11:48:41Z）

链接：https://github.com/xycheng777/resume-gen-workflow/pull/5#pullrequestreview-6514194648

> 复看修复内容：PR 先新增 test_html_default_output_name 并确认在修复前失败（1 failed, 13 passed），再由 fix 提交把 --output 缺省值改为 None、未给出时按 resume.{format} 解析，修复后本地 14 passed；显式 --output 不被改名、md 默认仍写 resume.md，AC-13 追踪表、缺陷记录与变更记录已同步。CI 的 test (3.12) / test (3.13) 均为 green，建议合并。
