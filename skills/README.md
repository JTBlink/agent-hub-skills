# AgentHub Skills

本仓库托管的公开 Skill。可通过 [AgentHub](https://github.com/JTBlink/agent-hub) 或 `agent-hub-cli` 安装。

## 安装方式

Skills 使用 [Agent Skills](https://agentskills.io/specification) 的 `SKILL.md` 格式。可以用 `skills` CLI 按目录发现和安装，也可以使用 Codex / Claude Code 的插件市场入口。选择一种方式即可。

```bash
# 查看此仓库可用的 Skills
npx skills add JTBlink/agent-hub-skills --list

# 通过 Codex 插件市场安装
codex plugin marketplace add JTBlink/agent-hub-skills
codex plugin add agent-hub-skills@agent-hub-skills
```

```bash
# 通过 agent-hub-cli
agent-hub-cli skills install https://github.com/JTBlink/agent-hub-skills/tree/main/skills/productivity/agent-hub-cli

# 通过 Claude Code plugin
claude plugin marketplace add JTBlink/agent-hub-skills
claude plugin install agent-hub-skills@agent-hub-skills
```

## 分类

### [Productivity](productivity/)

工作流与 Agent 管理类 Skill。

| Skill                                                | 描述                              |
| ---------------------------------------------------- | --------------------------------- |
| [agent-hub-cli](productivity/agent-hub-cli/SKILL.md) | 通过 agent-hub-cli 管理共享技能库 |

### [Engineering](engineering/)

开发工作流类 Skill，包括 [code-review](engineering/code-review/SKILL.md) 双轴审查与反馈，以及 [setup-agent-hub](engineering/setup-agent-hub/SKILL.md) 工程规则初始化。

### [In Progress](in-progress/)

测试阶段 Skill——公开征集反馈，尚未正式推广。
