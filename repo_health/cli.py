"""Command-line entry point for Repo Health Checker."""

import argparse

from repo_health import __version__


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
    print(f"Checking {args.repo} ... (checks coming soon)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
