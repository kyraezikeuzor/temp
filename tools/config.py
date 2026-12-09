"""Load config.yaml and read secrets from environment variables only."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from .errors import ConfigError, MissingSecret

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Read KEY=VALUE lines from .env without overriding the real environment."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class Config:
    def __init__(self, data: dict[str, Any], path: Path | None = None):
        self.data = data
        self.path = path

    @classmethod
    def load(cls, path: str | Path | None = None) -> "Config":
        _load_dotenv(ROOT / ".env")
        candidates = [
            Path(path) if path else None,
            Path(os.environ["PERSONAL_AI_CONFIG"]) if os.environ.get("PERSONAL_AI_CONFIG") else None,
            ROOT / "config.yaml",
            ROOT / "config.example.yaml",
        ]
        for candidate in candidates:
            if candidate and candidate.exists():
                data = yaml.safe_load(candidate.read_text()) or {}
                if not isinstance(data, dict):
                    raise ConfigError("config file must contain a mapping", path=str(candidate))
                return cls(data, candidate)
        raise ConfigError("no config file found; copy config.example.yaml to config.yaml")

    def get(self, dotted: str, default: Any = None) -> Any:
        node: Any = self.data
        for part in dotted.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def require(self, dotted: str) -> Any:
        value = self.get(dotted)
        if value in (None, "", [], {}):
            raise ConfigError(f"missing config value: {dotted}", key=dotted)
        return value

    @staticmethod
    def secret(env_name: str | None) -> str:
        """Return a secret from the environment. Secrets never live in config files."""
        if not env_name:
            raise MissingSecret("no environment variable name configured")
        value = os.environ.get(env_name, "").strip()
        if not value:
            raise MissingSecret(f"environment variable {env_name} is not set", env=env_name)
        return value

    def secret_at(self, dotted_env_key: str) -> str:
        return self.secret(self.get(dotted_env_key))

    def dry_run_default(self) -> bool:
        return bool(self.get("dry_run_by_default", True))
