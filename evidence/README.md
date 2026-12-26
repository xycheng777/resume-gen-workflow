# evidence/ —— 原始证据归档

本目录存放**真实运行结果**的原始记录，供 [docs/testing.md](../docs/testing.md) 与 README 的验收对照表引用。约定：文件名体现来源与时间；内容只粘贴实际输出，不手工美化。

| 文件 | 产生时间 | 对应内容 | 状态 |
|---|---|---|---|
| `pytest-local.txt` | 2026-12-26 | 本地 `python -m pytest -v` 完整输出（13 passed，PR #3 状态） | 已有 |
| `acceptance-local.txt` | 2026-12-26 | 干净目录中按 AC 逐条运行 CLI 的完整命令与输出 | 已有 |
| `pytest-after-fix.txt` | 2026-12-26 | PR #5 修复后本地 `python -m pytest -v` 输出（14 passed） | 已有 |
| `ci-pr3.txt` / `ci-main.txt` 等 | push 后 | GitHub Actions 运行结果（日志导出或页面截图说明） | 待补 |
| `pr3-review.md`（可选） | 审查后 | 粘贴 PR #3 页面上的审查意见与回复 | 待补 |

CI / PR 证据的归档方式（任选其一，推荐都做）：

1. 在 GitHub 的 Actions run 页面点右上角齿轮 → **Download log archive**，解压后把主日志复制成 `ci-*.txt`；
2. 或截图保存为 `ci-*.png` / `pr3-review.png`，放在本目录，并在 `docs/testing.md` 中引用。

注意：不要把 GitHub 登录态、token、cookie 等任何凭据截进图里。
