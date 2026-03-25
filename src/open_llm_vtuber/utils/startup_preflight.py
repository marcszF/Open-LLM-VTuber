from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from loguru import logger

from ..config_manager import Config, read_yaml, validate_config
from ..mcpp.mcp_client import get_mcp_import_error, is_mcp_available

Severity = Literal["critical", "warning"]


@dataclass
class PreflightIssue:
    code: str
    severity: Severity
    message: str
    remediation: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class StartupPreflightReport:
    config_path: str
    config: Config | None = None
    issues: list[PreflightIssue] = field(default_factory=list)

    def add_issue(
        self,
        code: str,
        severity: Severity,
        message: str,
        remediation: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.issues.append(
            PreflightIssue(
                code=code,
                severity=severity,
                message=message,
                remediation=remediation,
                details=details or {},
            )
        )

    @property
    def has_critical(self) -> bool:
        return any(issue.severity == "critical" for issue in self.issues)

    @property
    def critical_count(self) -> int:
        return len([issue for issue in self.issues if issue.severity == "critical"])

    @property
    def warning_count(self) -> int:
        return len([issue for issue in self.issues if issue.severity == "warning"])

    def as_dict(self) -> dict[str, Any]:
        return {
            "config_path": self.config_path,
            "critical_count": self.critical_count,
            "warning_count": self.warning_count,
            "has_critical": self.has_critical,
            "issues": [
                {
                    "code": issue.code,
                    "severity": issue.severity,
                    "message": issue.message,
                    "remediation": issue.remediation,
                    "details": issue.details,
                }
                for issue in self.issues
            ],
        }

    def emit_logs(self) -> None:
        logger.info(
            "Startup preflight completed: "
            f"{self.critical_count} critical, {self.warning_count} warning issue(s)."
        )
        for issue in self.issues:
            level = logger.critical if issue.severity == "critical" else logger.warning
            level(f"[{issue.code}] {issue.message}")
            if issue.remediation:
                level(f"[{issue.code}] Next step: {issue.remediation}")
            if issue.details:
                logger.debug(f"[{issue.code}] Details: {issue.details}")


def run_startup_preflight(config_path: str = "conf.yaml") -> StartupPreflightReport:
    report = StartupPreflightReport(config_path=config_path)

    _check_runtime_paths(report)
    _check_frontend_assets(report)
    _check_required_files(report)
    _check_config(report)

    report.emit_logs()
    return report


def _check_runtime_paths(report: StartupPreflightReport) -> None:
    for path_str in ("logs", "cache"):
        path = Path(path_str)
        try:
            path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            report.add_issue(
                code="PREFLIGHT_PATH_NOT_WRITABLE",
                severity="critical",
                message=f"Startup path '{path_str}' is not writable.",
                remediation="Fix directory permissions before launching the backend.",
                details={"error": str(e)},
            )


def _check_frontend_assets(report: StartupPreflightReport) -> None:
    frontend_index = Path("frontend/index.html")
    if not frontend_index.exists():
        report.add_issue(
            code="PREFLIGHT_FRONTEND_MISSING",
            severity="warning",
            message="Frontend assets are missing (frontend/index.html not found).",
            remediation="Initialize git submodules: `git submodule update --init --recursive`.",
        )


def _check_required_files(report: StartupPreflightReport) -> None:
    if not Path("pyproject.toml").exists():
        report.add_issue(
            code="PREFLIGHT_PROJECT_METADATA_MISSING",
            severity="critical",
            message="pyproject.toml is missing, version and dependency metadata are unavailable.",
            remediation="Restore pyproject.toml from repository checkout before starting the server.",
        )


def _check_config(report: StartupPreflightReport) -> None:
    try:
        config_data = read_yaml(report.config_path)
        config = validate_config(config_data)
        report.config = config
    except Exception as e:
        report.add_issue(
            code="PREFLIGHT_CONFIG_INVALID",
            severity="critical",
            message=f"Configuration validation failed for '{report.config_path}'.",
            remediation="Fix config syntax/validation errors and restart the server.",
            details={"error": str(e)},
        )
        return

    basic_settings = (
        config.character_config.agent_config.agent_settings.basic_memory_agent
        if config.character_config
        and config.character_config.agent_config
        and config.character_config.agent_config.agent_settings
        else None
    )

    if basic_settings and basic_settings.llm_provider != "ollama_llm":
        report.add_issue(
            code="PREFLIGHT_OLLAMA_NOT_PRIMARY",
            severity="warning",
            message=(
                "basic_memory_agent is not using `ollama_llm` as primary provider; "
                "runtime defaults are tuned for Ollama-first operation."
            ),
            remediation="Set character_config.agent_config.agent_settings.basic_memory_agent.llm_provider to `ollama_llm`.",
        )

    if basic_settings and basic_settings.use_mcpp and not is_mcp_available():
        import_error = get_mcp_import_error()
        report.add_issue(
            code="PREFLIGHT_MCP_DEPENDENCY_MISSING",
            severity="warning",
            message=(
                "MCP is enabled in config, but the optional `mcp` package is not available."
            ),
            remediation="Install optional MCP dependencies or disable use_mcpp in conf.yaml.",
            details={"import_error": str(import_error) if import_error else ""},
        )

    tts_model = (
        config.character_config.tts_config.tts_model
        if config.character_config and config.character_config.tts_config
        else None
    )
    if tts_model != "edge_tts":
        report.add_issue(
            code="PREFLIGHT_TTS_NON_EDGE",
            severity="warning",
            message=(
                "TTS model is not `edge_tts`; pt-BR naturalness defaults are optimized for Edge neural voices."
            ),
            remediation="Prefer `edge_tts` with voice `pt-BR-FranciscaNeural` or `pt-BR-AntonioNeural` for companion mode.",
        )
        return

    edge_cfg = config.character_config.tts_config.edge_tts
    if edge_cfg and not edge_cfg.voice.startswith("pt-BR-"):
        report.add_issue(
            code="PREFLIGHT_TTS_VOICE_NON_PTBR",
            severity="warning",
            message=(
                f"Edge TTS voice '{edge_cfg.voice}' is not a pt-BR neural voice."
            ),
            remediation="Use pt-BR voices such as `pt-BR-FranciscaNeural` or `pt-BR-AntonioNeural`.",
        )
    if edge_cfg and (not str(edge_cfg.rate).strip() or not str(edge_cfg.pitch).strip()):
        report.add_issue(
            code="PREFLIGHT_TTS_RATE_PITCH_DEFAULTED",
            severity="warning",
            message="Edge TTS rate/pitch controls are empty and will fall back to backend defaults.",
            remediation="Set edge_tts.rate and edge_tts.pitch in conf.yaml when fine-tuning naturalness.",
        )
