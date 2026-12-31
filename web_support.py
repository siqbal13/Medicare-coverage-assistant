"""Local-only usage limits and source-provenance helpers for the web page."""

import math
import threading
import time

import numpy as np

import answers
import retrieval

MINUTE = 60.0
DAY = 24 * 60 * 60.0


class LimitReached(Exception):
    def __init__(self, reason, wait_seconds=None):
        super().__init__(reason)
        self.reason = reason  # "minute", "daily" or "in_progress"
        self.wait_seconds = wait_seconds


class RequestLimiter:
    """Per-process limits; each browser session supplies its own timestamps."""

    # The page caches the limiter across code reloads, so it must catch this
    # instance's exception class, not a freshly imported one.
    LimitReached = LimitReached

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self._lock = threading.Lock()
        self._attempts = []
        self._in_flight = False

    def _refusal(self, now, session_attempts):
        self._attempts[:] = [stamp for stamp in self._attempts if now - stamp < DAY]
        session_attempts[:] = [stamp for stamp in session_attempts if now - stamp < DAY]
        if self._in_flight:
            return LimitReached("in_progress")
        waits = []
        for attempts, daily_limit in ((self._attempts, 30), (session_attempts, 10)):
            if attempts and now - attempts[-1] < MINUTE:
                waits.append((MINUTE - (now - attempts[-1]), "minute"))
            if len(attempts) >= daily_limit:
                waits.append((DAY - (now - attempts[-daily_limit]), "daily"))
        if waits:
            # Report whichever limit keeps the visitor waiting longest.
            wait, reason = max(waits)
            return LimitReached(reason, max(1, math.ceil(wait)))
        return None

    def would_refuse(self, session_attempts):
        """Whether acquire would be refused right now. Reserves nothing."""
        with self._lock:
            return self._refusal(self.clock(), session_attempts) is not None

    def acquire(self, session_attempts):
        with self._lock:
            now = self.clock()
            refusal = self._refusal(now, session_attempts)
            if refusal:
                raise refusal
            self._attempts.append(now)
            session_attempts.append(now)
            self._in_flight = True

    def release(self):
        with self._lock:
            self._in_flight = False


def ranked_passage(question, result, retriever):
    """Return the top selected-root chunk split into source-verified PDF pages."""
    chosen = result["passages"]
    if retriever.resolve_sections(chosen) != result["sections"]:
        raise answers.EvidenceError("source_changed", "Source changed before display.")
    keys = {(item["part"], item["section_id"]) for item in chosen}
    vector = np.asarray(next(iter(retriever.model.query_embed(question))), dtype=np.float32)
    norm = np.linalg.norm(vector)
    if vector.ndim != 1 or norm == 0 or not np.isfinite(vector).all():
        raise ValueError("Invalid query embedding")
    scores = retriever.vectors @ (vector / norm)
    if scores.ndim != 1 or len(scores) != len(retriever.chunks) or not np.isfinite(scores).all():
        raise ValueError("Invalid chunk scores")
    ranked = sorted(
        (index for index, chunk in enumerate(retriever.chunks)
         if (chunk["part"], chunk["section_id"]) in keys),
        key=lambda index: (-float(scores[index]), retriever.chunks[index]["chunk_id"]),
    )
    if not ranked:
        raise answers.EvidenceError("incomplete_text", "No selected chunk is available.")
    chunk = retriever.chunks[ranked[0]]
    key = (chunk["part"], chunk["section_id"])
    section, pages, document = retriever.section_map[key]
    verified = next((item for item in result["sections"]
                     if (item["part"], item["section_id"]) == key), None)
    if (verified is None or verified["source_url"] != document["source_url"]
            or chunk["policy_status"]["value"] != "unknown"):
        raise answers.EvidenceError("source_changed", "Selected source metadata changed.")
    text, ranges = retrieval.section_text(section, pages)
    start, end = chunk["section_char_start"], chunk["section_char_end"]
    if not (0 <= start < end <= len(text)) or text[start:end] != chunk["text"]:
        raise answers.EvidenceError("source_changed", "Selected chunk does not match the source.")
    fragments = []
    for first, last, page in ranges:
        left, right = max(first, start), min(last, end)
        if left >= right:
            continue
        fragment = text[left:right]
        verified_page = next((item for item in verified["pages"]
                              if item["pdf_page"] == page), None)
        if (not verified_page or verified_page.get("flowchart_only")
                or fragment not in verified_page["text"]
                or fragment not in pages[page - 1]["text"]):
            raise answers.EvidenceError("source_changed", "Selected passage page changed.")
        fragments.append({"pdf_page": page, "text": fragment,
                          "url": f"{document['source_url']}#page={page}"})
    if not fragments:
        raise answers.EvidenceError("incomplete_text", "No selected passage text is available.")
    return {"part": key[0], "section_id": key[1], "title": verified["title"],
            "pages": fragments}
