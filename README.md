# Repo Health Checker

A Python CLI that scores a GitHub repository's health — README, license,
`.gitignore`, CI, tests, recent activity, and open issues — and generates
a clean Markdown/JSON report with fix suggestions.

## Install

```bash
pip install -e .
```

## Usage

```bash
repo-health owner/repository
```

Example:

```bash
repo-health tarun-21203/repo-health-checker
```

## Checks so far

- **README** — present at the root, and long enough to be useful
- **License** — a recognised SPDX license is detected
- **.gitignore** — present at the root
- **Description** — set, and not trivially short
- **Topics** — set, for discoverability
- **CI** — a GitHub Actions workflow exists
- **Tests** — a tests directory exists at the root
- **Activity** — pushed within the last 90 days
- **Open issues** — not piling up untriaged

Each check reports pass, warn, or fail with a one-line reason.
More checks, scoring, and report formats are being built step by step.

## License

MIT — see [LICENSE](LICENSE).
