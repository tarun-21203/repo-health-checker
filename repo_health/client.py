"""Minimal GitHub REST API client (standard library only)."""

import json
import os
import urllib.error
import urllib.request

API_BASE = "https://api.github.com"


class GitHubError(Exception):
    """Raised when the GitHub API cannot return what was asked for."""


class GitHubClient:
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("GITHUB_TOKEN")

    def _get(self, path: str):
        request = urllib.request.Request(
            f"{API_BASE}{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "repo-health-checker",
                **({"Authorization": f"Bearer {self.token}"} if self.token else {}),
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise GitHubError(f"Not found: {path}") from error
            if error.code in (403, 429) and error.headers.get(
                "X-RateLimit-Remaining"
            ) == "0":
                raise GitHubError(
                    "GitHub API rate limit reached. Set GITHUB_TOKEN to raise it."
                ) from error
            raise GitHubError(f"GitHub API error {error.code} for {path}") from error
        except urllib.error.URLError as error:
            raise GitHubError(f"Could not reach GitHub API: {error.reason}") from error

    def get_repo(self, owner: str, name: str) -> dict:
        """Repository metadata: description, topics, license, activity, issues."""
        return self._get(f"/repos/{owner}/{name}")

    def list_root_contents(self, owner: str, name: str) -> list[dict]:
        """Files and directories at the repository root."""
        return self._get(f"/repos/{owner}/{name}/contents")

    def list_workflows(self, owner: str, name: str) -> list[dict]:
        """GitHub Actions workflow files; empty list when there are none."""
        try:
            return self._get(f"/repos/{owner}/{name}/contents/.github/workflows")
        except GitHubError:
            return []

    def get_latest_commit(self, owner: str, name: str, branch: str) -> dict:
        """Most recent commit on the given branch."""
        commits = self._get(f"/repos/{owner}/{name}/commits?sha={branch}&per_page=1")
        return commits[0] if commits else {}
