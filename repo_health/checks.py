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
