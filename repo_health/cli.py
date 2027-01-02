"""Command-line entry point for Repo Health Checker."""

import argparse
import sys

from repo_health import __version__
from repo_health.checks import run_basic_checks, run_deeper_checks
from repo_health.client import GitHubClient, GitHubError

STATUS_ICON = {"pass": "✓", "warn": "!", "fail": "✗"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-health",
        description=(
            "Score a GitHub repository's health (README, license, "
            ".gitignore, CI, tests, recent activity, open issues) "
            "and generate a Markdown/JSON report."
        ),
    )
    parser.add_argument(
        "repo",
        nargs="?",
        help="Repository to check, as owner/name (e.g. tarun-21203/repo-health-checker)",
    )
    parser.add_argument(
        "--version", action="version", version=f"repo-health {__version__}"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.repo:
        parser.print_help()
        return 0
    if "/" not in args.repo:
        print("Expected owner/name, e.g. tarun-21203/repo-health-checker", file=sys.stderr)
        return 2
    owner, name = args.repo.split("/", 1)

    client = GitHubClient()
    try:
        repo = client.get_repo(owner, name)
        contents = client.list_root_contents(owner, name)
        workflows = client.list_workflows(owner, name)
        latest = client.get_latest_commit(owner, name, repo["default_branch"])
    except GitHubError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Repository : {repo['full_name']}")
    print(f"Description: {repo.get('description') or '(none)'}")
    print(f"Topics     : {', '.join(repo.get('topics') or []) or '(none)'}")
    license_info = repo.get("license") or {}
    print(f"License    : {license_info.get('spdx_id') or '(none)'}")
    print(f"Open issues: {repo.get('open_issues_count', 0)}")
    print(f"Last push  : {repo.get('pushed_at')}")
    commit_date = (latest.get("commit", {}).get("committer") or {}).get("date")
    print(f"Last commit: {commit_date or '(unknown)'}")
    print(f"Root files : {', '.join(sorted(item['name'] for item in contents))}")
    print()
    print("Checks:")
    for result in run_basic_checks(repo, contents) + run_deeper_checks(
        repo, contents, workflows
    ):
        print(f"  [{STATUS_ICON[result.status]}] {result.name}: {result.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
