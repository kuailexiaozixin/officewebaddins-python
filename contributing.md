# Contributing Guide

感谢你愿意为 `officewebaddins-python` 贡献！

## 本仓库维护规范

本仓库是 **Agent Skill** 的开源发布仓库。技能本体为根目录结构（`SKILL.md` + `docs/`、`references/`、`scripts/`、`assets/`、`examples/`、`fasthtml-support/`）。

本仓库只发布**原创内容**。开源引用的目录（`examples/PiForExcel/`、`examples/Pi4Word/`、`Office-Add-in-samples/`、`office-js-docs-pr-main/`、`office-js-docs-reference-main/`）来自各自的 GitHub 开源仓库，版权归原作者/微软所有，**不以文件形式入库**，仅以 README 占位指向来源仓库链接。

## 提交内容约定

- **技能逻辑变更**：修改 `SKILL.md` / `docs/` / `references/` / `scripts/` / `assets/` / `examples/viz-excel/` / `fasthtml-support/`，并同步更新根目录 `CHANGELOG.md`（semver 顺延）。
- **版本号同步**：`SKILL.md` frontmatter `version:` 与 `CHANGELOG.md` 保持一致的 semver。
- **不提交运行时产物与敏感信息**：`.venv/`、`__pycache__/`、`*.log`、`*.sesskey`、`*.bak*`、证书私钥（`*.pem`/`*.key`）、`provider-login-*.js`（OAuth 登录 bundle）等一律不入库（已由 `.gitignore` 兜底）。
- **不搬运开源代码**：新增的开源引用一律用 README 占位 + 来源链接，不将第三方仓库文件直接入库。

## 流程

1. Fork 本仓库并创建特性分支
2. 提交前运行 `python -m py_compile` 校验改动脚本语法
3. 更新 `CHANGELOG.md`
4. 提交并推送，创建 Pull Request

## 提交信息规范

- `feat:` 新功能
- `fix:` 修复
- `docs:` 文档
- `refactor:` 重构
- `chore:` 杂项（依赖、配置）
