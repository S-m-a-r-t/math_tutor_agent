"""Streamlit chat for the math tutor."""

from pathlib import Path

import streamlit as st

from math_tutor import (
    TUTOR_MODES,
    configure_logging,
    load_gemini_key,
    log_failure,
    make_live_tutor,
    new_request_id,
    provider_status,
)


def show_message(role, text):
    with st.chat_message(role):
        if role == "assistant":
            st.markdown(text)
        else:
            st.text(text)


configure_logging()
st.set_page_config(page_title="Math Tutor", page_icon="✏️")
st.html(Path(__file__).with_name("tutor.css"))
st.html("""
<section class="tutor-hero" aria-labelledby="tutor-title">
    <div class="tutor-hero__copy">
        <h1 id="tutor-title">Math Tutor</h1>
        <p>Work through a math problem, get unstuck with a hint, or check your work.</p>
    </div>
    <div class="tutor-hero__graph" aria-hidden="true"></div>
</section>
""")

try:
    api_key = st.secrets.get("GEMINI_API_KEY")
except FileNotFoundError:
    api_key = None
api_key = api_key or load_gemini_key()

if not api_key:
    st.error("Set GEMINI_API_KEY in Streamlit Secrets or in the local .env file.")
    st.stop()

with st.container(key="tutor_controls"):
    mode_column, reset_column = st.columns([3, 1], vertical_alignment="bottom")
    with mode_column:
        mode = st.segmented_control(
            "Tutoring mode", tuple(TUTOR_MODES), default="Explain", required=True
        )
    with reset_column:
        if st.button("New chat", key="new_chat", icon=":material/add:", width="stretch"):
            st.session_state.pop("transcript", None)
            st.session_state.pop("tutor", None)

if "transcript" not in st.session_state:
    st.session_state.transcript = []

for role, text in st.session_state.transcript:
    show_message(role, text)

placeholder = {
    "Explain": "Ask a math question",
    "Hint": "Share the problem or the step where you got stuck",
    "Check my work": "Paste the problem and your working",
}[mode]
question = st.chat_input(placeholder, key="math_question", max_chars=2000)
if question and question.strip():
    question = question.strip()
    show_message("user", question)
    request_id = new_request_id()
    try:
        with st.spinner("Thinking…"):
            if "tutor" not in st.session_state:
                st.session_state.tutor = make_live_tutor(api_key)
            reply = st.session_state.tutor.answer(question, mode=mode, request_id=request_id)
    except Exception as error:
        if "tutor" not in st.session_state:
            log_failure("initialization", request_id, error)
        if provider_status(error) == 503:
            st.error(f"Gemini is temporarily unavailable. Try again in a moment. Reference: {request_id}")
        else:
            st.error(f"The tutor could not respond. Try again. Reference: {request_id}")
    else:
        st.session_state.transcript.extend((("user", question), ("assistant", reply)))
        show_message("assistant", reply)
