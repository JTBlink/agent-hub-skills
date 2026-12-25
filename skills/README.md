# AgentHub 技能

本仓库托管公开技能。可通过 [AgentHub](https://github.com/JTBlink/agent-hub) 或 `agent-hub-cli` 安装。

## 安装方式

技能使用 [Agent Skills](https://agentskills.io/specification) 的 `SKILL.md` 格式。可以用 `skills` CLI 按目录发现和安装，也可以使用 Codex 或 Claude Code 的插件市场入口。选择一种方式即可。

```bash
# 查看此仓库可用的技能
npx skills add JTBlink/agent-hub-skills --list

# 通过 Codex 插件市场安装
codex plugin marketplace add JTBlink/agent-hub-skills
codex plugin add agent-hub-skills@agent-hub-skills
```

```bash
# 通过 agent-hub-cli
agent-hub-cli skills install https://github.com/JTBlink/agent-hub-skills/tree/main/skills/engineering/code-review

# 通过 Claude Code 插件安装
claude plugin marketplace add JTBlink/agent-hub-skills
claude plugin install agent-hub-skills@agent-hub-skills
```

`agent-hub-cli` Skill 随 AgentHub 应用发布，在桌面的管理 Skill 卡片安装。未安装桌面应用时，运行 `npx skills add https://github.com/JTBlink/agent-hub/tree/main/products/skills/cli`。

## 技能目录

| 分类 | 可用技能 |
| --- | --- |
| [工程开发](engineering/) | `code-review`、`setup-agent-hub` |
| [测试阶段](in-progress/) | 暂无测试中的技能 |

## 目录约定

每项技能使用 `skills/<分类>/<技能名>/SKILL.md` 作为入口。按需在同一技能目录中放置补充文档 `references/`、脚本 `scripts/`、模板 `assets/` 和界面元数据 `agents/`。新增技能时，在对应分类的索引中登记，并核对插件清单中的技能路径。
