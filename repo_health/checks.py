"""Health checks. Each returns a CheckResult: pass, warn, or fail."""

from dataclasses import dataclass


@dataclass
class CheckResult:
    name: str
    status: str  # "pass" | "warn" | "fail"
    message: str


def check_readme(contents: list[dict]) -> CheckResult:
    readme = next(
        (item for item in contents if item["name"].lower().startswith("readme")),
        None,
    )
    if readme is None:
        return CheckResult("README", "fail", "No README found at the repository root")
    size = readme.get("size", 0)
    if size < 500:
        return CheckResult(
            "README", "warn", f"README is very short ({size} bytes); add usage examples"
        )
    return CheckResult("README", "pass", f"README present ({size} bytes)")


def check_license(repo: dict) -> CheckResult:
    license_info = repo.get("license") or {}
    spdx = license_info.get("spdx_id")
    if not spdx or spdx == "NOASSERTION":
        return CheckResult("License", "fail", "No recognised license detected")
    return CheckResult("License", "pass", f"Licensed under {spdx}")


def check_gitignore(contents: list[dict]) -> CheckResult:
    names = {item["name"] for item in contents}
    if ".gitignore" in names:
        return CheckResult(".gitignore", "pass", ".gitignore present")
    return CheckResult(".gitignore", "warn", "No .gitignore at the repository root")


def check_description(repo: dict) -> CheckResult:
    description = (repo.get("description") or "").strip()
    if not description:
        return CheckResult("Description", "warn", "No repository description set")
    if len(description) < 20:
        return CheckResult("Description", "warn", "Description is very short")
    return CheckResult("Description", "pass", "Description set")


def check_topics(repo: dict) -> CheckResult:
    topics = repo.get("topics") or []
    if not topics:
        return CheckResult("Topics", "warn", "No topics set; add some for discoverability")
    return CheckResult("Topics", "pass", f"{len(topics)} topic(s): {', '.join(topics)}")


def run_basic_checks(repo: dict, contents: list[dict]) -> list[CheckResult]:
    return [
        check_readme(contents),
        check_license(repo),
        check_gitignore(contents),
        check_description(repo),
        check_topics(repo),
    ]


def check_ci(workflows: list[dict]) -> CheckResult:
    files = [w["name"] for w in workflows if w["name"].endswith((".yml", ".yaml"))]
    if not files:
        return CheckResult("CI", "fail", "No GitHub Actions workflow found")
    return CheckResult("CI", "pass", f"{len(files)} workflow(s): {', '.join(files)}")


def check_tests(contents: list[dict]) -> CheckResult:
    names = {item["name"].lower() for item in contents}
    test_dirs = names & {"tests", "test", "__tests__", "spec"}
    if test_dirs:
        return CheckResult("Tests", "pass", f"Test directory present: {sorted(test_dirs)[0]}/")
    return CheckResult("Tests", "fail", "No tests directory at the repository root")


def check_activity(repo: dict, now=None) -> CheckResult:
    from datetime import datetime, timezone

    pushed = repo.get("pushed_at")
    if not pushed:
        return CheckResult("Activity", "warn", "No push activity recorded")
    pushed_at = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
    days = ((now or datetime.now(timezone.utc)) - pushed_at).days
    if days <= 90:
        return CheckResult("Activity", "pass", f"Last push {days} day(s) ago")
    if days <= 365:
        return CheckResult("Activity", "warn", f"Last push {days} days ago")
    return CheckResult("Activity", "fail", f"No push in over a year ({days} days)")


def check_open_issues(repo: dict) -> CheckResult:
    count = repo.get("open_issues_count", 0)
    if count <= 20:
        return CheckResult("Open issues", "pass", f"{count} open issue(s)")
    if count <= 100:
        return CheckResult("Open issues", "warn", f"{count} open issues piling up")
    return CheckResult("Open issues", "fail", f"{count} open issues; triage needed")


def run_deeper_checks(repo: dict, contents: list[dict], workflows: list[dict]) -> list[CheckResult]:
    return [
        check_ci(workflows),
        check_tests(contents),
        check_activity(repo),
        check_open_issues(repo),
    ]
