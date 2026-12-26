# 个人贡献说明与实践总结（个人大作业）

> 对应提交要求："小组合作的任务，每位同学须独立提交个人贡献说明及实践总结。"
> 本仓库是**个人独立提交**的仓库：基线代码与 v1.0 需求契约来自小组项目 resume-gen，v2.0 的需求增量、设计、实现、测试、CI 与全部文档均由本人独立完成并留痕。AI 的参与方式与比例见 [ai-collaboration.md](ai-collaboration.md)。

## 1. 基线来源与范围划分

| 内容 | 来源 | 说明 |
|---|---|---|
| v1.0 代码：`loader.py`、`renderer.py`、既有 8 个测试、`examples/` | 小组项目 resume-gen（公开仓库，见 README 链接区） | 作为起点**原样迁入**并保留基线提交记录，不在本次增量中改动；v1.0 的 D1–D9、AC-01–AC-07 继续有效 |
| 7 阶段工作流、工具链与环境配置 | 本人在小组 5 阶段 FlowKit 工作流基础上重新设计 | 拆分"编码 / 版本管理"、"测试 / 质量保障"，新增"软件交付"；见 [workflow.md](workflow.md)、[toolchain.md](toolchain.md) |
| v2.0 需求增量：`--format html`（FR-13–FR-18、D10–D17、AC-08–AC-13） | 本人独立完成 | 需求规格、验收标准、变更记录见 [requirements.md](requirements.md)、[prompt_contract.md](prompt_contract.md) |
| 设计与原型：`prototype/prototype_html.py`、[design.md](design.md) | 本人独立完成 | 架构图、HTML 结构契约、设计取舍 |
| 实现：`html_renderer.py`、`cli.py` 的 `--format` / 默认输出名逻辑 | 本人独立完成（AI 按契约起草，本人复核） | 提交历史见 `feat/html-output`、`fix/html-default-output` 分支 |
| 测试：`tests/test_html.py`（6 个新用例） | 本人独立完成 | 含 AC-13 的回归用例（PR #5 补入） |
| CI 与质量门禁：`.github/workflows/ci.yml`（3.12 / 3.13 矩阵）、分支保护、PR 模板、缺陷 Issue #4 闭环 | 本人独立完成 | 记录见 [testing.md](testing.md) 第 4、6 节 |
| 总结类文档：反思、测试报告、AI 协作记录、本说明 | 本人独立完成 | 见 `docs/` |

## 2. 本人实际完成的工作

1. **设计并写下 7 阶段个性化工作流**：把小组 5 阶段拆成 7 段、补上缺失的"软件交付"，每阶段定义输入 / 操作 / 输出 / 验收条件、工具与自动化衔接、AI 角色和人工门禁（`docs/workflow.md`）。
2. **提出并冻结 v2.0 需求增量**：在 Issue #1 中确认 `--format html` 的范围、AC-08–AC-13 与冻结决策 D10–D17；把 v1.0 中属于 Out 的 HTML 导出正式变更为 In，并在 `requirements.md` 第 9 节留下变更记录（覆盖"需求变化时更新规格"的要求）。
3. **完成设计与原型**：单文件原型验证 3 组场景；`design.md` 固化 HTML 结构与转义出口设计。
4. **完成编码与测试**：以"先失败测试、再实现、小步提交"的方式在特性分支完成 5+ 次规范提交；新增 5 个用例覆盖 AC-08–AC-12；本地 `pytest -v` 13 passed。
5. **跑通 GitHub 协作流程**：开 Issue → 设计 PR → 特性 PR → 代码审查意见与处理 → Create a merge commit → CI 矩阵 → 分支保护。
6. **发现并跟踪一个真实缺陷**：核对 AC 追踪表时发现 AC-13 缺用例且实现与 D17 不符，开 Issue #4，按 `fix/` 分支 + `Fixes #4` 的流程修复（PR #5，补 `test_html_default_output_name`，最终 14 passed）。
7. **交付与验收**：README 安装使用说明、三组样例输出、干净目录复跑记录（`evidence/acceptance-local.txt`）、AC → 证据对照表；完成反思文档。

## 3. 证据索引

| 内容 | 位置 |
|---|---|
| 需求规格 Issue（v2.0） | 仓库 Issue #1（链接见 README） |
| 设计与编码 PR | PR #2（docs/v2-spec-design）、PR #3（feat/html-output） |
| 缺陷 Issue 与修复 PR | Issue #4、PR #5（fix/html-default-output） |
| 提交历史 | `main` 的 merge commit 与特性分支上的 Conventional Commits |
| 测试原始记录 | `evidence/pytest-local.txt`、`evidence/acceptance-local.txt` |
| CI 运行 | GitHub Actions（链接见 README 的"GitHub 记录"区） |
| 反思与协作 | [reflection.md](reflection.md)、[ai-collaboration.md](ai-collaboration.md) |

## 4. AI 使用声明

AI 编码助手按 `prompt_contract.md` 承担文档与代码初稿的起草；本人在需求冻结、设计评审、逐条 diff 复核、提交与合并、缺陷判断与验收上做了所有决定。增量部分的 AI / 人工贡献比例估算为约 70% / 30%（依据与细目见 `ai-collaboration.md` 第 5 节）。所有提交由本人账号完成，未由 AI 直接执行任何 Git 写操作。

**判断：当 AI 可以替人写大部分代码时，"个人贡献"会越来越体现在需求取舍、契约定义、质量门禁与对结果负责上——这些恰恰是工具替不了的。**
