"""Local Streamlit interface for the CMS snapshot evidence selector."""

import html
from pathlib import Path
import re
import sys
import sysconfig
import threading
import traceback

import streamlit as st

import answers
import embedding_cache
import web_support

APP_DIR = Path(__file__).resolve().parent
EXAMPLES = (
    ("Heart valve registry",
     "Which two stroke-related events must the registry track after an aortic heart valve replacement through a catheter?"),
    ("Swallowing therapy",
     "Who does the manual describe as an appropriate candidate for swallowing therapy?"),
    ("HIV prevention counseling",
     "What topics must HIV prevention counseling cover for someone being assessed for or using PrEP?"),
)
BULLET = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])(?:\s+|$)")
MARKER_ONLY = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])$")
TEXT_FENCE = re.compile(r"(?ms)^```(?:text|json)\n(.*?)\n```(?=\n|$)")
NO_ANSWER = ("I don't know. I couldn't find an answer to this in the Medicare "
             "coverage manual sections I searched.")
DAILY_LIMIT_MESSAGE = "The daily question limit has been reached. Please try again later."
PROCESSING_MESSAGE = "Another question is still being processed. Please try again in a moment."
RENDERED_EXPLANATION = (
    "The model selected passage IDs; the following is verbatim extracted section text and its "
    "detected references, not a model-written answer. Extraction and reference detection may "
    "miss conditions; the excerpts must not be treated as a complete list. Relevance and current "
    "applicability are not established. Consult the linked PDFs."
)
PLAIN_EXPLANATION = (
    "The following text comes from the Medicare coverage manual, along with related references. "
    "Some conditions or references may be missing, so this may not be a complete list. "
    "The information may not be current. Consult the linked PDFs."
)


def format_passage(text):
    """Reflow PDF line breaks while preserving every non-whitespace character."""
    paragraphs = []
    current = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if current and not MARKER_ONLY.fullmatch(" ".join(current)):
                paragraphs.append(" ".join(current))
                current = []
            continue
        if BULLET.match(line) and current:
            paragraphs.append(" ".join(current))
            current = []
        current.append(line)
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs)


def plain_markdown(text):
    """Escape source text so it remains text rather than HTML or Markdown."""
    escaped = html.escape(text, quote=False)
    return re.sub(r"([\\`*_{}\[\]()#+.!>~|$=-])", r"\\\1", escaped)


def show_full_result(rendered):
    position = 0
    for match in TEXT_FENCE.finditer(rendered):
        prose = rendered[position:match.start()]
        if prose.strip():
            st.markdown(prose)
        st.markdown(plain_markdown(format_passage(match.group(1))))
        position = match.end()
    if rendered[position:].strip():
        st.markdown(rendered[position:])


@st.cache_resource
def shared_services():
    return {"limiter": web_support.RequestLimiter(), "retriever": None,
            "retriever_lock": threading.Lock(), "setup_lock": threading.Lock(),
            "input_digest": None}


def prepare_services():
    services = shared_services()
    with services["setup_lock"]:
        context = embedding_cache.input_context()
        if services["retriever"] is None or services["input_digest"] != context[0]:
            with st.spinner("Preparing the Medicare manual for search. This may take a little while."):
                with services["retriever_lock"]:
                    retriever = answers.LocalRetriever(chunk_strategy="section_aware",
                                                       cache_context=context)
                    if embedding_cache.input_context()[0] != context[0]:
                        raise ValueError("Retrieval inputs changed during initialization")
                    services["retriever"] = retriever
                    services["input_digest"] = context[0]
    return services


def show_warnings(result, retriever):
    warnings = []
    notice = result.get("retired_notice")
    if notice:
        message = (f"Historical: NCD {notice['section_id']} is marked retired or removed. "
                   f"[Part {notice['part']}, PDF page {notice['pdf_page']}]"
                   f"({notice['source_url']}#page={notice['pdf_page']}).")
        for replacement in notice["replacements"]:
            targets = [(section, doc) for _, section, _, doc in retriever.sections
                       if section["id"] == replacement["section_id"]]
            if len(targets) == 1:
                section, doc = targets[0]
                message += (f" Named replacement: [NCD {replacement['section_id']}]"
                            f"({doc['source_url']}#page={section['start']['pdf_page']}).")
            else:
                message += f" Named replacement: NCD {replacement['section_id']} (location unclear)."
        warnings.append(message)
    if result.get("relevance_warning"):
        warnings.append("This passage may not answer your question. "
                        "The selected text may not be relevant.")
    for section in result.get("sections", []):
        source = section["source_url"]
        first_page = section["pages"][0]["pdf_page"]
        if section.get("cited_statutory_authority"):
            warnings.append(f"NCD {section['section_id']} cites statutory authority outside this snapshot "
                            f"that was not verified. [Source PDF]({source}#page={first_page}).")
        for omission in section.get("omissions", []):
            warnings.append(f"NCD {section['section_id']}: {omission} "
                            f"[Source PDF]({source}#page={first_page}).")
        for historical in section.get("historical_references", []):
            link = (f"[NCD {historical['section_id']}]"
                    f"({historical['source_url']}#page={historical['pdf_page']})")
            state = ("marked retired or removed" if historical["status"] == "retired"
                     else "not marked retired; current status unverified")
            message = f"Historical reference: {link} is {state}."
            for replacement in historical.get("replacements", []):
                targets = [(item, doc) for _, item, _, doc in retriever.sections
                           if item["id"] == replacement["section_id"]]
                if len(targets) == 1:
                    item, doc = targets[0]
                    message += (f" Named replacement: [NCD {replacement['section_id']}]"
                                f"({doc['source_url']}#page={item['start']['pdf_page']}).")
                else:
                    message += f" Named replacement: NCD {replacement['section_id']} (location unclear)."
            warnings.append(message)
        for page in section["pages"]:
            url = f"{source}#page={page['pdf_page']}"
            if page.get("flowchart_only"):
                warnings.append(f"[PDF page {page['pdf_page']}]({url}) contains an image-only "
                                "flowchart, not extracted or used as written text.")
            for omission in page.get("omissions", []):
                warnings.append(f"PDF page {page['pdf_page']}: {omission} [View source]({url}).")
        if section["part"] == 4 and section["section_id"] == "280.3":
            warnings.append("[NCD 280.3 flowchart, Part 4 PDF page 106]"
                            "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/"
                            "ncd103c1_part4.pdf#page=106) is for reference only, not individual decisions.")
    if warnings:
        st.warning("\n\n".join(f"- {warning}" for warning in warnings))


def limit_message(error):
    if error.reason == "minute":
        unit = "second" if error.wait_seconds == 1 else "seconds"
        return f"Please wait {error.wait_seconds} {unit} before asking another question."
    if error.reason == "daily":
        return DAILY_LIMIT_MESSAGE
    return PROCESSING_MESSAGE


def code_location(filename):
    """Return a printable name only for a real project or installed Python file."""
    try:
        path = Path(filename).resolve()
        if not path.is_file():
            return None
        for name in ("purelib", "platlib", "stdlib"):
            root = Path(sysconfig.get_path(name)).resolve()
            if path.is_relative_to(root):
                return path.relative_to(root).as_posix()
        return path.relative_to(APP_DIR).as_posix()
    except (OSError, ValueError):
        return None


def log_unexpected(error):
    """Print exception types and code locations to Terminal.

    Messages, local variables and source lines are never read, since they can
    contain the question, passages or the API key.
    """
    lines = []
    seen = set()
    label = "Unexpected error"
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        lines.append(f"{label}: {type(error).__name__}")
        for frame, line in traceback.walk_tb(error.__traceback__):
            location = code_location(frame.f_code.co_filename)
            if location:
                lines.append(f"  {location}:{line} in {frame.f_code.co_name}")
        label = "Caused by"
        error = error.__cause__ or error.__context__
    print("\n".join(lines), file=sys.stderr, flush=True)


def submit(question, services, session_attempts):
    try:
        key = answers.load_key(env={})
    except answers.ProviderError:
        st.error("The app isn't ready to answer questions. Please contact the person running it. "
                 "No request was made.")
        return
    lock = services["retriever_lock"]
    if not lock.acquire(blocking=False):
        st.warning(PROCESSING_MESSAGE)
        return False
    try:
        retriever = services["retriever"]

        def selector(text, passages):
            services["limiter"].acquire(session_attempts)
            try:
                selection = answers.select_with_gemini(text, passages, key)
                if selection is None:
                    raise answers.ProviderError("Invalid selector response.")
                return selection
            finally:
                services["limiter"].release()

        try:
            result = answers.answer(question, retriever, selector, warn_on_irrelevant=True)
            if result["status"] != "evidence":
                show_warnings(result, retriever)
                reason = result.get("reason")
                if reason == "Individual coverage or eligibility decisions are outside scope.":
                    st.info("This tool cannot decide whether a person is covered or eligible.")
                elif reason in ("No sufficiently relevant snapshot passage was found.",
                                "The model returned an empty passage_ids array."):
                    st.info(NO_ANSWER)
                else:
                    st.error("I couldn't provide an answer. Please consult the Medicare manual "
                             "or ask a different question.")
                return
            try:
                passage = web_support.ranked_passage(question, result, retriever)
            except (answers.EvidenceError, ValueError):
                show_warnings(result, retriever)
                raise
            st.subheader(f"NCD {passage['section_id']} — {passage['title']}")
            for page in passage["pages"]:
                st.markdown(f"Part {passage['part']}, [PDF page {page['pdf_page']}]({page['url']})")
                st.markdown(plain_markdown(format_passage(page["text"])))
            show_warnings(result, retriever)
            rendered = answers.render("", result, retriever).partition("\n\n")[2]
            if RENDERED_EXPLANATION not in rendered:
                raise answers.EvidenceError("display", "Unrecognized result format.")
            rendered = rendered.replace(RENDERED_EXPLANATION, PLAIN_EXPLANATION, 1)
            with st.expander("Show more — full selected sections and references"):
                show_full_result(rendered)
        finally:
            if hasattr(retriever, "last_candidate_scores"):
                del retriever.last_candidate_scores
    except web_support.LimitReached as error:
        st.warning(limit_message(error))
        return False
    except answers.ProviderError as error:
        if error.status_code == 429:
            st.error("Google's free limit has been reached. Please try again later. "
                     "No automatic retry was made.")
        elif error.status_code in (401, 403):
            st.error("Google couldn't process the request. Please contact the person running this app.")
        else:
            st.error("Google could not complete the request. Please try again later. "
                     "No automatic retry was made.")
    except (answers.EvidenceError, ValueError) as error:
        if not isinstance(error, answers.EvidenceError):
            log_unexpected(error)
        st.error("The Medicare manual information could not be checked. No answer is available.")
    except Exception as error:
        log_unexpected(error)
        st.error("The local app could not complete the request. No answer is available.")
    finally:
        lock.release()


def capture_question():
    question = st.session_state.get("question_entry", "")
    st.session_state["submitted_question"] = question
    if question.strip():
        st.session_state["asked_question"] = question.strip()


def show_asked_question():
    asked = st.session_state.get("asked_question")
    if asked:
        st.text(f"You asked: {asked}")


def choose_example(question):
    st.session_state["question_entry"] = question


def main():
    st.set_page_config(page_title="Medicare Coverage Policy Assistant", layout="wide")
    st.title("Medicare Coverage Policy Assistant")
    st.warning("Not medical or coverage advice. Do not use this to determine an individual's coverage.")
    st.caption("CMS manual snapshot retrieved 2026-12-23. Sections shown are not marked retired; "
               "their current status is unverified.")
    st.caption("Local professional/developer prototype only, not consumer use or clinical practice. "
               "Do not make this available to minors or to users in the EEA, UK, or Switzerland "
               "using unpaid Gemini services.")
    confirmed = st.checkbox(
        "I am the local operator and confirm this is professional/developer use, "
        "the Google project is on the free tier with no billing account, and the applicable "
        "Google terms and regional and age restrictions are met."
    )
    st.info("Don't enter names, health details or other personal information. Your question is sent "
            "to Google Gemini, which may use free-tier inputs to improve its services. "
            "Google says it uses free-tier inputs and responses to improve and develop its products, "
            "and human reviewers may read, annotate, and process them.")
    st.caption("[Google Gemini API terms](https://aistudio.google.com/docs/terms#data-use-unpaid). "
               "Browser, server, network and provider retention are outside this app's control.")
    services = prepare_services()
    st.caption("Try a verified example question (selecting one does not submit it):")
    for index, (column, (label, example)) in enumerate(zip(st.columns(len(EXAMPLES)), EXAMPLES)):
        with column:
            st.button(label, key=f"example_{index}", on_click=choose_example, args=(example,))
    question_area = st.container()
    result_area = st.container()
    question = st.session_state.pop("submitted_question", None)
    with result_area:
        show_asked_question()
    if question is not None:
        preserve_question = False
        with result_area:
            if not confirmed:
                st.warning("Confirm the free-tier and permitted-use conditions before asking.")
            elif not question.strip():
                st.warning("Enter a question.")
            else:
                if "rate_attempts" not in st.session_state:
                    st.session_state["rate_attempts"] = []
                preserve_question = submit(question.strip(), services,
                                           st.session_state["rate_attempts"]) is False
        if not preserve_question:
            st.session_state["question_entry"] = ""
    with question_area:
        with st.form("question_form"):
            st.text_input("Question", max_chars=500, key="question_entry")
            st.form_submit_button("Ask", on_click=capture_question)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        log_unexpected(error)
        show_asked_question()
        st.error("The app could not complete the request. No answer is available.")
