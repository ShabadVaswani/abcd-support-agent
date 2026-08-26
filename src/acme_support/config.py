from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"

load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str | None
    llm_model: str
    database_url: str


def get_settings() -> Settings:
    return Settings(
        openrouter_api_key=os.environ.get("OPENROUTER_API_KEY"),
        llm_model=os.environ.get("LLM_MODEL", "anthropic/claude-sonnet-4.5"),
        database_url=os.environ.get(
            "DATABASE_URL", f"sqlite:///{DATA_DIR / 'db' / 'acme_support.db'}"
        ),
    )


def load_company_config() -> dict:
    with open(CONFIG_DIR / "company.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_intents_config() -> dict:
    with open(CONFIG_DIR / "intents.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)
