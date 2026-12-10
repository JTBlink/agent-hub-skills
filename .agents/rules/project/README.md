# 项目规则

## 项目结构

本仓库用于分发 AgentHub 技能、插件清单和自动化任务模板。桌面应用、CLI 和任务运行时在独立的 `JTBlink/agent-hub` 仓库维护。

- `skills/<category>/<skill>/` 存放各技能的 `SKILL.md`，以及配套的 `references/` 或 `scripts/`。任务文件检查器及其单元测试位于 `skills/productivity/agent-hub-cli/scripts/`。
- `automations/engineering/` 存放工程工作流，`automations/system/` 存放系统工具，`automations/_shared/` 存放共享的启动与状态适配器。
- `.agents/plugins/` 和 `.claude-plugin/` 分别存放 Codex 和 Claude Code 的插件市场清单。

各目录的发布内容与入口见 [Skills 说明](../../../skills/README.md)和[自动化任务说明](../../../automations/README.md)。提交、拉取请求和主线收尾见 [Git 工作流](git-workflow.md)。

## 本地开发与测试

本仓库无需构建。仓库内的验证入口为本地 CLI、Python 单元测试和 Shell 语法检查。

- 修改规则或文档后核对相对链接、适用范围和 `git diff --check`。
- 修改 Skill 或插件清单时，检查 `SKILL.md` 的名称和描述、配套资源的相对路径，以及清单中显式声明的 Skill 目录。

在 Git 仓库根目录按改动范围运行以下命令。

- `agent-hub-cli automations audit --path ./automations` 检查能否发现任务以及任务对共享运行时的使用情况，检查过程不会执行任务。
- `python3 -m unittest discover -s skills/productivity/agent-hub-cli/scripts -p 'test_*.py'` 使用 Python 标准库的 `unittest` 运行任务文件检查器的单元测试。新增用例时，测试模块命名为 `test_*.py`，测试方法以 `test_` 开头。
- 修改 Issue 或 MR 自动化时，运行对应的单元测试。
  - Issue 处理使用 `python3 -m unittest discover -s automations/engineering/agent-issue-processing/tests -p 'test_*.py'`。
  - MR 处理使用 `python3 -m unittest discover -s automations/engineering/agent-mr-processing/scripts -p 'test_*.py'`。
- `sh -n automations/system/git-status/scripts/run.sh` 检查入口脚本的语法。验证其他脚本时，将示例路径替换为实际修改的脚本路径。

### 本地导入验收

- `agent-hub-cli automations import --path ./automations/system/git-status` 将示例任务导入本地。导入后任务默认暂停，运行前先核对项目绑定、参数和调度设置。

## 编码与打包规范

包名使用小写字母，单词之间用连字符连接。Python 使用四空格缩进，JSON 使用两空格缩进。跨平台任务入口使用可移植的 `sh`，路径加引号，使用 `"$@"` 转发参数。

为每个任务编写 `TASK.md`，并在 `config/task.json` 中使用相对路径列出运行所需文件。修改发布内容时，按语义化版本规范更新任务的 `version`。将 Agent 设置放在 `config/agent.json` 中，并使用共享执行器。发布包中不得包含凭据、项目绑定或 `.local/` 下的状态文件。
