"""
reminder.py
~~~~~~~~~~~

Handles scheduling and sending of reminder messages for detected action
items.  Uses APScheduler to run jobs at specific times.  The
`schedule_reminders` function accepts a list of `(sentence, due_date)`
pairs and schedules a reminder for each.  If no due date is provided,
the default interval specified in the configuration is used.

The scheduler runs in the background and persists for the lifetime of
the application.  Reminders are sent using the Slack WebClient or a
compatible interface; Teams support can be added by adapting the
`send_reminder` function.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Callable, List, Optional, Tuple

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger

logger = logging.getLogger(__name__)

# Create a single scheduler instance for the module.  It will start
# lazily when the first job is scheduled.
_scheduler: Optional[BackgroundScheduler] = None


def _ensure_scheduler() -> BackgroundScheduler:
    """Ensure that the global APScheduler is initialized and running."""
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
        _scheduler.start()
        logger.info("APScheduler started for reminders")
    return _scheduler


def send_reminder(channel: str, text: str, post_fn: Callable[[str, str], None]) -> None:
    """Send a reminder message via the provided posting function.

    Parameters
    ----------
    channel : str
        The channel (or conversation ID) to post to.
    text : str
        The original action item text.
    post_fn : callable
        A callable that takes `(channel, message)` and sends the
        message.  For Slack, this would be `slack_client.chat_postMessage`;
        for Teams, an analogous API should be supplied.
    """
    reminder_text = f"⏰ Reminder: {text}"
    try:
        post_fn(channel, reminder_text)
    except Exception as exc:
        logger.error("Failed to send reminder to %s: %s", channel, exc)


def schedule_reminders(
    items: List[Tuple[str, Optional[datetime]]],
    channel: str,
    post_fn: Callable[[str, str], None],
    default_minutes: int,
) -> None:
    """Schedule reminders for a list of action items.

    Parameters
    ----------
    items : list of tuple
        Each tuple contains `(sentence, due_date)` as produced by
        `action_items.extract_action_items`.  `due_date` may be ``None``.
    channel : str
        Channel or conversation ID where reminders should be sent.
    post_fn : callable
        Function used to actually send the reminder.  It must accept
        `(channel, message)` parameters.  In Slack, use a lambda that
        calls `slack_client.chat_postMessage(channel=..., text=...)`.
    default_minutes : int
        Number of minutes to wait before sending a reminder when no
        explicit due date is detected.
    """
    scheduler = _ensure_scheduler()
    now = datetime.now()
    for idx, (sentence, due_date) in enumerate(items):
        if due_date is None:
            run_time = now + timedelta(minutes=default_minutes)
        else:
            run_time = due_date
        job_id = f"reminder-{hash(sentence)}-{idx}-{int(run_time.timestamp())}"
        trigger = DateTrigger(run_date=run_time)
        scheduler.add_job(
            send_reminder,
            trigger=trigger,
            args=[channel, sentence, post_fn],
            id=job_id,
            name=f"Reminder for action item: {sentence[:20]}...",
            replace_existing=True,
        )
        logger.info(
            "Scheduled reminder for '%s' at %s in channel %s", sentence, run_time, channel
        )