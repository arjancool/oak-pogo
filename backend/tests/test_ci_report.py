"""The issue CI keeps about a failing run on main (scripts/ci_report_main.sh).

The script runs for real, with a stand-in for ``gh`` that answers from files and writes down every
change it is asked to make, so nothing reaches GitHub.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci_report_main.sh"
TITLE = "CI op main mislukt"
BOT = "github-actions[bot]"

pytestmark = pytest.mark.skipif(
    os.name == "nt" or shutil.which("jq") is None or shutil.which("bash") is None, reason="needs bash and jq"
)

# gh api [--paginate] [-X METHOD] <path> [--input -] [--jq filter]
FAKE_GH = """#!/usr/bin/env bash
set -euo pipefail
method=GET; path=""; input=""; filter=""
shift
while [ $# -gt 0 ]; do
  case "$1" in
    --paginate) ;;
    -X) method="$2"; shift ;;
    --input) input=$(cat); shift ;;
    --jq) filter="$2"; shift ;;
    *) path="$1" ;;
  esac
  shift
done
if [ -n "$input" ]; then
  [ "$method" = GET ] && method=POST
  jq -cn --arg m "$method" --arg p "$path" --argjson b "$input" '{method: $m, path: $p, body: $b}' >> "$FAKE/calls"
  answer='{"number": 120}'
elif [[ "$path" == */jobs* ]]; then
  answer=$(cat "$FAKE/jobs")
else
  answer=$(cat "$FAKE/issues")
fi
if [ -n "$filter" ]; then jq -r "$filter" <<<"$answer"; else printf '%s' "$answer"; fi
"""

JOBS = ("backend", "windows", "frontend", "e2e", "docker", "release")


def _issue(number: int, login: str = BOT, title: str = TITLE, **extra: Any) -> dict[str, Any]:
    return {"number": number, "title": title, "user": {"login": login}, **extra}


def _step(name: str, conclusion: str = "success") -> dict[str, str]:
    return {"name": name, "conclusion": conclusion}


# What GitHub answered for the run of 28 December 2026, with the steps that matter.
FAILED_RUN = [
    {
        "name": "Docker-build",
        "conclusion": "failure",
        "steps": [_step("Image bouwen"), _step("Image scannen op bekende kwetsbaarheden", "failure")],
    },
    {"name": "Backend (ruff, pyright, pytest)", "conclusion": "success", "steps": [_step("Pytest")]},
    {
        "name": "Frontend (lint, typecheck, Vitest, build)",
        "conclusion": "failure",
        "steps": [_step("Bekende kwetsbaarheden in npm-pakketten", "failure")],
    },
    {"name": "End-to-end (Playwright)", "conclusion": "skipped", "steps": []},
    {"name": "Image publiceren", "conclusion": "skipped", "steps": []},
    {"name": "Melding als main mislukt", "conclusion": None, "steps": []},
]


def _run(
    tmp_path: Path, issues: list[dict[str, Any]], results: dict[str, str], event: str = "schedule"
) -> tuple[list[dict[str, Any]], str]:
    """Run the script and return the changes it asked GitHub for, and what it printed."""
    gh = tmp_path / "bin" / "gh"
    gh.parent.mkdir()
    gh.write_text(FAKE_GH, encoding="utf-8")
    gh.chmod(0o755)
    (tmp_path / "issues").write_text(json.dumps(issues), encoding="utf-8")
    (tmp_path / "jobs").write_text(json.dumps({"jobs": FAILED_RUN}), encoding="utf-8")
    needs = {job: {"result": results.get(job, "success"), "outputs": {}} for job in JOBS}
    environment = {
        "PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}",
        "FAKE": str(tmp_path),
        "GH_TOKEN": "unused",
        "REPO": "owner/oak",
        "OWNER": "owner",
        "RUN_ID": "42",
        "RUN_URL": "https://github.com/owner/oak/actions/runs/42",
        "SHA": "fae47bae85971a9d9065a5177128aafd99eeec3e",
        "EVENT": event,
        "NEEDS": json.dumps(needs, indent=2),
    }
    done = subprocess.run(["bash", str(SCRIPT)], env=environment, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    calls = tmp_path / "calls"
    lines = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
    return [json.loads(line) for line in lines], done.stdout


FAILED = {"docker": "failure", "frontend": "failure", "e2e": "skipped", "release": "skipped"}


def test_a_failed_run_opens_an_issue_for_the_owner(tmp_path: Path) -> None:
    calls, output = _run(tmp_path, [], FAILED)
    assert [(c["method"], c["path"]) for c in calls] == [("POST", "repos/owner/oak/issues")]
    issue = calls[0]["body"]
    assert issue["title"] == TITLE and issue["assignees"] == ["owner"]
    text = issue["body"]
    assert text.startswith("De wekelijkse CI-run op `main` is mislukt: [bekijk de run](https://github.com/")
    assert "`fae47ba`" in text
    assert "- **Docker-build**: Image scannen op bekende kwetsbaarheden\n" in text
    assert "- **Frontend (lint, typecheck, Vitest, build)**: Bekende kwetsbaarheden in npm-pakketten\n" in text
    # Jobs that succeeded or only waited are not the cause.
    assert "Backend" not in text and "Playwright" not in text and "**Image publiceren**" not in text
    assert "geen nieuwe image gepubliceerd" in text
    assert "Issue #120" in output


def test_an_open_issue_gets_a_comment_instead_of_a_second_issue(tmp_path: Path) -> None:
    calls, _ = _run(tmp_path, [_issue(7)], FAILED, event="push")
    assert [(c["method"], c["path"]) for c in calls] == [("POST", "repos/owner/oak/issues/7/comments")]
    assert calls[0]["body"]["body"].startswith("De CI-run op `main` is mislukt")


def test_a_green_run_closes_the_issue(tmp_path: Path) -> None:
    calls, _ = _run(tmp_path, [_issue(3, title="Iets anders"), _issue(7)], {})
    assert [(c["method"], c["path"]) for c in calls] == [
        ("POST", "repos/owner/oak/issues/7/comments"),
        ("PATCH", "repos/owner/oak/issues/7"),
    ]
    assert calls[1]["body"] == {"state": "closed", "state_reason": "completed"}


def test_a_green_run_without_an_issue_changes_nothing(tmp_path: Path) -> None:
    assert _run(tmp_path, [], {})[0] == []


def test_issues_of_other_people_and_pull_requests_are_left_alone(tmp_path: Path) -> None:
    others = [_issue(5, login="somebody"), _issue(6, pull_request={"url": "x"})]
    assert _run(tmp_path, others, {})[0] == []


def test_a_failure_next_to_a_published_image_says_so(tmp_path: Path) -> None:
    calls, _ = _run(tmp_path, [], {"windows": "failure"})
    assert "De nieuwe image is wel gepubliceerd." in calls[0]["body"]["body"]
