# AgentHub Skills 与自动化任务

AgentHub 的公开 Skills 与自动化任务模板。内容在这里维护和发布，桌面应用、CLI 以及任务运行器由 [AgentHub](https://github.com/JTBlink/agent-hub) 提供。

- [Skills](skills/) 按用途组织，每个 Skill 以 `SKILL.md` 为入口，配套引用和脚本与 Skill 一起发布。
- [自动化任务](automations/) 按场景组织。每个任务以 `TASK.md` 说明用途，以 `config/task.json` 声明版本、日程、依赖和文件。安装后处于暂停状态，请先确认项目、参数和日程。

## 安装

Codex 可使用 `codex plugin marketplace add JTBlink/agent-hub-skills`，再运行 `codex plugin add agent-hub-skills@agent-hub-skills`。Claude Code 可使用以下指令：

```text
/plugin install agent-hub-skills --marketplace JTBlink/agent-hub-skills
```

也可以用 `npx skills add JTBlink/agent-hub-skills --list` 查看 Skills。详见 [Skills 安装说明](skills/)。

在 AgentHub 的「发现 → 自动化任务 → Git 安装」填入 `https://github.com/JTBlink/agent-hub-skills`，先预览，再选择任务安装。

可按 URL 安装单个 Skill，也可按目录导入单个任务：

```sh
agent-hub-cli skills install https://github.com/JTBlink/agent-hub-skills/tree/main/skills/engineering/code-review
agent-hub-cli automations import --path ./automations/system/disk-cleanup
```

`agent-hub-cli` Skill 随 AgentHub 应用发布，在桌面的管理 Skill 卡片安装。未安装桌面应用时，运行 `npx skills add https://github.com/JTBlink/agent-hub/tree/main/products/skills/cli`。

## 更新

| 仓库 | 维护范围 |
| --- | --- |
| [JTBlink/agent-hub-skills](https://github.com/JTBlink/agent-hub-skills) | Skills、任务模板、Codex 和 Claude Code 插件清单 |
| [JTBlink/agent-hub](https://github.com/JTBlink/agent-hub) | 桌面应用、CLI 及其 Skill、SDK、任务运行器和内置默认内容 |

Skill 文档及其资源一并维护。修改任务内容时更新该任务 `config/task.json` 中的 `version`。新内容可以独立分发，需要随应用或 SDK 发布时，按 [AgentHub 产品开发指南](https://github.com/JTBlink/agent-hub/blob/main/docs/product-development.md) 更新默认内容快照。

使用 [MIT 许可证](LICENSE)。
