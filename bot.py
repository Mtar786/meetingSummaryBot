"""
bot.py
~~~~~~

Main entry point for the Meeting Summary Bot service.  It wires
together the summarization, action item extraction and reminder
scheduling components and exposes HTTP endpoints for Slack (and
optionally Microsoft Teams) to deliver events.

The Slack integration uses the official `slack_bolt` library.  You
must create a Slack app with the appropriate scopes and configure the
environment variables as described in the README.  To add support for
Microsoft Teams, extend the TODO sections with the Bot Framework
integration.
"""

from __future__ import annotations

import logging
from typing import Dict, List

from flask import Flask, request, make_response
from slack_bolt import App as SlackApp
from slack_bolt.adapter.flask import SlackRequestHandler
from slack_sdk import WebClient

from config import get_config
from summarizer import summarize
from action_items import extract_action_items
from reminder import schedule_reminders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration from environment
config = get_config()


# ---------------------------------------------------------------------------
# Slack integration
# ---------------------------------------------------------------------------
if config.slack_bot_token and config.slack_signing_secret:
    # Initialize the Slack Bolt app
    slack_app = SlackApp(token=config.slack_bot_token, signing_secret=config.slack_signing_secret)
    slack_client: WebClient = slack_app.client

    # A simple in‑memory store of recent messages per channel.  This
    # dictionary maps channel IDs to lists of message strings.  In a
    # production deployment you should persist this data in a database.
    CHANNEL_TRANSCRIPTS: Dict[str, List[str]] = {}

    @slack_app.event("message")
    def handle_message_events(event, say):
        """Accumulate messages for later summarization.

        Ignores messages sent by bots and messages that are part of a
        thread (we treat each thread as its own conversation).  When a
        user posts a message, we append the text to the transcript for
        that channel.
        """
        # Skip bot messages and message changed events
        if event.get("bot_id") or event.get("subtype"):
            return
        channel = event.get("channel")
        text = event.get("text", "").strip()
        if not channel or not text:
            return
        CHANNEL_TRANSCRIPTS.setdefault(channel, []).append(text)

    @slack_app.command(config.summary_trigger or "/summarize")
    def handle_summary_command(ack, respond, command):
        """Respond to the slash command by summarizing recent messages.

        This handler extracts the accumulated transcript for the channel
        where the command was invoked, generates a summary, detects
        action items, posts the result back to the channel and
        schedules reminders.
        """
        ack()  # acknowledge the command
        channel_id = command.get("channel_id")
        # Pull the transcript for the channel; default to empty list
        messages = CHANNEL_TRANSCRIPTS.get(channel_id, [])
        if not messages:
            respond("There is nothing to summarize in this channel yet.")
            return
        full_text = "\n".join(messages)
        # Generate summary and detect action items
        summary_text = summarize(full_text)
        action_items = extract_action_items(full_text)
        # Build a response block
        lines: List[str] = []
        lines.append("*Here’s a summary of the recent discussion:*\n")
        lines.append(summary_text if summary_text else "No salient points detected.")
        lines.append("\n*Action items:*\n")
        if not action_items:
            lines.append("No action items detected.")
        else:
            for idx, (sentence, due_date) in enumerate(action_items, start=1):
                if due_date:
                    due_str = due_date.strftime("%Y-%m-%d %H:%M")
                else:
                    due_str = f"in {config.default_reminder_minutes} minutes"
                lines.append(f"{idx}. {sentence} — due {due_str}")
        response_text = "\n".join(lines)
        # Post summary and action list back to the channel via the respond function
        respond(response_text)
        # Schedule reminders
        # Provide a simple post function for the scheduler; Slack SDK
        # expects keyword arguments but APScheduler passes args
        post_fn = lambda ch, msg: slack_client.chat_postMessage(channel=ch, text=msg)
        schedule_reminders(
            action_items,
            channel_id,
            post_fn,
            config.default_reminder_minutes,
        )
        # Clear the transcript once summarized
        CHANNEL_TRANSCRIPTS[channel_id] = []

    # Create a Flask app and bind Slack events to it
    flask_app = Flask(__name__)
    slack_handler = SlackRequestHandler(slack_app)

    @flask_app.route("/slack/events", methods=["POST"])
    def slack_events():
        return slack_handler.handle(request)

else:
    slack_app = None
    flask_app = Flask(__name__)
    logger.warning(
        "Slack configuration not provided; Slack integration is disabled."
    )


# ---------------------------------------------------------------------------
# Teams integration (placeholder)
# ---------------------------------------------------------------------------
if config.ms_app_id and config.ms_app_password:
    # TODO: Implement Microsoft Teams integration using Bot Framework
    logger.info(
        "Teams credentials detected, but Teams integration is not yet implemented."
    )


def create_app():
    """Factory to create the Flask application for deployment."""
    return flask_app


if __name__ == "__main__":
    # Run the Flask development server for local testing
    flask_app.run(host=config.host, port=config.port)