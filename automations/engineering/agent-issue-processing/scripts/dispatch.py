"""Scope Issue processing before delegating to the shared Agent executor."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

from github_issues import public_github_repo, select_issue, tracked_remote


def target_issue():
    variables = json.loads(os.environ.get("AGENT_HUB_VARIABLES_JSON") or "{}")
    if not isinstance(variables, dict):
        raise RuntimeError("任务变量必须为 JSON 对象。")
    if "issue_number" not in variables:
        return None
    number = str(variables["issue_number"]).strip()
    if not re.fullmatch(r"[1-9]\d{0,9}", number) or int(number) > 2_147_483_647:
        raise RuntimeError("issue_number 必须为正整数 Issue 编号。")
    return int(number)


def main(argv=None):
    parser = argparse.ArgumentParser(description="核对并派发一个可执行 Issue。")
    parser.add_argument("--dry-run", action="store_true", help="仅检查范围与候选，不启动 Agent")
    args = parser.parse_args(argv)
    number = target_issue()
    remote, url = tracked_remote()
    repository = public_github_repo(url)
    if repository:
        selection = select_issue(repository, number)
        if not selection:
            print("本轮未找到符合条件的 Issue，跳过 Agent 启动。", flush=True)
            return 0
        context = {"platform": "github", "remote": remote, **selection}
        print(f"本轮候选：{selection['url']}。领取前需重新核实。", flush=True)
    else:
        context = {"platform": "follow-project-workflow", "remote": remote, "issue": number}
        print("使用目标项目声明的平台流程核对指定 remote 与 Issue。", flush=True)
    if args.dry_run:
        print("只读检查完成，未启动 Agent。", flush=True)
        return 0
    launch = runpy.run_path(str(Path(__file__).with_name("agent.py")))["main"]
    return launch(prompt_context="本轮派发上下文 " + json.dumps(context, ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        if isinstance(error, subprocess.TimeoutExpired):
            sys.exit("候选核对超时，未发起新 Agent。")
        if isinstance(error, (ValueError, KeyError, TypeError)):
            sys.exit("任务变量或平台响应格式无效，未发起新 Agent。")
        sys.exit(str(error))
