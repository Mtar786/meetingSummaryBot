"""
action_items.py
~~~~~~~~~~~~~~~~

Extract potential action items from free‑form discussion text and
optionally detect due dates.  An action item is simply a sentence
that appears to contain a request, command, or commitment.  This
module uses a set of keyword heuristics to identify such sentences
and the `dateutil` library to parse due dates introduced with the
preposition "by".

If you want more sophisticated task extraction (for example using
machine learning or natural language understanding), you can replace
the `extract_action_items` function with your own implementation.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

try:
    import nltk
    from nltk.tokenize import sent_tokenize
except ImportError as exc:
    raise ImportError(
        "nltk is required for action item extraction; please install it and "
        "add 'nltk' to your requirements.txt."
    ) from exc

from dateutil import parser as date_parser

# Download the sentence tokenizer if it's not already present
try:
    nltk.download("punkt", quiet=True)
except Exception:
    pass

# Keywords and phrases that often signal a task or action item.
ACTION_INDICATORS = [
    "action item",
    "todo",
    "to do",
    "task",
    "please",
    "can you",
    "could you",
    "let us",
    "we need to",
    "need to",
    "should",
    "must",
    "will",
    "shall",
]

# Regular expression to find due date phrases introduced by the word 'by'.
# Captures the text after 'by' until a punctuation mark or end of sentence.
DUE_DATE_REGEX = re.compile(r"\bby\s+([^.,;!\n]+)", re.IGNORECASE)


def _find_due_date(sentence: str) -> Optional[datetime]:
    """Try to parse a due date from a sentence using the `by` clause.

    Parameters
    ----------
    sentence : str
        A sentence potentially containing a due date phrase such as
        "by next Friday" or "by 2025‑09‑10".

    Returns
    -------
    datetime, optional
        Parsed datetime in the local timezone if detection is
        successful, otherwise ``None``.
    """
    match = DUE_DATE_REGEX.search(sentence)
    if not match:
        return None
    phrase = match.group(1).strip()
    # Attempt to parse the date phrase.  We use fuzzy parsing to allow
    # extraneous words (e.g. "end of next week").
    try:
        dt = date_parser.parse(phrase, fuzzy=True)
        # If the parsed date appears to be in the past, assume it means
        # the next occurrence.  We compare against the current date in
        # the local timezone.
        now = datetime.now()
        if dt < now:
            # For relative expressions like "next Friday" dateutil
            # already returns a future date.  For absolute dates that
            # have passed (e.g. "Aug 1" when it's Aug 2) add a year.
            dt = dt.replace(year=now.year + 1)
        return dt
    except (ValueError, OverflowError, date_parser.ParserError):
        return None


def extract_action_items(text: str) -> List[Tuple[str, Optional[datetime]]]:
    """Identify action items in the provided text.

    Parameters
    ----------
    text : str
        Arbitrary multi‑sentence text from a chat or meeting transcript.

    Returns
    -------
    list of tuple
        A list of `(sentence, due_date)` pairs.  `due_date` may be
        ``None`` when no due date is detected.  Returned sentences
        retain their original capitalization and punctuation.
    """
    if not text or not text.strip():
        return []

    sentences: List[str] = sent_tokenize(text)
    action_items: List[Tuple[str, Optional[datetime]]] = []

    for sentence in sentences:
        lower = sentence.lower()
        if any(indicator in lower for indicator in ACTION_INDICATORS):
            due_date = _find_due_date(sentence)
            action_items.append((sentence.strip(), due_date))

    return action_items