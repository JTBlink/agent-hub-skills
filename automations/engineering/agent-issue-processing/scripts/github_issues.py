"""Select one GitHub Issue without mutating remote state."""
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

PAGE_SIZE = 25
MAX_PAGES = 3
READY = "ready-for-agent"
CONFLICTING_LABELS = {"needs-triage", "needs-info", "ready-for-human", "wontfix"}
ISSUE_QUERY = """
query($owner: String!, $name: String!, $number: Int!) {
  viewer { login }
  repository(owner: $owner, name: $name) {
    nameWithOwner
    issue(number: $number) {
      number
      state
      updatedAt
      body
      assignees(first: 1) { totalCount }
      labels(first: 25) { nodes { name } pageInfo { hasNextPage } }
      blockedBy(first: 25) { nodes { state } pageInfo { hasNextPage } }
      closedByPullRequestsReferences(first: 25, includeClosedPrs: true) {
        nodes { state }
        pageInfo { hasNextPage }
      }
    }
  }
}
"""


def command(args, optional=False):
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=40,
        check=False,
        env={**os.environ, "GH_PROMPT_DISABLED": "1", "GIT_TERMINAL_PROMPT": "0"},
    )
    if result.returncode:
        if optional:
            return ""
        raise RuntimeError(f"{Path(args[0]).name} 查询失败，请检查项目、平台登录与网络。")
    return result.stdout.strip()


def tracked_remote():
    command(["git", "rev-parse", "--show-toplevel"])
    remotes = command(["git", "remote"]).splitlines()
    branch = command(["git", "symbolic-ref", "--quiet", "--short", "HEAD"], optional=True)
    remote = (
        command(["git", "config", "--get", f"branch.{branch}.remote"], optional=True)
        if branch
        else ""
    )
    if remote not in remotes:
        if len(remotes) != 1:
            raise RuntimeError("无法确认唯一 Git remote，请在所用分支配置远端跟踪关系。")
        remote = remotes[0]
    return remote, command(["git", "remote", "get-url", "--", remote])


def public_github_repo(url):
    ssh = re.fullmatch(r"(?:[^@/:]+@)?github\.com:(.+)", url, re.IGNORECASE)
    if ssh:
        path = ssh[1]
    else:
        parsed = urlsplit(url)
        if parsed.scheme not in {"https", "http", "ssh", "git"} or parsed.hostname != "github.com":
            return None
        default_port = {"https": 443, "http": 80, "ssh": 22, "git": 9418}[parsed.scheme]
        if parsed.port not in {None, default_port}:
            raise RuntimeError("GitHub remote 的端口不支持自动筛选。")
        path = parsed.path.removeprefix("/")
    path = path.rstrip("/").removesuffix(".git")
    if (
        not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", path)
        or path.split("/")[-1] in {".", ".."}
    ):
        raise RuntimeError("GitHub remote 缺少有效的 owner/repository。")
    return path


def github_json(endpoint, *args):
    return json.loads(command(["gh", "api", "--hostname", "github.com", endpoint, *args]))


def candidate_numbers(repository):
    endpoint = f"repos/{repository}/issues"
    for page in range(1, MAX_PAGES + 1):
        items = github_json(
            f"{endpoint}?state=open&assignee=none&labels=ready-for-agent"
            f"&sort=created&direction=asc&per_page={PAGE_SIZE}&page={page}"
        )
        if not isinstance(items, list):
            raise RuntimeError("GitHub 未返回有效的 Issue 列表。")
        for item in items:
            if "pull_request" not in item:
                number = item.get("number")
                if type(number) is not int or number < 1:
                    raise RuntimeError("GitHub 返回的 Issue 编号无效。")
                yield number
        if len(items) < PAGE_SIZE:
            return
    print(f"本轮只检查前 {PAGE_SIZE * MAX_PAGES} 条候选记录。", flush=True)


def verified_issue(repository, number):
    owner, name = repository.split("/")
    data = github_json(
        "graphql",
        "-f", f"query={ISSUE_QUERY}",
        "-f", f"owner={owner}",
        "-f", f"name={name}",
        "-F", f"number={number}",
    ).get("data")
    repo = data.get("repository") if isinstance(data, dict) else None
    login = (data.get("viewer") or {}).get("login") if isinstance(data, dict) else None
    if not repo or repo.get("nameWithOwner", "").casefold() != repository.casefold() or not login:
        raise RuntimeError("无法核实 GitHub 仓库与登录身份。")
    issue = repo.get("issue")
    if issue is None or issue.get("number") != number:
        raise RuntimeError("GitHub 未返回目标 Issue。")
    return issue, login


def text_blockers_open(repository, body, states):
    references = set()
    for field in re.findall(r"(?im)^[ \t]*Blocked by[ \t]*:[ \t]*([^\r\n]*)", body):
        field = field.replace("`", "").strip()
        if field.casefold() in {"none", "无", "-"}:
            continue
        numbers = re.findall(r"#([1-9]\d*)", field)
        if not numbers or re.sub(r"#[1-9]\d*|[\s,，;；]", "", field):
            return True
        references.update(numbers)
    if len(references) > 25:
        return True
    for number in sorted(references):
        if number not in states:
            blocker = github_json(f"repos/{repository}/issues/{number}")
            states[number] = "pull_request" not in blocker and blocker.get("state") == "closed"
        if not states[number]:
            return True
    return False


def skip_reason(repository, issue, states):
    if issue.get("state") != "OPEN" or issue["assignees"]["totalCount"] != 0:
        return "已关闭或已分配"
    labels = issue["labels"]
    names = {node["name"] for node in labels["nodes"]}
    if labels["pageInfo"]["hasNextPage"] or READY not in names or CONFLICTING_LABELS & names:
        return "就绪标签缺失、冲突或无法完整核实"
    for field, done, message in (
        ("blockedBy", {"CLOSED"}, "存在未解除或未能完整核实的依赖"),
        ("closedByPullRequestsReferences", {"CLOSED"}, "存在已开放、已合并或未能完整核实的关联 PR"),
    ):
        link = issue[field]
        if link["pageInfo"]["hasNextPage"] or any(node["state"] not in done for node in link["nodes"]):
            return message
    if text_blockers_open(repository, issue.get("body") or "", states):
        return "正文声明的阻塞尚未解除或格式无法核实"
    return None


def select_issue(repository, number=None):
    states = {}
    for candidate in (number,) if number is not None else candidate_numbers(repository):
        issue, login = verified_issue(repository, candidate)
        reason = skip_reason(repository, issue, states)
        if not reason:
            return {
                "repository": repository,
                "issue": candidate,
                "url": f"https://github.com/{repository}/issues/{candidate}",
                "actor": login,
                "updated_at": issue.get("updatedAt"),
            }
        print(f"跳过 Issue #{candidate}：{reason}。", flush=True)
    return None
