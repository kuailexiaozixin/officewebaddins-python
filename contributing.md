# Contributing Guide

感谢你愿意为 `officewebaddins-python` 贡献！

## 本仓库维护规范

本仓库是 **Agent Skill** 的开源发布仓库，技能本体位于 `skills/OfficeWebAddIns-Python/`（gh skill 规范结构）。本地开发时技能为 root 结构（`技能/SKILL.md`），通过 git worktree 虚拟发布树同步到 `skills/<name>/`。

## 提交内容约定

- **技能逻辑变更**：修改 `skills/OfficeWebAddIns-Python/` 下的 SKILL.md / docs / references / scripts / assets，并同步更新根目录 CHANGELOG.md（semver 顺延）。
- **版本号同步**：`SKILL.md` frontmatter `version:` 与 CHANGELOG 保持一致的 semver。
- **不提交运行时产物**：`.venv/`、`__pycache__/`、`*.log`、`*.sesskey`、`*.bak*` 等一律不入库（已由 .gitignore 兜底）。

## 流程

1. Fork 本仓库并创建特性分支
2. 提交前运行 `python -m py_compile` 校验改动脚本语法
3. 更新 CHANGELOG.md
4. 提交并推送，创建 Pull Request

## 提交信息规范

- `feat:` 新功能
- `fix:` 修复
- `docs:` 文档
- `refactor:` 重构
- `chore:` 杂项（依赖、配置）
