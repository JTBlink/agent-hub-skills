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
agent-hub-cli skills install https://github.com/JTBlink/agent-hub-skills/tree/main/skills/productivity/agent-hub-cli
agent-hub-cli automations import --path ./automations/system/disk-cleanup
```

## 更新

Skill 文档及其资源一并维护。修改任务内容时更新该任务 `config/task.json` 中的 `version`。应用随版本保留默认内容快照。发布内容后，应用维护者可选择将快照更新到这个仓库的指定提交。任务运行记录、本机状态和组织私有实现由安装环境维护。

使用 [MIT 许可证](LICENSE)。
