"""Verify project delivery is opt-in, scoped, and reuses the review state."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from review import choose, delivery_review_target, project_delivery


class ProjectDeliveryTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.state_dir = Path(directory.name)
        self.repo = SimpleNamespace(provider="github", host="github.com", path="owner/repo")
        self.command = Mock()
        self.receipt = {
            "phase": "awaiting-review", "prNumber": 42, "dryRun": False,
            "issueUrl": "https://github.com/owner/repo/issues/14", "specSha": "a" * 64,
        }
        self.argv = ["node", "/trusted/delivery.mjs", "--issue", "14"]

    def configure(self):
        (self.state_dir / "github-delivery.json").write_text(
            json.dumps({"repository": "owner/repo", "argv": self.argv}), encoding="utf-8",
        )
        self.command.return_value.stdout = json.dumps(self.receipt)

    def test_default_review_does_not_run_delivery(self):
        self.assertIsNone(project_delivery(self.repo, self.state_dir, self.command))
        self.command.assert_not_called()

    def test_rejects_another_repository(self):
        self.configure()
        self.repo.path = "owner/other"
        with self.assertRaises(RuntimeError):
            project_delivery(self.repo, self.state_dir, self.command)
        self.command.assert_not_called()

    def test_uses_shared_state_and_waits_after_review(self):
        self.configure()
        result = project_delivery(self.repo, self.state_dir, self.command, after_review=True)
        self.assertEqual(delivery_review_target(result), 42)
        self.command.assert_called_once_with(
            [*self.argv, "--review-state", str(self.state_dir / "task-state.json"), "--wait"],
            timeout=1200,
        )

    def test_only_dispatches_the_target_in_apply_mode(self):
        self.assertIsNone(delivery_review_target({**self.receipt, "dryRun": True}))
        self.assertIsNone(delivery_review_target({**self.receipt, "phase": "waiting-ci"}))

    def test_reads_explicit_pr_without_scanning_other_requests(self):
        repo = Mock(endpoint="repos/owner/repo/pulls")
        repo.snapshot.return_value = None
        self.assertIsNone(choose(repo, 1, target_pr=999))
        repo.api.assert_called_once_with("repos/owner/repo/pulls/999")
        repo.requests.assert_not_called()


if __name__ == "__main__":
    unittest.main()
