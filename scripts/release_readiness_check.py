#!/usr/bin/env python3
"""Deterministic release-readiness checker for Phase 4 verification."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import error, request
from urllib.parse import urljoin, urlparse


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TIMEOUT_SECONDS = 5.0


@dataclass
class CheckResult:
    category: str
    name: str
    status: str
    detail: str
    evidence: str | None = None
    remediation: str | None = None


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _exists_check(path: Path, description: str) -> CheckResult:
    rel = path.relative_to(ROOT).as_posix()
    if path.exists():
        return CheckResult(
            category="offline",
            name=f"{rel} exists",
            status="PASS",
            detail=description,
            evidence=rel,
        )
    return CheckResult(
        category="offline",
        name=f"{rel} exists",
        status="FAIL",
        detail=f"Missing required artifact: {description}",
        evidence=rel,
        remediation=f"Restore or create `{rel}` before release sign-off.",
    )


def _contains_check(path: Path, snippets: list[str], description: str) -> CheckResult:
    rel = path.relative_to(ROOT).as_posix()
    if not path.exists():
        return CheckResult(
            category="offline",
            name=f"{rel} content check",
            status="FAIL",
            detail=f"Cannot inspect missing file for {description}.",
            evidence=rel,
            remediation=f"Restore `{rel}` and rerun the checker.",
        )

    content = _read_text(path)
    missing = [snippet for snippet in snippets if snippet not in content]
    if not missing:
        return CheckResult(
            category="offline",
            name=f"{rel} content check",
            status="PASS",
            detail=description,
            evidence=rel,
        )

    return CheckResult(
        category="offline",
        name=f"{rel} content check",
        status="FAIL",
        detail=f"Missing expected content for {description}.",
        evidence=", ".join(missing),
        remediation=f"Ensure `{rel}` contains the expected release metadata and routes.",
    )


def run_offline_checks() -> list[CheckResult]:
    required_artifacts = [
        (ROOT / "frontend/index.html", "Frontend submodule entrypoint for UI delivery."),
        (ROOT / "frontend/favicon.ico", "Frontend static asset indicates submodule package completeness."),
        (ROOT / "web_tool/index.html", "Web tool entrypoint for runtime UX checks."),
        (ROOT / "web_tool/main.js", "Web tool runtime logic required for ASR/TTS status UX."),
        (ROOT / "web_tool/recorder.js", "Web tool recorder logic for microphone capture flow."),
        (ROOT / "README.md", "Project top-level usage and release context documentation."),
        (ROOT / "doc/README.md", "Documentation index for operators and contributors."),
        (ROOT / "doc/frontend-desktop-ux-hardening.md", "Phase 04-01 UX hardening acceptance runbook."),
        (ROOT / "pyproject.toml", "Python packaging metadata for reproducible builds."),
        (ROOT / "dockerfile", "Container packaging baseline for release candidates."),
    ]

    checks = [_exists_check(path, description) for path, description in required_artifacts]

    checks.extend(
        [
            _contains_check(
                ROOT / "pyproject.toml",
                ['[project]', 'name = "open-llm-vtuber"', "version ="],
                "Python package metadata includes project name/version contract.",
            ),
            _contains_check(
                ROOT / "dockerfile",
                ["FROM python:3.10-slim", "EXPOSE 12393", 'CMD ["/usr/local/bin/start-app"]'],
                "Container file declares deterministic runtime image, port, and startup command.",
            ),
            _contains_check(
                ROOT / "src/open_llm_vtuber/routes.py",
                ['@router.get("/health")', '@router.get("/readiness")', '@router.get("/web-tool")'],
                "Backend routes expose release smoke endpoints used by UX/readiness verification.",
            ),
        ]
    )

    return checks


def _normalize_base_url(raw: str) -> str:
    candidate = raw.strip()
    if not candidate:
        raise ValueError("Base URL cannot be empty.")
    if not candidate.startswith(("http://", "https://")):
        candidate = f"http://{candidate}"
    parsed = urlparse(candidate)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(f"Invalid base URL: {raw}")
    normalized_path = parsed.path.rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}{normalized_path}"


def _http_get(url: str, timeout: float) -> tuple[int, bytes, str, str]:
    req = request.Request(url, headers={"User-Agent": "open-llm-vtuber-release-check/1.0"})
    with request.urlopen(req, timeout=timeout) as response:  # noqa: S310 - controlled URL input
        status = response.getcode()
        body = response.read()
        final_url = response.geturl()
        content_type = response.headers.get("Content-Type", "")
        return status, body, final_url, content_type


def _live_json_check(base_url: str, endpoint: str, timeout: float, validator: Any) -> CheckResult:
    url = urljoin(base_url.rstrip("/") + "/", endpoint.lstrip("/"))
    name = f"GET {endpoint}"
    try:
        status, body, _, _ = _http_get(url, timeout)
        if status != 200:
            return CheckResult(
                category="live",
                name=name,
                status="FAIL",
                detail=f"Expected HTTP 200, got {status}.",
                evidence=url,
                remediation="Check runtime startup logs and route registration.",
            )
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            return CheckResult(
                category="live",
                name=name,
                status="FAIL",
                detail=f"Response is not valid JSON: {exc}",
                evidence=url,
                remediation="Ensure endpoint returns JSON payload expected by readiness contract.",
            )

        ok, detail = validator(payload)
        return CheckResult(
            category="live",
            name=name,
            status="PASS" if ok else "FAIL",
            detail=detail,
            evidence=url,
            remediation=None if ok else "Fix response schema and rerun release checks.",
        )
    except error.HTTPError as exc:
        return CheckResult(
            category="live",
            name=name,
            status="FAIL",
            detail=f"HTTPError: {exc.code}",
            evidence=url,
            remediation="Ensure server is running and route is reachable.",
        )
    except error.URLError as exc:
        return CheckResult(
            category="live",
            name=name,
            status="FAIL",
            detail=f"URLError: {exc.reason}",
            evidence=url,
            remediation="Check base URL, host/port, and local networking.",
        )


def _live_web_tool_check(base_url: str, timeout: float) -> CheckResult:
    endpoint = "/web-tool"
    url = urljoin(base_url.rstrip("/") + "/", endpoint.lstrip("/"))
    name = f"GET {endpoint}"
    try:
        status, body, final_url, content_type = _http_get(url, timeout)
        if status != 200:
            return CheckResult(
                category="live",
                name=name,
                status="FAIL",
                detail=f"Expected HTTP 200 after redirect handling, got {status}.",
                evidence=url,
                remediation="Verify frontend static files are mounted and router redirects correctly.",
            )
        if "/web-tool" not in final_url:
            return CheckResult(
                category="live",
                name=name,
                status="FAIL",
                detail=f"Unexpected final URL: {final_url}",
                evidence=url,
                remediation="Verify `/web-tool` redirects to `/web-tool/index.html`.",
            )
        if not body:
            return CheckResult(
                category="live",
                name=name,
                status="FAIL",
                detail="Endpoint returned an empty response body.",
                evidence=url,
                remediation="Verify static asset serving for the web tool.",
            )

        detail = f"HTTP 200 ({content_type or 'unknown content type'}) resolved to {final_url}"
        return CheckResult(
            category="live",
            name=name,
            status="PASS",
            detail=detail,
            evidence=url,
        )
    except error.HTTPError as exc:
        return CheckResult(
            category="live",
            name=name,
            status="FAIL",
            detail=f"HTTPError: {exc.code}",
            evidence=url,
            remediation="Ensure static web tool route is available and server is running.",
        )
    except error.URLError as exc:
        return CheckResult(
            category="live",
            name=name,
            status="FAIL",
            detail=f"URLError: {exc.reason}",
            evidence=url,
            remediation="Check base URL, host/port, and local networking.",
        )


def run_live_checks(base_url: str, timeout: float) -> list[CheckResult]:
    def validate_health(payload: dict[str, Any]) -> tuple[bool, str]:
        if payload.get("type") != "health":
            return False, "Payload missing `type: health`."
        if not isinstance(payload.get("runtime"), dict):
            return False, "Payload missing runtime object."
        return True, "Health payload contract is valid."

    def validate_readiness(payload: dict[str, Any]) -> tuple[bool, str]:
        if payload.get("type") != "readiness":
            return False, "Payload missing `type: readiness`."
        if not isinstance(payload.get("ready"), bool):
            return False, "Payload missing boolean `ready`."
        if not isinstance(payload.get("runtime"), dict):
            return False, "Payload missing runtime object."
        if not isinstance(payload.get("artifacts"), dict):
            return False, "Payload missing artifacts object."
        return True, "Readiness payload contract is valid."

    return [
        _live_json_check(base_url, "/health", timeout, validate_health),
        _live_json_check(base_url, "/readiness", timeout, validate_readiness),
        _live_web_tool_check(base_url, timeout),
    ]


def print_summary(results: list[CheckResult], mode: str, base_url: str | None) -> int:
    passed = sum(result.status == "PASS" for result in results)
    failed = sum(result.status == "FAIL" for result in results)
    skipped = sum(result.status == "SKIP" for result in results)

    print("=== Release Readiness Check ===")
    print(f"Mode: {mode}")
    if base_url:
        print(f"Base URL: {base_url}")

    for result in results:
        line = f"[{result.status}] [{result.category}] {result.name} :: {result.detail}"
        print(line)

    summary = {
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": mode,
        "base_url": base_url,
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "checks": [asdict(result) for result in results],
    }

    print("\n=== Structured Summary (JSON) ===")
    print(json.dumps(summary, indent=2))
    return 1 if failed else 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run deterministic release-readiness checks for artifacts, packaging, and optional live endpoints."
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run offline checks only (default behavior when --base-url is omitted).",
    )
    parser.add_argument(
        "--base-url",
        help="Optional live runtime URL for /health, /readiness, and /web-tool smoke checks.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help=f"HTTP timeout for live checks in seconds (default: {DEFAULT_TIMEOUT_SECONDS}).",
    )
    args = parser.parse_args()
    if args.offline and args.base_url:
        parser.error("--offline and --base-url cannot be used together.")
    return args


def main() -> int:
    args = parse_args()
    base_url: str | None = None

    results = run_offline_checks()
    mode = "offline"

    if args.base_url:
        try:
            base_url = _normalize_base_url(args.base_url)
        except ValueError as exc:
            results.append(
                CheckResult(
                    category="live",
                    name="base URL validation",
                    status="FAIL",
                    detail=str(exc),
                    evidence=args.base_url,
                    remediation="Provide a valid URL such as http://127.0.0.1:12393",
                )
            )
            return print_summary(results, "offline+live", args.base_url)

        mode = "offline+live"
        results.extend(run_live_checks(base_url, args.timeout))
    else:
        results.append(
            CheckResult(
                category="live",
                name="live smoke checks",
                status="SKIP",
                detail="No --base-url provided; live endpoint checks skipped by design.",
                remediation="Run with --base-url http://127.0.0.1:12393 to include live smoke checks.",
            )
        )

    return print_summary(results, mode, base_url)


if __name__ == "__main__":
    sys.exit(main())
