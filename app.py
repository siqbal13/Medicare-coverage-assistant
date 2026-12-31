"""Local Streamlit interface for the CMS snapshot evidence selector."""

import html
from pathlib import Path
import re
import sys
import sysconfig
import threading
import traceback

import streamlit as st
from streamlit.components import v1 as components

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
TAGLINE = "Find the passage in Medicare's coverage manual, with its source."
# Non-breaking hyphens keep the date on one line in narrow windows.
STATUS_LINE = "Not medical or coverage advice · Manual snapshot 2026\u201112\u201123"
PRIVACY_NOTE = ("Don't enter personal or health information. Questions are sent to Google Gemini, "
                "which may use them and have people review them.")
CONFIRM_LABEL = "I'm using this as a developer and accept the usage terms"
USAGE_TERMS = (
    "Not medical or coverage advice. Do not use this to determine an individual's coverage.",
    "CMS manual snapshot retrieved 2026-12-23. Sections shown are not marked retired; "
    "their current status is unverified.",
    "Local professional/developer prototype only, not consumer use or clinical practice. "
    "Do not make this available to minors or to users in the EEA, UK, or Switzerland "
    "using unpaid Gemini services.",
    "By ticking the box you confirm:",
    "I am the local operator and confirm this is professional/developer use, "
    "the Google project is on the free tier with no billing account, and the applicable "
    "Google terms and regional and age restrictions are met.",
    "Don't enter names, health details or other personal information. Your question is sent "
    "to Google Gemini, which may use free-tier inputs to improve its services. "
    "Google says it uses free-tier inputs and responses to improve and develop its products, "
    "and human reviewers may read, annotate, and process them.",
    "[Google Gemini API terms](https://aistudio.google.com/docs/terms#data-use-unpaid). "
    "Browser, server, network and provider retention are outside this app's control.",
)
# Figures from reports/chunking-comparison-review.md (section-aware strategy).
TEST_CARDS = "".join(
    ['<div class="test-cards">']
    + [f"<div><strong>{number}</strong><span>{label}</span></div>" for number, label in (
        ("20/20", "Required Facts Found"),
        ("10/10", "Correct Refusals"),
        ("~1 s", "Median Model Response"),
    )]
    + ["</div>"]
)
TEST_SCOPE = ("Checked against the full selected sections, including text under Show more, "
              "not only the first passage shown.")
TEST_NOTE = ("Small self-reviewed test, run before the latest gate change; "
             "not a measure of general accuracy.")
TEST_CONTEXT = ("Scoring was AI-assisted and self-reviewed. Response time covers the Gemini call "
                "only, not search or display.")
REFERENCE_LABEL = "Reviewed reference passage, not a live answer."
REFERENCE_SCOPE = ("The reviewed quote is shown with its surrounding sentences and lists, "
                   "word for word from the manual snapshot.")
REFERENCE_REFUSAL = "The documents don't answer this, so the app should say I don't know."
BULLET = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])(?:\s+|$)")
MARKER_ONLY = re.compile(r"^(?:[•◦▪‣●○‧\-–]|(?:\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+)[.)])$")
TEXT_FENCE = re.compile(r"(?ms)^```(?:text|json)\n(.*?)\n```(?=\n|$)")
NO_ANSWER = ("I don't know. I couldn't find an answer to this in the Medicare "
             "coverage manual sections I searched.")
DAILY_LIMIT_MESSAGE = "The daily question limit has been reached. Please try again later."
PROCESSING_MESSAGE = "Another question is still being processed. Please try again in a moment."
PARTIAL_LIST_MESSAGE = ("This excerpt stops partway through a list. Open “Show more” below or "
                        "the PDF page to read the rest.")
THINKING_BAR = ('<div class="thinking" role="status"><span>Thinking!</span>'
                '<div class="thinking-track" aria-hidden="true"><div></div></div></div>')
STARTUP_BAR = THINKING_BAR.replace('class="thinking"', 'class="thinking thinking-startup"')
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


@st.cache_resource(show_spinner=False)
def shared_services():
    return {"limiter": web_support.RequestLimiter(), "retriever": None,
            "retriever_lock": threading.Lock(), "setup_lock": threading.Lock(),
            "input_digest": None}


def prepare_services(loading):
    services = shared_services()
    try:
        # Shown before any waiting, including for another tab's setup.
        if services["retriever"] is None:
            loading.html(STARTUP_BAR)
        with services["setup_lock"]:
            context = embedding_cache.input_context()
            if services["retriever"] is None or services["input_digest"] != context[0]:
                if services["retriever"] is not None:
                    loading.html(STARTUP_BAR)
                with services["retriever_lock"]:
                    retriever = answers.LocalRetriever(chunk_strategy="section_aware",
                                                       cache_context=context)
                    if embedding_cache.input_context()[0] != context[0]:
                        raise ValueError("Retrieval inputs changed during initialization")
                    services["retriever"] = retriever
                    services["input_digest"] = context[0]
    finally:
        loading.empty()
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


@st.fragment  # Picking a question reruns only this part, so a live answer stays on screen.
def show_reference(retriever):
    """Show one reviewed test question. Never calls the model or the request limiter."""
    try:
        questions = web_support.reference_questions()
        number = st.selectbox("Test question", list(questions), key="reference_question",
                              format_func=lambda n: f"{n}. {questions[n]['question']}",
                              index=None, placeholder="Pick a question")
        if number is None:
            return
        entry = questions[number]
        st.markdown(plain_markdown(entry["question"]))
        if not entry["spans"]:
            st.info(REFERENCE_REFUSAL)
            return
        passages, sections = web_support.reference_passage(entry, retriever)
        st.caption(REFERENCE_LABEL)
        st.caption(REFERENCE_SCOPE)
        for passage in passages:
            heading = f"NCD {passage['section_id']} — {passage['title']}"
            st.markdown(f"**{plain_markdown(heading)}**")
            for page in passage["pages"]:
                st.markdown(f"Part {passage['part']}, [PDF page {page['pdf_page']}]({page['url']})")
                st.markdown(plain_markdown(format_passage(page["text"])))
        show_warnings({"sections": sections}, retriever)
    except Exception as error:
        log_unexpected(error)
        st.error("The reference passage could not be checked, so it is not shown.")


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


def submit(question, services, session_attempts, thinking):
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
            # A question headed for a limit message gets no loading bar.
            if not services["limiter"].would_refuse(session_attempts):
                thinking.html(THINKING_BAR)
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
            if passage["partial_list"]:
                st.warning(PARTIAL_LIST_MESSAGE)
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
    except services["limiter"].LimitReached as error:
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
    # One line, so line breaks cannot slip past the individual-coverage check.
    question = " ".join(st.session_state.get("question_entry", "").splitlines())
    st.session_state["submitted_question"] = question
    if question.strip():
        st.session_state["asked_question"] = question.strip()


def show_asked_question():
    asked = st.session_state.get("asked_question")
    if asked:
        st.text(f"You asked: {asked}")


def choose_example(question):
    st.session_state["question_entry"] = question


def mark_selected_example():
    """Highlight the button whose question is in the box, without changing any widget."""
    current = st.session_state.get("question_entry")
    for index, (_, example) in enumerate(EXAMPLES):
        if current == example:
            button = f".st-key-example_{index} button"
            st.html(f"<style>{button} {{ background: #F7CFD8 !important; border-color: #222222; }}"
                    f'{button}::before {{ content: "✓"; margin-right: 0.35rem; }}</style>')


# Make Enter behave exactly like clicking Ask. Streamlit's own keyboard submit can leave an
# old typed question behind, which is then sent after an example is chosen.
ENTER_SUBMITS = """<script>
const page = window.parent;
if (page.askOnEnter) page.document.removeEventListener("keydown", page.askOnEnter, true);
page.askOnEnter = (event) => {
    const box = event.target;
    if (event.key !== "Enter" || event.isComposing
            || !box.matches('[data-testid="stTextArea"] textarea')) return;
    event.preventDefault();
    event.stopPropagation();
    if (event.repeat) return;
    const ask = box.closest('[data-testid="stForm"]')
        .querySelector('[data-testid="stFormSubmitButton"] button');
    box.blur();
    page.setTimeout(() => { ask.click(); box.focus(); }, 0);
};
page.document.addEventListener("keydown", page.askOnEnter, true);
// Browsers without "field-sizing" need the question box grown by script.
if (!page.CSS.supports("field-sizing", "content")) {
    setInterval(() => {
        const box = page.document.querySelector('[data-testid="stTextArea"] textarea');
        if (!box) return;
        box.rows = 1;
        box.style.setProperty("height", "auto", "important");
        box.style.setProperty("height", box.scrollHeight + "px", "important");
    }, 250);
}
</script>"""


def main():
    st.set_page_config(page_title="Medicare Coverage Policy Assistant", layout="centered")
    st.html(APP_DIR / "style.css")
    st.title("Medicare Coverage Policy Assistant", anchor=False)
    st.markdown(TAGLINE)
    with st.container(key="status"):
        st.caption(STATUS_LINE)
    loading = st.empty()
    services = prepare_services(loading)
    question_area = st.container()
    with st.container(key="examples"):
        st.caption("Try a verified example question (selecting one does not submit it):")
        for index, (label, example) in enumerate(EXAMPLES):
            st.button(label, key=f"example_{index}", on_click=choose_example, args=(example,))
    result_area = st.container()
    question = st.session_state.pop("submitted_question", None)
    # The checkbox is drawn with the form below; its value is already in session state.
    confirmed = st.session_state.get("confirmed", False)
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
                thinking = st.empty()
                try:
                    preserve_question = submit(question.strip(), services,
                                               st.session_state["rate_attempts"], thinking) is False
                finally:
                    thinking.empty()
        if not preserve_question:
            st.session_state["question_entry"] = ""
    with question_area:
        with st.form("question_form"):
            st.text_area("Question", max_chars=500, height=68, key="question_entry")
            st.caption(PRIVACY_NOTE)
            st.checkbox(CONFIRM_LABEL, key="confirmed")
            st.form_submit_button("Ask", on_click=capture_question)
            with st.expander("Usage terms and privacy"):
                for notice in USAGE_TERMS:
                    st.caption(notice)
    with st.container(key="tested"):
        st.subheader("How It Was Tested", anchor=False)
        st.markdown("30 Questions Self Reviewed")
        st.html(TEST_CARDS)
        st.caption(TEST_SCOPE)
        st.caption(TEST_NOTE)
        st.caption(TEST_CONTEXT)
        with st.expander("See the 30 test questions"):
            show_reference(services["retriever"])
    components.html(ENTER_SUBMITS, height=0)
    mark_selected_example()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        log_unexpected(error)
        show_asked_question()
        st.error("The app could not complete the request. No answer is available.")
