from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
NOTEBOOKS_DIR = ROOT_DIR / "notebooks"

load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str | None
    llm_model: str
    database_url: str


def get_settings() -> Settings:
    return Settings(
        openrouter_api_key=os.environ.get("OPENROUTER_API_KEY"),
        llm_model=os.environ.get("LLM_MODEL", "anthropic/claude-sonnet-5"),
        database_url=os.environ.get(
            "DATABASE_URL", f"sqlite:///{DATA_DIR / 'db' / 'abcd_support.db'}"
        ),
    )
