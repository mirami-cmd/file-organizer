"""File type rules and configuration."""

from pathlib import Path
from typing import Any

import yaml

DEFAULT_RULES: dict[str, list[str]] = {
    "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf", ".odt", ".csv"],
    "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "code": [".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs", ".cpp", ".c", ".h", ".rb", ".php"],
    "web": [".html", ".css", ".scss", ".less", ".json", ".xml", ".yaml", ".yml", ".toml"],
    "executables": [".exe", ".msi", ".dmg", ".app", ".deb", ".rpm", ".apk"],
    "fonts": [".ttf", ".otf", ".woff", ".woff2", ".eot"],
    "data": [".sql", ".db", ".sqlite", ".sqlite3", ".mdb", ".accdb"],
}


def load_custom_rules(path: Path) -> dict[str, list[str]]:
    """Load rules from YAML file."""
    with open(path) as f:
        data: dict[str, Any] = yaml.safe_load(f)
    return data.get("rules", DEFAULT_RULES)


def create_default_config(path: Path) -> None:
    """Create a default YAML config file."""
    config = {"rules": DEFAULT_RULES}
    with open(path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)