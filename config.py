"""
Configuration helper for Meeting Summary Bot.

This module centralizes the loading of environment variables and provides
a typed `Config` object used throughout the project.  It uses
`python-dotenv` to optionally load a `.env` file from the project root.
Feel free to extend this class with additional settings.
"""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from a .env file if present
load_dotenv()


@dataclass
class Config:
    """Container for application configuration settings."""

    # Slack configuration
    slack_bot_token: Optional[str] = None
    slack_signing_secret: Optional[str] = None
    slack_app_token: Optional[str] = None

    # Microsoft Teams / Bot Framework configuration
    ms_app_id: Optional[str] = None
    ms_app_password: Optional[str] = None

    # General settings
    summary_channel: Optional[str] = None
    summary_trigger: Optional[str] = None  # e.g. '/summarize'
    default_reminder_minutes: int = 60  # fallback when no due date is detected

    # HTTP server
    host: str = "0.0.0.0"
    port: int = 3000


def get_config() -> Config:
    """
    Read environment variables and return a Config object.

    Returns
    -------
    Config
        Populated configuration dataclass with values from environment
        variables or sensible defaults.
    """
    return Config(
        slack_bot_token=os.getenv("SLACK_BOT_TOKEN"),
        slack_signing_secret=os.getenv("SLACK_SIGNING_SECRET"),
        slack_app_token=os.getenv("SLACK_APP_TOKEN"),
        ms_app_id=os.getenv("MS_APP_ID"),
        ms_app_password=os.getenv("MS_APP_PASSWORD"),
        summary_channel=os.getenv("SUMMARY_CHANNEL", "#general"),
        summary_trigger=os.getenv("SUMMARY_TRIGGER", "/summarize"),
        default_reminder_minutes=int(os.getenv("DEFAULT_REMINDER_MINUTES", "60")),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "3000")),
    )