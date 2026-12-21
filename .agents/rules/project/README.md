# 项目规则

## 项目结构

本仓库用于分发 AgentHub 技能、插件清单和自动化任务模板。桌面应用、CLI 和任务运行时在独立的 `JTBlink/agent-hub` 仓库维护。

- `skills/<category>/<skill>/` 存放各技能的 `SKILL.md`，以及配套的 `references/` 或 `scripts/`。任务文件检查器及其单元测试位于 `skills/productivity/agent-hub-cli/scripts/`。
- `automations/engineering/` 存放工程工作流，`automations/system/` 存放系统工具，`automations/_shared/` 存放共享的启动与状态适配器。
- `.agents/plugins/` 和 `.claude-plugin/` 存放插件市场清单。根 `plugin.json` 与 `.claude-plugin/plugin.json` 分别声明 Codex 和 Claude Code 插件。

各目录的发布内容与入口见 [Skills 说明](../../../skills/README.md)和[自动化任务说明](../../../automations/README.md)。提交、拉取请求和主线收尾见 [Git 工作流](git-workflow.md)。

## 规范与技能内容

跨项目通用规则放在 [`.agents/rules/`](../README.md) 顶层，本仓库的维护和验收要求放在 `.agents/rules/project/`。从根 `AGENTS.md` 和本索引按场景引用。面向使用者的操作入口写入 `SKILL.md`，详细步骤放入随技能分发的 `references/`，确保单独安装技能后也能使用。业务规则由目标项目或对应任务维护。

维护 `agent-hub-cli` 的会话说明时，对照 [AgentHub 会话与终端标签验收要求](https://github.com/JTBlink/agent-hub/blob/main/.agents/rules/project/ui-guidelines.md#herdr-会话与终端标签)。在[终端会话说明](../../../skills/productivity/agent-hub-cli/references/session-recovery.md)区分切换查看和恢复对话，在[自动化说明](../../../skills/productivity/agent-hub-cli/references/automations.md#agent-标题与布局归属)说明任务归属和检查点。

## 本地开发与测试

本仓库无需构建。仓库内的验证入口为本地 CLI、Python 单元测试和 Shell 语法检查。

- 修改规则或文档后核对相对链接、适用范围和 `git diff --check`。
- 修改 Skill 或插件清单时，检查 `SKILL.md` 的名称和描述、配套资源的相对路径，以及清单中显式声明的 Skill 目录。

### 自动化任务验收

- 修改任务清单、说明、脚本、提示词或包内配置时，从仓库根目录对每个受影响的包运行文件预检和 CLI 导入预览。下列命令以 `git-status` 为例，执行时换成实际任务路径。

  ```sh
  python3 skills/productivity/agent-hub-cli/scripts/check_task_files.py automations/system/git-status
  agent-hub-cli automations import --preview --path automations/system/git-status
  ```

  文件预检查清单路径、文本和体积，导入预览核对 CLI 解析后的任务定义、入口和依赖。预览不会安装或执行任务。
- 修改任务发现、执行入口或共享适配器时，运行 `agent-hub-cli automations audit --path ./automations`。修改 Shell 入口时，对每个受影响的脚本运行 `sh -n <脚本路径>`。
- 修改已有测试覆盖的逻辑时，运行相应的单元测试。新增测试模块用 `test_*.py`，测试方法以 `test_` 开头。
  - 任务文件检查器使用 `python3 -m unittest discover -s skills/productivity/agent-hub-cli/scripts -p 'test_*.py'`。
  - Issue 处理使用 `python3 -m unittest discover -s automations/engineering/agent-issue-processing/tests -p 'test_*.py'`。
  - MR 处理使用 `python3 -m unittest discover -s automations/engineering/agent-mr-processing/scripts -p 'test_*.py'`。
- 执行行为有变化时，用测试数据验证正常路径和受影响的失败、重试或恢复路径。需要验证实际安装时，导入隔离环境并核对定义，任务保持默认暂停。

## 编码与打包规范

包名使用小写字母，单词之间用连字符连接。Python 使用四空格缩进，JSON 使用两空格缩进。跨平台任务入口使用可移植的 `sh`，路径加引号，使用 `"$@"` 转发参数。

- 每个任务使用 `TASK.md` 说明用途，以 `config/task.json` 为任务定义的唯一来源。清单使用相对于任务根目录的路径，列齐安装和运行所需的文件，声明日程和依赖。凭据、本机项目绑定、运行记录和 `.local/` 状态留在本机。
- 使用 Agent 的任务将启动配置和提示词分别放入 `config/agent.json` 和 `prompts/prompt.md`，调用共享执行器。普通脚本任务仅声明实际使用的文件和依赖。
- [共享适配器](../../../automations/_shared/)是任务包内薄入口的来源。修改 `agent-entry.py` 或 `task-state.py` 时，从各包清单和入口定位对应副本，逐包同步并用 `cmp` 核对内容。对所有受影响的包执行[版本更新](#内容版本与发布)和[验收](#自动化任务验收)。执行器和状态事务的公共实现维护在 AgentHub 主仓库。

## 内容版本与发布

- **任务包**。变更安装包内的说明、配置、脚本、提示词或适配器时，与内容改动一并提升对应 `config/task.json` 的 `version`。兼容修正升补丁，向后兼容的能力新增升次版本，破坏兼容的改动升主版本。清单格式由 `schema_version` 管理，本机编辑修订由 `revision` 管理。
- **技能插件**。变更通过插件安装的 Skill、配套资源或插件安装配置时，按发布范围在根 [`plugin.json`](../../../plugin.json) 与 [`.claude-plugin/plugin.json`](../../../.claude-plugin/plugin.json) 同步提升版本。兼容修正升补丁，新增技能或能力升次版本。核对两个入口的版本一致及显式声明的技能路径可达。仅修改仓库协作规则或索引时，无需提升任务包或插件版本。
- **内置快照**。需要随桌面、CLI 或 SDK 更新内置内容时，在内容仓库完成发布并记录完整提交 SHA，再在 AgentHub 主仓库按[默认内容快照流程](https://github.com/JTBlink/agent-hub/blob/main/docs/product-development.md)更新并验收快照。
