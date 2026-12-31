"""Local-only usage limits and source-provenance helpers for the web page."""

import json
import math
import re
import threading
import time

import numpy as np

import answers
import audit
import chunk_comparison
import retrieval

MINUTE = 60.0
DAY = 24 * 60 * 60.0
REFERENCE_PATH = audit.ROOT / "data" / "reference_passages.json"

LIST_MARKER = re.compile(
    r"\s*(?:(?P<bullet>[•◦▪●○‧]|[-–](?=\s)|o(?=\s*$))"
    r"|\(?(?P<paren>\d{1,2}|[ivx]{1,5}|[a-z]|[A-H])\)"
    r"|(?P<dot>\d{1,2}|[ivx]{1,5}|[a-z]|[A-H])\.)(?=\s|$)")
LIST_INTRO = re.compile(
    r"(?::|\b(?:the\s+following|as\s+follows)\b[^.:]{0,80}?[.:])(?=[ \t]*(?:\n|$))", re.IGNORECASE)
ITEM_END = re.compile(r"(?:[.;:?!]|\b(?:and|or))\s*$")
MANUAL_HEADING = re.compile(r"(?m)^[ \t]*[B-Z]\.[ \t]*(?:\n\s*)?(?:Nationally|Other)\b")
ROMAN = ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii",
         "xiv", "xv", "xvi", "xvii", "xviii", "xix", "xx")
MAX_LIST_CHARS = 6000


def markers(line):
    """Return the possible (style, position) readings of a line's list marker."""
    match = LIST_MARKER.match(line)
    if not match:
        return []
    if match["bullet"]:
        return [(("bullet", ""), 1)]
    delimiter, value = (")", match["paren"]) if match["paren"] else (".", match["dot"])
    if value.isdigit():
        return [(("number", delimiter), int(value))]
    found = []
    if value in ROMAN:
        found.append((("roman", delimiter), ROMAN.index(value) + 1))
    if len(value) == 1:
        case = "upper" if value.isupper() else "lower"
        found.append(((case, delimiter), ord(value.lower()) - ord("a") + 1))
    return found


def list_end(text, position):
    """Return where the marked list starting after position ends, or None if there is none."""
    style = expected = possible_end = end = None
    nested = set()
    blank = False
    offset = position
    for line in text[position:].splitlines(keepends=True):
        line_end = offset + len(line.rstrip())
        offset += len(line)
        if not line.strip():
            blank = True
            continue
        found = markers(line)
        if style is None:
            if not found:
                return None
            style, number = min(found, key=lambda item: item[1])
            expected, end, blank = number + 1, line_end, False
            continue
        if any(kind == style and (kind[0] == "bullet" or number == expected)
               for kind, number in found):
            if style[0] == "bullet" and possible_end:
                break
            expected += 1
            possible_end = None
        elif found:
            starts = {kind for kind, number in found
                      if number == 1 and kind != style and kind[0] != "upper"}
            if not starts and not any(kind in nested for kind, _ in found):
                break
            nested |= starts
        elif blank and not possible_end and ITEM_END.search(text[position:end]):
            # A new paragraph ends the list unless its next item turns up later.
            possible_end = end
        end, blank = line_end, False
    return possible_end or end


def complete_list(text, start, end):
    """Extend an excerpt over any list it introduces.

    Returns the new end and whether the excerpt still stops partway through a list.
    """
    new_end = end
    unbounded = False
    for intro in LIST_INTRO.finditer(text):
        position = intro.end()
        if not start < position <= end:
            continue
        found = list_end(text, position)
        if found is None:
            # Unmarked items: a closing colon runs to the next manual heading.
            if not intro[0].endswith(":") or text[position:end].strip():
                continue
            heading = MANUAL_HEADING.search(text, position)
            found = len(text[:heading.start() if heading else len(text)].rstrip())
        if found - end > MAX_LIST_CHARS:
            unbounded = True
        else:
            new_end = max(new_end, found)
    if unbounded:
        return new_end, True
    if new_end > end:
        return new_end, False
    following = next((line for line in text[end:].splitlines() if line.strip()), "")
    marked = [found for found in map(markers, text[start:end].splitlines()) if found]
    if marked and any(
        (kind, 1 if kind[0] == "bullet" else number + 1) in markers(following)
        for kind, number in marked[-1]
    ):
        return end, True
    last_block = re.split(r"\n[ \t]*\n", text[start:end].rstrip())[-1]
    return end, bool(markers(last_block) and not ITEM_END.search(last_block))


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


def find_words(text, words, position=0):
    """Find words in source text, allowing any line breaks and spacing between them."""
    return re.compile(r"\s*".join(map(re.escape, words.split()))).search(text, position)


def reference_questions():
    """Read the 30 reviewed questions, their quotes, and the reviewed passage boundaries."""
    text = chunk_comparison.EVALUATION_PATH.read_text(encoding="utf-8")
    spans = json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))
    blocks = re.split(r"(?m)^(?=### \d+\. )", text)[1:]
    questions = {}
    for record, block in zip(chunk_comparison.load_questions(), blocks):
        number = record["question_id"]
        quotes = [" ".join(re.sub(r"(?m)^>", "", quote).split()) for quote in re.findall(
            r"(?m)^\[Part \d, PDF page \d+\]\(\S+\):\n\n((?:>.*\n)+)", block)]
        answerable = record["expected_outcome"] == "answer"
        if answerable != bool(quotes) or answerable != (str(number) in spans):
            raise ValueError("Reference passages do not match the evaluation set")
        questions[number] = {"question": record["question"], "quotes": quotes,
                             "spans": spans.get(str(number), [])}
    return questions


def reference_passage(entry, retriever):
    """Slice the reviewed passages from the loaded snapshot; no model is involved."""
    passages = []
    for span in entry["spans"]:
        key = (span["part"], span["section_id"])
        section, pages, document = retriever.section_map[key]
        text, ranges = retrieval.section_text(section, pages)
        first = find_words(text, span["from"])
        last = first and find_words(text, span["to"], first.start())
        if (not last or find_words(text, span["from"], first.start() + 1)
                or section["policy_status"]["value"] != "unknown"):
            raise answers.EvidenceError("source_changed", "Reference passage is not in the source.")
        fragments = []
        for low, high, page in ranges:
            left, right = max(low, first.start()), min(high, last.end())
            if left < right:
                fragments.append({"pdf_page": page, "text": text[left:right],
                                  "url": f"{document['source_url']}#page={page}"})
        passages.append({"part": key[0], "section_id": key[1], "title": section["title"],
                         "pages": fragments})
    shown = [" ".join("\n".join(page["text"] for page in passage["pages"]).split())
             for passage in passages]
    for quote in entry["quotes"]:
        # Spacing is ignored because extracted lines can wrap inside a reviewed quote.
        if not any(find_words(body, quote) for body in shown):
            raise answers.EvidenceError("source_changed", "Reviewed quote is not in the passage.")
    keys = list(dict.fromkeys((item["part"], item["section_id"]) for item in passages))
    return passages, retriever.catalog.resolve(keys) if keys else []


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
    end, partial_list = complete_list(text, start, end)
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
            "pages": fragments, "partial_list": partial_list}
