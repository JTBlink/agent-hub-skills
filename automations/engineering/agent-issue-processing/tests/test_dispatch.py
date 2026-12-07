import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dispatch
import github_issues


def connection(nodes=(), has_next=False):
    return {"nodes": list(nodes), "pageInfo": {"hasNextPage": has_next}}


def issue(number, **changes):
    return {
        "number": number,
        "state": "OPEN",
        "updatedAt": "2026-12-08T00:00:00Z",
        "assignees": {"totalCount": 0},
        "labels": connection([{"name": "ready-for-agent"}]),
        "blockedBy": connection(),
        "closedByPullRequestsReferences": connection(),
        **changes,
    }


class GitHubIssueSelection(unittest.TestCase):
    def test_resolves_exact_github_remotes(self):
        for url in (
            "https://github.com/example/tasks.git",
            "git@github.com:example/tasks.git",
            "ssh://git@github.com/example/tasks",
        ):
            self.assertEqual(github_issues.public_github_repo(url), "example/tasks")
        self.assertIsNone(github_issues.public_github_repo("https://github.com.example.invalid/example/tasks"))
        with self.assertRaises(RuntimeError):
            github_issues.public_github_repo("https://github.com/example/..")

    @patch.object(github_issues, "github_json")
    def test_checks_native_state_and_dispatches_only_the_first_eligible_issue(self, api):
        api.side_effect = [
            [{"number": 3}, {"number": 4}, {"number": 5}, {"number": 6}],
            {"data": {"viewer": {"login": "worker"}, "repository": {
                "nameWithOwner": "example/tasks",
                "issue": issue(3, blockedBy=connection([{"state": "OPEN"}])),
            }}},
            {"data": {"viewer": {"login": "worker"}, "repository": {
                "nameWithOwner": "example/tasks",
                "issue": issue(4, closedByPullRequestsReferences=connection([{"state": "OPEN"}])),
            }}},
            {"data": {"viewer": {"login": "worker"}, "repository": {
                "nameWithOwner": "example/tasks", "issue": issue(5),
            }}},
        ]
        candidate = github_issues.select_issue("example/tasks")
        self.assertEqual(candidate["issue"], 5)
        self.assertEqual(candidate["actor"], "worker")
        self.assertEqual(api.call_count, 4)
        self.assertIn("assignee=none", api.call_args_list[0].args[0])
        self.assertIn("includeClosedPrs: true", api.call_args_list[1].args[2])

    @patch.object(github_issues, "PAGE_SIZE", 2)
    @patch.object(github_issues, "github_json")
    def test_ready_issue_pages_skip_pull_requests(self, api):
        api.side_effect = [
            [{"number": 1, "pull_request": {}}, {"number": 2}],
            [{"number": 3}],
        ]
        self.assertEqual(list(github_issues.candidate_numbers("example/tasks")), [2, 3])
        self.assertIn("&page=2", api.call_args.args[0])

    @patch.object(github_issues, "github_json")
    def test_text_dependencies_cannot_be_bypassed(self, api):
        api.return_value = {"state": "open"}
        candidate = issue(7, body="Blocked by: `#42`")
        self.assertIsNotNone(github_issues.skip_reason("example/tasks", candidate, {}))
        api.return_value = {"state": "closed"}
        self.assertIsNone(github_issues.skip_reason("example/tasks", candidate, {}))
        candidate["body"] = "Blocked by: other/project#42"
        self.assertIsNotNone(github_issues.skip_reason("example/tasks", candidate, {}))

    def test_checks_assignee_conflicting_labels_and_truncated_links(self):
        for blocked in (
            issue(3, assignees={"totalCount": 1}),
            issue(3, labels=connection([{"name": "ready-for-agent"}, {"name": "needs-info"}])),
            issue(3, blockedBy=connection(has_next=True)),
            issue(3, closedByPullRequestsReferences=connection([{"state": "MERGED"}])),
        ):
            self.assertIsNotNone(github_issues.skip_reason("example/tasks", blocked, {}))

    @patch.object(github_issues, "github_json")
    def test_pinned_issue_does_not_fall_back_to_other_candidates(self, api):
        api.return_value = {"data": {"viewer": {"login": "worker"}, "repository": {
            "nameWithOwner": "example/tasks", "issue": issue(31, state="CLOSED"),
        }}}
        self.assertIsNone(github_issues.select_issue("example/tasks", 31))
        api.assert_called_once()


class Dispatch(unittest.TestCase):
    @patch.dict(os.environ, {"AGENT_HUB_VARIABLES_JSON": "{}"})
    @patch.object(dispatch, "tracked_remote", return_value=("origin", "https://github.com/example/tasks"))
    @patch.object(dispatch, "select_issue")
    @patch.object(dispatch.runpy, "run_path")
    def test_empty_queue_and_dry_run_never_start_an_agent(self, runner, select, _remote):
        select.return_value = None
        self.assertEqual(dispatch.main([]), 0)
        select.return_value = {"url": "https://github.com/example/tasks/issues/5", "issue": 5}
        self.assertEqual(dispatch.main(["--dry-run"]), 0)
        runner.assert_not_called()

    @patch.dict(os.environ, {"AGENT_HUB_VARIABLES_JSON": '{"issue_number":"9"}'})
    @patch.object(dispatch, "tracked_remote", return_value=("upstream", "https://github.com/example/tasks"))
    @patch.object(dispatch, "select_issue")
    @patch.object(dispatch.runpy, "run_path")
    def test_passes_exact_candidate_to_shared_executor(self, runner, select, _remote):
        select.return_value = {"url": "https://github.com/example/tasks/issues/9", "issue": 9}
        captured = []
        runner.return_value = {"main": lambda **kwargs: captured.append(kwargs) or 0}
        self.assertEqual(dispatch.main([]), 0)
        select.assert_called_once_with("example/tasks", 9)
        runner.assert_called_once()
        self.assertIn('"remote": "upstream"', captured[0]["prompt_context"])
        self.assertIn('"issue": 9', captured[0]["prompt_context"])

    @patch.dict(os.environ, {"AGENT_HUB_VARIABLES_JSON": "{}"})
    @patch.object(dispatch, "tracked_remote", return_value=("origin", "git@gitlab.com:example/tasks"))
    @patch.object(dispatch, "select_issue")
    @patch.object(dispatch.runpy, "run_path")
    def test_other_hosts_use_the_bound_project_workflow(self, runner, select, _remote):
        captured = []
        runner.return_value = {"main": lambda **kwargs: captured.append(kwargs) or 0}
        self.assertEqual(dispatch.main([]), 0)
        select.assert_not_called()
        self.assertIn('"platform": "follow-project-workflow"', captured[0]["prompt_context"])
        self.assertIn('"remote": "origin"', captured[0]["prompt_context"])
