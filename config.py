"""
Configuration — loads settings from environment variables.
"""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # Anthropic
    ANTHROPIC_API_KEY: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    CLAUDE_MODEL: str = field(default_factory=lambda: os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"))

    # GitHub
    GITHUB_TOKEN: str = field(default_factory=lambda: os.getenv("GITHUB_TOKEN", ""))
    GITHUB_WEBHOOK_SECRET: str = field(default_factory=lambda: os.getenv("GITHUB_WEBHOOK_SECRET", ""))

    # Review behaviour
    MAX_FILES_PER_REVIEW: int = field(default_factory=lambda: int(os.getenv("MAX_FILES_PER_REVIEW", "20")))
    MAX_DIFF_LINES: int = field(default_factory=lambda: int(os.getenv("MAX_DIFF_LINES", "500")))
    MIN_SEVERITY_TO_BLOCK: str = field(default_factory=lambda: os.getenv("MIN_SEVERITY_TO_BLOCK", "critical"))

    # Server
    DEBUG: bool = field(default_factory=lambda: os.getenv("DEBUG", "false").lower() == "true")

    def validate(self):
        missing = []
        if not self.ANTHROPIC_API_KEY:
            missing.append("ANTHROPIC_API_KEY")
        if not self.GITHUB_TOKEN:
            missing.append("GITHUB_TOKEN")
        if missing:
            raise EnvironmentError(f"Missing required environment variables: {', '.join(missing)}")
