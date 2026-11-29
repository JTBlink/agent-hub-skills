# Repository Guidelines

## Project Structure

This repository distributes AgentHub Skills, plugin manifests, and automation templates. The desktop app, CLI, and task runtime are maintained in the separate `JTBlink/agent-hub` repository.

- `skills/<category>/<skill>/` contains each skill's `SKILL.md` and any supporting `references/` or `scripts/`. The task-file checker and its unit tests live under `skills/productivity/agent-hub-cli/scripts/`.
- `automations/engineering/` holds project workflows, `automations/system/` holds host utilities, and `automations/_shared/` holds shared launch and state adapters.
- `.agents/plugins/` and `.claude-plugin/` hold the Codex and Claude Code marketplace manifests.

## Local Development and Testing

Run these commands from the Git repository root. This content repository has no build step.

- `agent-hub-cli automations audit --path ./automations` checks task discovery and shared runtime usage without executing tasks.
- `python3 -m unittest discover -s skills/productivity/agent-hub-cli/scripts -p 'test_*.py'` runs the task-file checker's standard-library tests. Use `test_*.py` modules and `test_*` methods for new cases.
- `sh -n automations/system/git-status/scripts/run.sh` checks entry-point syntax. Substitute the script you changed.
- `agent-hub-cli automations import --path ./automations/system/git-status` imports a sample task locally. Imports start paused. Review the project binding, parameters, and schedule before running a task.

## Coding and Packaging

Use lowercase, hyphenated package names, four-space Python indentation, two-space JSON indentation, and portable `sh` for cross-platform task entry points. Quote paths and forward arguments with `"$@"`.

Document each task in `TASK.md`. List its runtime files by relative path in `config/task.json` and update the task's SemVer `version` when changing published content. Put Agent settings in `config/agent.json` and use the shared executor. Keep credentials, project bindings, and `.local/` state out of distributable packages.

## Commits and Pull Requests

Follow the existing Conventional Commit style, for example `refactor(automations): 将每日摘要和仓库审计迁入工程任务`. In a pull request, summarize the affected packages and validation results. Link the related issue when one exists, and call out changes to dependencies, defaults, schedules, or platform support.
