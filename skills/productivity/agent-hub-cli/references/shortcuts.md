# Quick commands

Use the resolved CLI from the Skill entrypoint. Check `shortcuts --help` before using this feature.

```bash
"$SM" --json shortcuts list
"$SM" --json shortcuts show build-check
"$SM" --json shortcuts add --id build-check --name "Build check" --command "npm run build"
"$SM" --json shortcuts add --id review --name "Review changes" --agent codex --prompt "Review the current diff and report actionable issues."
"$SM" --json shortcuts update review --prompt-file ./review-prompt.txt
"$SM" --json shortcuts update review --new-tab true
"$SM" --json shortcuts update review --fresh-context true
"$SM" --json shortcuts update review --dedicated-tab true
"$SM" --json shortcuts move review --before build-check
"$SM" --json shortcuts delete build-check
```

Use an ID or an exact unique name. Set `--project <project ID or name>` when creating or editing a project-only shortcut. Use `update --global` to restore global scope. List with `--project` to see that project's shortcuts plus global entries. Keep names short and put the actual task in the command or prompt. Use `--command-file -` or `--prompt-file -` for multiline input from stdin. For Agent shortcuts, `--scheme` pins a launch scheme and `--default-scheme` follows the Agent's default. `--visible false` hides the button without deleting the definition.

```bash
"$SM" --json shortcuts run review --project "<project>" --worktree "<checkout>"
"$SM" shortcuts run build-check --here
```

Set `--new-tab true` to create a fresh desktop tab on each run and keep the old tabs and their output. In the default run mode, a prompt shortcut sends to the selected conversation when its Agent matches the shortcut. Select that Agent in the target checkout before running the shortcut. The desktop prompts you to select a matching conversation if needed. The setting applies to desktop execution, including CLI requests sent to the desktop.

For Codex shortcuts, set `--fresh-context true` to reuse the tab with a fresh conversation. On a reused Herdr Core terminal, the desktop confirms the new conversation before delivering the prompt. The first launch uses the usual backend selection. Automatic reset of an already open embedded conversation is unavailable. Set `--fresh-context false` for ordinary conversation reuse.

Set `--dedicated-tab true` to reuse one tab for an Agent shortcut in each checkout. The desktop opens it on the first run using Herdr Core. Rapid or busy-time repeats leave the current turn alone. Click again after the Agent finishes to start another turn. Use `--dedicated-tab false` to restore the default mode.

The default route uses the running desktop's main workspace. It resolves the registered project and checkout from the current directory unless you specify them. It follows the same pane selection and prompt delivery rules as a toolbar click. A receipt of `requested` means the desktop accepted the request. Check the tab for execution or errors before retrying an uncertain request.

Use `--here` to run in the calling terminal with the child's exit code. Leave off `--json` in that mode because the child writes to the terminal. A shortcut configured with `--require-core` uses desktop execution. Changes follow the app's existing backup and sync configuration. Verify edits with `show` before triggering them.
