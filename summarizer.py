"""
summarizer.py
~~~~~~~~~~~~~~~~

This module contains an extractive summarizer that uses basic
natural‑language processing techniques to produce a concise summary of
longer text.  It is intentionally simple and dependency‑light so that
the Meeting Summary Bot can run in constrained environments.

The summarizer tokenizes the input into sentences, assigns each
sentence a score based on the frequency of its non‑stopword tokens, and
returns the top‐scoring sentences in their original order.  You can
replace this implementation with your own more sophisticated model by
maintaining the same function signature.
"""

from __future__ import annotations

from typing import List
import string

try:
    import nltk
    from nltk.tokenize import sent_tokenize, word_tokenize
    from nltk.corpus import stopwords
except ImportError as exc:
    raise ImportError(
        "nltk is required for summarization; please install it and "
        "add 'nltk' to your requirements.txt."
    ) from exc

# Download required NLTK data packages.  If they have already been
# downloaded, these calls will return immediately.  We use quiet=True
# to suppress console output on startup.
try:
    nltk.download("punkt", quiet=True)
    nltk.download("stopwords", quiet=True)
except Exception:
    # If download fails (e.g. due to network restrictions), users must
    # manually download these corpora.  Summarization will still work
    # without stopwords, though results may be poorer.
    pass


def summarize(text: str, num_sentences: int = 3) -> str:
    """Generate a summary consisting of the most significant sentences.

    Parameters
    ----------
    text : str
        The full text to summarize.  May span multiple messages or
        paragraphs.
    num_sentences : int, optional
        The number of sentences to include in the summary.  Defaults
        to 3.

    Returns
    -------
    str
        A string containing the concatenated summary sentences in
        their original order.  If the input text contains fewer
        sentences than `num_sentences`, the original text is returned.
    """
    if not text or not text.strip():
        return ""

    sentences: List[str] = sent_tokenize(text)
    if len(sentences) <= num_sentences:
        return text

    # Build a frequency table for non‑stopword tokens
    try:
        stop_words = set(stopwords.words("english"))
    except LookupError:
        stop_words = set()

    punctuation = set(string.punctuation)
    freq_table: dict[str, int] = {}

    for sentence in sentences:
        words = word_tokenize(sentence.lower())
        for word in words:
            if word in stop_words or word in punctuation:
                continue
            freq_table[word] = freq_table.get(word, 0) + 1

    # Score each sentence by summing the frequencies of its words
    sentence_scores: dict[str, int] = {}
    for sentence in sentences:
        words = word_tokenize(sentence.lower())
        for word in words:
            if word in freq_table:
                sentence_scores[sentence] = sentence_scores.get(sentence, 0) + freq_table[word]

    # Select the top n sentences with the highest scores
    ranked_sentences = sorted(sentence_scores.items(), key=lambda item: item[1], reverse=True)
    selected = [sentence for sentence, _ in ranked_sentences[:num_sentences]]

    # Preserve the original ordering of selected sentences
    selected.sort(key=lambda s: sentences.index(s))

    return " ".join(selected)