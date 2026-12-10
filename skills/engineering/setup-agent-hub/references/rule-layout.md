# 规则分层与项目适配

模板从 AgentHub 的[通用规则](https://github.com/JTBlink/agent-hub/tree/306831b236f6f05bc00ba7585251688731ac36ee/.agents/rules)提取。复制范围限于通用主题，Worktree 规则按项目自定命名和交付策略调整。原项目的[项目规则入口](https://github.com/JTBlink/agent-hub/blob/306831b236f6f05bc00ba7585251688731ac36ee/.agents/rules/project/README.md)和[目录导航](https://github.com/JTBlink/agent-hub/blob/306831b236f6f05bc00ba7585251688731ac36ee/docs/architecture/directory-structure.md)展示了具体项目如何接入。

## 文件职责

| 路径 | 内容与维护位置 |
| --- | --- |
| 根 `AGENTS.md` | 项目级协作入口。按任务场景引用规则、项目索引和必要文档，提示读取相关模块规则。 |
| `.agents/rules/*.md` | 通用约定，按主题存放和引用。规则可用 `trigger: model_decision` 和 `description` 描述适用场景，根入口通过显式链接路由。 |
| `.agents/rules/project/` | 从 `README.md` 导航实际模块边界、命名、开发命令、平台门禁和交付方式。按项目规模决定是否拆出 `coding-standards.md`、`delivery.md` 或 `git-workflow.md`。 |
| 模块 `AGENTS.md` | 适用于该目录及子目录的额外约定，链接已有共享文档。典型内容包括组件依赖边界、局部测试或生成文件的维护方式。 |
| `.agents/skills/<skill>/SKILL.md` | 重复调用的操作流程。按实际客户端配置发现入口。需建立兼容入口时使用项目内相对链接，或使用适合团队平台的复制方式。 |
| `CONTEXT.md`、`docs/adr/`、`docs/architecture/` | 可分别记录领域语义、已接受的决策和当前实现。沿用项目已有文档位置，有内容时再建立。 |

项目使用 Claude Code 时，可从已有 `CLAUDE.md` 引用 `@AGENTS.md`。使用 Copilot 时，可从 `.github/copilot-instructions.md` 链接 `../AGENTS.md`，保留原有配置及 frontmatter。个人偏好留在用户级配置，团队规则随仓库交付。

## 提取并绑定实际项目证据

| 主题 | 通用约定 | 项目层要填写的内容 |
| --- | --- | --- |
| 代码质量与复用 | 按职责划分模块，扩展已有权威入口，保留输入、错误及副作用契约。 | 真实入口、职责、允许依赖的方向、格式化配置、共享数据的责任层。 |
| 测试与验收 | 纯转换用单元测试；外部边界用集成测试；真实交互按影响验收。审查分别核对规范与需求。 | 测试目录与命名、可运行命令、哪些改动触发 lint、构建或平台检查，以及如何记录结果。 |
| Git 与 worktree | 交付前核对工作区、暂存区、来源和目标版本；合入后回验。清理前检查合入证据、占用与独有文件。 | 真实默认分支、合入模式、分支保护、CI 门禁、worktree 命名和清理授权。 |
| 性能与 UI | 从实际规模和触发频率判断成本。核对状态、键盘和焦点，使用同环境的证据验证回归。 | 项目热点与基准、主题和组件入口、需要真实浏览器或宿主验证的场景。 |
| 隐私、自动化与发布 | 示例使用合成数据，识别重复执行及副作用；发布回验版本与产物。 | 配置和数据位置、任务脚本与日志边界、已有发布候选及验收入口。 |

每条规则写出适用条件、执行动作和可回验的结果。例如，「改动公共接口时核对现有调用方和旧数据，运行该接口的集成测试，记录验证命令和结果」。项目层可进一步写出配置中的真实命令与目录。AgentHub 的模块测试放在被测文件旁的 `tests/` 子目录；目标项目采用其他惯例时，记录其测试运行器能实际发现的路径。

## AgentHub 双仓落地

- [应用仓库的开发规则](https://github.com/JTBlink/agent-hub/blob/main/.agents/rules/project/development.md)将应用、CLI 和运行器的实现留在应用仓库。公开内容仓库负责 Skill、插件清单和任务模板。任务定义维护在包清单，执行和存储的公共实现维护在运行器，任务包只分发所需的薄适配器。[自动化任务编写规范](https://github.com/JTBlink/agent-hub/blob/main/docs/product/automation-authoring.md)
- 公开内容仓库修改任务包后按影响范围运行文件预检、CLI 导入预览和测试。分发内容的版本记录在任务或插件清单。需要随应用或 SDK 分发时，再以公开仓库的已发布提交更新默认内容快照。[公开内容仓库项目规则](https://github.com/JTBlink/agent-hub-skills/blob/main/.agents/rules/project/README.md) · [默认内容快照](https://github.com/JTBlink/agent-hub/blob/main/docs/product-development.md)
- 两仓的主线交付都核对已验收候选与远端基线。公开内容仓库以完整候选 SHA 执行快进推送并读回结果。项目有分支保护、平台合入或专用 CI 时，将这些条件写进该项目的交付规则。[公开内容仓库 Git 工作流](https://github.com/JTBlink/agent-hub-skills/blob/main/.agents/rules/project/git-workflow.md)

## 更新已有规则

- 从入口追到权威文件，先复用已有内容。多个文档表达同一规范时，在已有权威位置集中维护，其余位置保留指针。目标项目已采用稳定布局时保留原路径。
- 源模板版本可从[通用规则目录](https://github.com/JTBlink/agent-hub/tree/306831b236f6f05bc00ba7585251688731ac36ee/.agents/rules)核对。更新通用规范时记录新的来源提交，对照上次来源、当前文件和新版规则，保留有明确原因的本地调整。模板脚本只用于增量初始化；规则升级由维护者审查差异。
- 与目标项目的事实相反的规则先修订。AgentHub 的 Rust/Tauri 路径、GitHub Issue 路由和快进直推流程仅适用于对应项目。把验证门禁、能否自动提交或清理等决策绑定到目标项目规则和实际授权。
