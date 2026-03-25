# config_manager/utils.py
import yaml
from pathlib import Path
from typing import Union, Dict, Any, TypeVar
from pydantic import BaseModel, ValidationError
import os
import re
import chardet
from loguru import logger

from .main import Config

T = TypeVar("T", bound=BaseModel)


def _emit_config_diagnostic(
    code: str,
    message: str,
    *,
    config_path: str | None = None,
    remediation: str | None = None,
    error: Exception | None = None,
    level: str = "critical",
) -> None:
    location = f" [{config_path}]" if config_path else ""
    log_message = f"[{code}]{location} {message}"
    log_fn = getattr(logger, level, logger.error)
    log_fn(log_message)
    if remediation:
        log_fn(f"[{code}] Next step: {remediation}")
    if error is not None:
        logger.debug(f"[{code}] Raw exception: {repr(error)}")


def read_yaml(config_path: str) -> Dict[str, Any]:
    """
    Read the specified YAML configuration file with environment variable substitution
    and guess encoding. Return the configuration data as a dictionary.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Configuration data as a dictionary.

    Raises:
        FileNotFoundError: If the configuration file is not found.
        IOError: If the configuration file cannot be read.
    """

    if not os.path.exists(config_path):
        message = f"Configuration file not found: {config_path}"
        _emit_config_diagnostic(
            "CONFIG_FILE_MISSING",
            message,
            config_path=config_path,
            remediation="Restore conf.yaml from a backup or copy a default template from config_templates/.",
        )
        raise FileNotFoundError(message)

    content = load_text_file_with_guess_encoding(config_path)
    if content is None:
        message = f"Failed to read configuration file with supported encodings: {config_path}"
        _emit_config_diagnostic(
            "CONFIG_FILE_UNREADABLE",
            message,
            config_path=config_path,
            remediation="Verify file encoding and read permissions. UTF-8 is recommended.",
        )
        raise IOError(message)

    if not content.strip():
        message = f"Configuration file is empty: {config_path}"
        _emit_config_diagnostic(
            "CONFIG_FILE_EMPTY",
            message,
            config_path=config_path,
            remediation="Populate the config file with a valid YAML structure before startup.",
        )
        raise IOError(message)

    # Replace environment variables
    pattern = re.compile(r"\$\{(\w+)\}")

    def replacer(match):
        env_var = match.group(1)
        return os.getenv(env_var, match.group(0))

    content = pattern.sub(replacer, content)

    try:
        data = yaml.safe_load(content)
        if data is None:
            message = (
                f"Configuration file did not contain a valid YAML object: {config_path}"
            )
            _emit_config_diagnostic(
                "CONFIG_YAML_EMPTY_OBJECT",
                message,
                config_path=config_path,
                remediation="Ensure the YAML root is a mapping with system_config and character_config sections.",
            )
            raise yaml.YAMLError(message)
        if not isinstance(data, dict):
            message = (
                f"Configuration root must be a mapping/object, got {type(data).__name__}."
            )
            _emit_config_diagnostic(
                "CONFIG_YAML_INVALID_ROOT",
                message,
                config_path=config_path,
                remediation="Wrap configuration values under YAML object keys (e.g., system_config, character_config).",
            )
            raise yaml.YAMLError(message)
        return data
    except yaml.YAMLError as e:
        line_info = ""
        if hasattr(e, "problem_mark") and getattr(e, "problem_mark", None):
            mark = e.problem_mark
            line_info = f" (line {mark.line + 1}, column {mark.column + 1})"
        _emit_config_diagnostic(
            "CONFIG_YAML_PARSE_ERROR",
            f"Error parsing YAML file{line_info}: {e}",
            config_path=config_path,
            remediation="Check indentation, quoting, and list/object syntax around the reported line.",
            error=e,
        )
        raise


def validate_config(config_data: dict) -> Config:
    """
    Validate configuration data against the Config model.

    Args:
        config_data: Configuration data to validate.

    Returns:
        Validated Config object.

    Raises:
        ValidationError: If the configuration fails validation.
    """
    if not isinstance(config_data, dict):
        message = (
            f"Configuration payload must be a dictionary, got {type(config_data).__name__}."
        )
        _emit_config_diagnostic(
            "CONFIG_VALIDATION_INVALID_TYPE",
            message,
            remediation="Ensure read_yaml() returns a mapping and was not overwritten by runtime code.",
        )
        raise TypeError(message)

    try:
        return Config(**config_data)
    except ValidationError as e:
        first_error = e.errors()[0] if e.errors() else {}
        location = ".".join(str(part) for part in first_error.get("loc", [])) or "root"
        reason = first_error.get("msg", str(e))
        _emit_config_diagnostic(
            "CONFIG_VALIDATION_ERROR",
            f"Configuration validation failed at '{location}': {reason}",
            remediation="Compare conf.yaml against config_templates/conf.default.yaml and fix the invalid field type/value.",
            error=e,
        )
        logger.debug(f"[CONFIG_VALIDATION_ERROR] Full payload: {config_data}")
        raise


def load_text_file_with_guess_encoding(file_path: str) -> str | None:
    """
    Load a text file with guessed encoding.

    Parameters:
    - file_path (str): The path to the text file.

    Returns:
    - str: The content of the text file or None if an error occurred.
    """
    encodings = ["utf-8", "utf-8-sig", "gbk", "gb2312", "ascii", "cp936"]

    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                return file.read()
        except UnicodeDecodeError:
            continue
    # If common encodings fail, try chardet to guess the encoding
    try:
        with open(file_path, "rb") as file:
            raw_data = file.read()
        detected = chardet.detect(raw_data)
        if detected["encoding"]:
            return raw_data.decode(detected["encoding"])
    except Exception as e:
        logger.error(f"Error detecting encoding for config file {file_path}: {e}")
    return None


def save_config(config: BaseModel, config_path: Union[str, Path]):
    """
    Saves a Pydantic model to a YAML configuration file.

    Args:
        config: The Pydantic model to save.
        config_path: Path to the YAML configuration file.
    """
    config_file = Path(config_path)
    config_data = config.model_dump(
        by_alias=True, exclude_unset=True, exclude_none=True
    )

    try:
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f, allow_unicode=True)
    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Error writing YAML file: {e}")


def scan_config_alts_directory(config_alts_dir: str) -> list[dict]:
    """
    Scan the config_alts directory and return a list of config information.
    Each config info contains the filename and its display name from the config.

    Parameters:
    - config_alts_dir (str): The path to the config_alts directory.

    Returns:
    - list[dict]: A list of dicts containing config info:
        - filename: The actual config file name
        - name: Display name from config, falls back to filename if not specified
    """
    config_files = []

    # Add default config first
    default_config = read_yaml("conf.yaml")
    config_files.append(
        {
            "filename": "conf.yaml",
            "name": default_config.get("character_config", {}).get(
                "conf_name", "conf.yaml"
            )
            if default_config
            else "conf.yaml",
        }
    )

    # Scan other configs
    for root, _, files in os.walk(config_alts_dir):
        for file in files:
            if file.endswith(".yaml"):
                config_path = os.path.join(root, file)
                try:
                    config: dict = read_yaml(config_path)
                except Exception as e:
                    _emit_config_diagnostic(
                        "CONFIG_ALT_READ_FAILED",
                        f"Skipping invalid alternative config: {config_path}",
                        config_path=config_path,
                        remediation="Fix YAML syntax and required fields in this config file.",
                        error=e,
                        level="warning",
                    )
                    continue
                config_files.append(
                    {
                        "filename": file,
                        "name": config.get("character_config", {}).get(
                            "conf_name", file
                        )
                        if config
                        else file,
                    }
                )
    logger.debug(f"Found config files: {config_files}")
    return config_files


def scan_bg_directory() -> list[str]:
    bg_files = []
    bg_dir = "backgrounds"
    for root, _, files in os.walk(bg_dir):
        for file in files:
            if file.endswith((".jpg", ".jpeg", ".png", ".gif")):
                bg_files.append(file)
    return bg_files
