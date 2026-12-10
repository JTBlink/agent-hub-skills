# 仓库贡献指南

## 项目结构

本仓库用于分发 AgentHub 技能、插件清单和自动化任务模板。桌面应用、CLI 和任务运行时在独立的 `JTBlink/agent-hub` 仓库维护。

- `skills/<category>/<skill>/` 存放各技能的 `SKILL.md`，以及配套的 `references/` 或 `scripts/`。任务文件检查器及其单元测试位于 `skills/productivity/agent-hub-cli/scripts/`。
- `automations/engineering/` 存放工程工作流，`automations/system/` 存放系统工具，`automations/_shared/` 存放共享的启动与状态适配器。
- `.agents/plugins/` 和 `.claude-plugin/` 分别存放 Codex 和 Claude Code 的插件市场清单。

## 本地开发与测试

本仓库无需构建。在 Git 仓库根目录运行以下命令。

- `agent-hub-cli automations audit --path ./automations` 检查能否发现任务以及任务对共享运行时的使用情况，检查过程不会执行任务。
- `python3 -m unittest discover -s skills/productivity/agent-hub-cli/scripts -p 'test_*.py'` 使用 Python 标准库的 `unittest` 运行任务文件检查器的单元测试。新增用例时，测试模块命名为 `test_*.py`，测试方法以 `test_` 开头。
- 修改 Issue 或 MR 自动化时，另外用 `unittest discover` 运行 `automations/engineering/agent-issue-processing/tests/` 或 `automations/engineering/agent-mr-processing/scripts/` 下的 `test_*.py`。
- `sh -n automations/system/git-status/scripts/run.sh` 检查入口脚本的语法。验证其他脚本时，将示例路径替换为实际修改的脚本路径。
- `agent-hub-cli automations import --path ./automations/system/git-status` 将示例任务导入本地。导入后任务默认暂停，运行前先核对项目绑定、参数和调度设置。

## 编码与打包规范

包名使用小写字母，单词之间用连字符连接。Python 使用四空格缩进，JSON 使用两空格缩进。跨平台任务入口使用可移植的 `sh`，路径加引号，使用 `"$@"` 转发参数。

为每个任务编写 `TASK.md`，并在 `config/task.json` 中使用相对路径列出运行所需文件。修改发布内容时，按语义化版本规范更新任务的 `version`。将 Agent 设置放在 `config/agent.json` 中，并使用共享执行器。发布包中不得包含凭据、项目绑定或 `.local/` 下的状态文件。

## 提交与拉取请求

提交信息遵循 Conventional Commits，例如 `refactor(automations): 将每日摘要和仓库审计迁入工程任务`。拉取请求需说明受影响的包和验证结果，有关联 Issue 时附上链接。涉及依赖、默认设置、调度或平台支持的变更时，需明确说明。

## 主线收尾

1. 默认盘点该仓库的全部分支及 `git worktree list --porcelain` 登记的检出，包含仓库目录之外的 worktree。用户指定范围时按指定范围执行。核对 Git 公共目录、任务归属、来源 SHA、工作区、暂存区、未跟踪文件、锁和实际占用。已有验收时沿原任务或进程句柄跟进，待结果可回验后再处理。保留未完成或仍在使用的检出和分支。
2. 更新 `origin/main` 后比较两端 tip、共同祖先、提交范围和文件树。遇到 squash、rebase 或移植，核对已合入 PR 的来源和合入 SHA，必要时逐项比对最终内容。仅提交已完成且验证通过的改动。两端分叉时，以远端已发布的 SHA 为基线线性归集其中尚缺的改动，保全旧本地 tip 到 `refs/backup/`，验证完整候选。在工作区干净、无人并发写入且旧 tip 仍匹配时，按旧 SHA 有条件地校准本地 `main`，再快进到候选。已授权推送时，从本地 `main` 快进推送到 `origin/main`，读回实际远端 SHA。
3. 回验合入后，先从检出之外移除干净、空闲的临时 worktree。展开检查忽略文件，只移除可再生成或已保全的内容。再删除已合入的本地来源分支，等价合入时先保全来源 tip，并按已核验的旧 SHA 有条件地删除分支。
4. 清理远端来源分支前，确认该 tip 的内容已进入远端 `main`，核对默认分支、保护规则及全部开放 PR 的来源和目标。只对满足条件的当前 tip 带显式 SHA 租约删除，并读回分支状态。保留默认分支、受保护分支及开放 PR 使用的分支。
5. 复盘合入、清理与保留项。发现可复用的规则缺口时，补到现有规范，验证后单独提交，并在已有推送授权内一并交付。最后读回本地和远端 `main` SHA、分支及 worktree 清单。
