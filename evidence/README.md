# evidence/ —— 原始证据归档

本目录存放**真实运行结果**的原始记录，供 [docs/testing.md](../docs/testing.md) 与 README 的验收对照表引用。约定：文件名体现来源与时间；内容只粘贴实际输出，不手工美化。

| 文件 | 产生时间 | 对应内容 | 状态 |
|---|---|---|---|
| `pytest-local.txt` | 2026-12-26 | 本地 `python -m pytest -v` 完整输出（13 passed，PR #3 状态） | 已有 |
| `acceptance-local.txt` | 2026-12-26 | 干净目录中按 AC 逐条运行 CLI 的完整命令与输出 | 已有 |
| `pytest-after-fix.txt` | 2026-12-26 | PR #5 修复后本地 `python -m pytest -v` 输出（14 passed） | 已有 |
| `ci-pr2.txt` | 2026-12-26 | GitHub Actions run 51942969460（PR #2，3.12/3.13 各 8 passed）日志摘录 | 已有 |
| `ci-pr3.txt` | 2026-12-26 | GitHub Actions run 51943109290（PR #3，3.12/3.13 各 13 passed）日志摘录 | 已有 |
| `ci-main-pr3.txt` | 2026-12-26 | GitHub Actions run 51943201130（main，PR #3 合并后，13 passed）日志摘录 | 已有 |
| `ci-pr5.txt` | 2026-12-26 | GitHub Actions run 51943308656（PR #5，3.12/3.13 各 14 passed）日志摘录 | 已有 |
| `ci-main-pr5.txt` | 2026-12-26 | GitHub Actions run 51943378980（main，PR #5 合并后，14 passed）日志摘录 | 已有 |
| `pr-reviews.md` | 2026-12-26 | PR #2 / #3 / #5 页面审查意见原文与链接 | 已有 |

CI / PR 证据的归档方式（任选其一，推荐都做）：

1. 在 GitHub 的 Actions run 页面点右上角齿轮 → **Download log archive**，解压后把主日志复制成 `ci-*.txt`；
2. 或截图保存为 `ci-*.png` / `pr3-review.png`，放在本目录，并在 `docs/testing.md` 中引用。

注意：不要把 GitHub 登录态、token、cookie 等任何凭据截进图里。
