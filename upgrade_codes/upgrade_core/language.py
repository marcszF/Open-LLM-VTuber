import os
import sys
import ctypes
import locale
import platform
import subprocess


def normalize_language(lang: str | None) -> str:
    """Normalize language tags to the small set supported by the project."""
    if not lang:
        return "en"

    normalized = lang.lower().replace("_", "-")
    if normalized.startswith("zh"):
        return "zh"
    if normalized.startswith("pt"):
        return "pt-br"
    if normalized.startswith("en"):
        return "en"
    return "en"


def get_system_language():
    """Get system language using a combination of methods."""

    os_name = platform.system()

    if os_name == "Windows":
        try:
            # Use Windows API to get the UI language
            windll = ctypes.windll.kernel32  # type: ignore
            ui_lang = windll.GetUserDefaultUILanguage()
            lang_code = locale.windows_locale.get(ui_lang)
            if lang_code:
                return normalize_language(lang_code)
        except Exception:
            pass

    elif os_name == "Darwin":  # macOS
        try:
            # Use defaults command to get the AppleLocale
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleLocale"],
                capture_output=True,
                text=True,
            )
            return normalize_language(result.stdout.strip())
        except Exception:
            pass

    elif os_name == "Linux":
        # Check the LANG environment variable
        lang = os.environ.get("LANG")
        if lang:
            return normalize_language(lang)

    # Fallback to using locale.getpreferredencoding()
    encoding = locale.getpreferredencoding()
    if encoding.lower() in ("cp936", "gbk", "big5"):
        return "zh"

    return normalize_language(locale.getlocale()[0])


def select_language():
    """Select language based on command-line argument or system language"""
    if len(sys.argv) > 1:
        raw_arg = sys.argv[1].lower().replace("_", "-")
        if raw_arg in {"zh", "en", "pt", "pt-br"}:
            return normalize_language(raw_arg)
    return get_system_language()
