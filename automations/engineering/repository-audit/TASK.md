# Daily repository audit

Configure a local Git repository, a branch with commits, and an Agent with the `repository-audit` skill. The template schedules every day at 09:00 local time and imports paused. It uses AgentHub's shared Agent executor and task-state module.

The first check records the current HEAD as its baseline. Later checks launch the skill only when HEAD advances from that baseline and the checkout is clean. Rewritten history requires manual inspection. A verified audit commits its fixes locally and records its final audited commit, so its own commits do not start another audit. The task does not pull remote changes, push, or change issue status.

If a launch has no completion receipt, the task preserves its pending result. Inspect the original Agent execution and task logs before continuing that round. The task does not launch a second audit while the first is unresolved.
