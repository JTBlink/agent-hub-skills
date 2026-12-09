Invoke the installed `$repository-audit` skill for the bound repository. If it cannot be loaded, report the blocker without making changes or recording an audit receipt.

Use the provided base revision and branch to confirm the repository before acting. Review the commits between the previous audited commit and this round's base and relevant project rules, global rules, and open issues. Fix only evidence-backed issues in the bound repository. Keep existing behavior and unrelated changes intact. If the branch moves unexpectedly or someone else edits the checkout, stop and report the conflict.

Verify the changes through the project's normal checks. Create local commits for this run's verified fixes only. Keep global rules and issue tracker entries read-only for this task. Do not push, merge, publish, or post comments as part of this task.

Report findings, changes, verification, and the final commit. Run the supplied completion command only after finishing the audit, with a clean checkout and the exact last commit audited. If no changes were needed, report the original base commit. If verification or delivery is incomplete, leave the execution pending and report why.
