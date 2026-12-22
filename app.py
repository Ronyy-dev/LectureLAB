import streamlit as st

from config import LANGUAGES, LEVELS
from gemini_client import get_client, extract_notes, make_flashcards, make_quiz
from helpers import youtube_id, validate_quiz, grade_quiz, friendly_error, summarize_log
# ---------- session state ----------
STATE_DEFAULTS = {
    "link": None,
    "notes": None,
    "cards": None,
    "card_pos": 0,
    "flipped": False,
    "quiz": None,
    "quiz_problems": [],
    "quiz_submitted": False,
    "log": [],
}


def init_state():
    for key, value in STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, list) else value


def reset_state():
    for key, value in STATE_DEFAULTS.items():
        st.session_state[key] = value.copy() if isinstance(value, list) else value
    for key in list(st.session_state.keys()):
        if key.startswith("q_"):
            del st.session_state[key]
    st.rerun()


# ---------- first screen: paste a link ----------
def show_input_screen(client, level, language):
    st.title("LectureLab 🎓")
    url = st.text_input("YouTube link")

    if st.button("Build Study Kit"):
        if client is None:
            st.error("API key missing. Add GEMINI_API_KEY to your .env file.")
            st.stop()

        video_id = youtube_id(url)
        if video_id is None:
            st.error("That doesn't look like a YouTube video link.")
            st.stop()

        st.session_state.link = "https://www.youtube.com/watch?v=" + video_id

        try:
            with st.spinner("Watching the lecture..."):
                st.session_state.notes = extract_notes(
                    client, st.session_state.link, level, language, st.session_state.log
                )
            st.rerun()
        except Exception as error:
            st.session_state.link = None
            st.error(friendly_error(error))
            st.stop()

         #Flash Cards 
def flip_card():
    st.session_state.flipped= not st.session_state.flipped


def next_card():
    st.session_state.card_pos += 1
    st.session_state.flipped = False


def show_flashcards_tab(client, count, language):
    # Before any cards exist: show the Generate button
    if st.session_state.cards is None:
        if st.button("Generate flashcards"):
            try:
                with st.spinner("Making flashcards..."):
                    st.session_state.cards = make_flashcards(
                        client, st.session_state.notes, count, language, st.session_state.log
                    )
            except Exception as error:
                st.error(friendly_error(error))
                return
            st.rerun()
        return

    # Cards exist: show the current one
    cards = st.session_state.cards
    index = st.session_state.card_pos % len(cards)
    card = cards[index]

    side = "ANSWER" if st.session_state.flipped else "QUESTION"
    st.caption(f"Card {index + 1} of {len(cards)} · {side}")

    with st.container(border=True):
        if st.session_state.flipped:
            st.subheader(card["back"])
        else:
            st.subheader(card["front"])

    col1, col2 = st.columns(2)
    col1.button("Flip", on_click=flip_card)
    col2.button("Next", on_click=next_card)


# ---------- quiz tab ----------

def show_quiz_tab(client, count, language):
    if st.session_state.quiz is None:
        if st.button("Generate quiz"):
            try:
                with st.spinner("Creating quiz..."):
                    raw_questions = make_quiz(
                        client,
                        st.session_state.notes,
                        count,
                        language,
                        st.session_state.log
                    )

                good_questions, problems = validate_quiz(raw_questions)

                st.session_state.quiz = good_questions
                st.session_state.quiz_problems = problems
                st.rerun()

            except Exception as error:
                st.error(friendly_error(error))
                return

        return

    if st.session_state.quiz_problems:
        st.warning(
            f"{len(st.session_state.quiz_problems)} question(s) "
            "were dropped because they were invalid."
        )

    questions = st.session_state.quiz

    if not questions:
        st.info("No valid questions were generated. Please try again.")
        return

    # Display questions and save selections immediately.
    # IMPORTANT: Radio buttons are outside the form.
    for i, q in enumerate(questions):
        st.markdown(f"**Q{i + 1}. {q['question']}**")

        st.radio(
            f"Q{i + 1}",
            options=q["options"],
            index=None,
            key=f"q_{i}",
            label_visibility="collapsed",
            disabled=st.session_state.quiz_submitted
        )

    # Submit answers
    if st.button(
        "Submit answers",
        disabled=st.session_state.quiz_submitted
    ):
        st.session_state.quiz_submitted = True
        st.rerun()

    # Calculate and display results
    if st.session_state.quiz_submitted:

        answers = [
            st.session_state.get(f"q_{i}")
            for i in range(len(questions))
        ]

        score, results = grade_quiz(questions, answers)

        total = len(questions)
        percentage = round((score / total) * 100) if total else 0

        st.metric(
            "Score",
            f"{score} / {total} · {percentage}%"
        )

        for i, (q, res) in enumerate(
            zip(questions, results), start=1
        ):
            if res["is_correct"]:
                st.success(
                    f"Q{i}: Correct — {res['correct']}\n\n"
                    f"{q['explanation']}"
                )
            else:
                chosen = (
                    res["chosen"]
                    if res["chosen"] is not None
                    else "Skipped"
                )

                st.error(
                    f"Q{i}: Wrong (You chose: {chosen}) — "
                    f"Correct answer: {res['correct']}\n\n"
                    f"{q['explanation']}"
                )

        # Retake quiz
        if st.button("Retake quiz"):
            st.session_state.quiz_submitted = False

            for i in range(len(questions)):
                st.session_state.pop(f"q_{i}", None)

            st.rerun()



# ---------- usage tab ----------
def show_usage_tab():
    log = st.session_state.log
    if not log:
        st.info("No AI calls yet.")
        return

    total_calls, total_tokens, total_seconds = summarize_log(log)

    col1, col2, col3 = st.columns(3)
    col1.metric("API calls", total_calls)
    col2.metric("Total tokens", total_tokens)
    col3.metric("Total time (s)", total_seconds)

    rows = []
    for entry in log:
        cost = entry["input_tokens"] * 0.001 + entry["output_tokens"] * 0.002
        rows.append({**entry, "estimated_cost": round(cost, 2)})

    st.dataframe(rows, use_container_width=True)

# ---------- notes panel ----------
def show_notes_panel(notes):
    st.header(notes["title"])
    with st.container(height=420, border=True):
        st.subheader("Overview")
        st.write(notes["summary"])

        chapters = notes.get("chapters", [])
        if chapters:
            st.subheader("Notes & Important Points")
            for chapter in chapters:
                st.markdown(f"**{chapter['start']} — {chapter['heading']}**")
                for point in chapter.get("key_points", []):
                    st.markdown(f"- {point}")

        key_terms = notes.get("key_terms", [])
        if key_terms:
            st.subheader("Key Terms")
            for item in key_terms:
                st.markdown(f"- **{item['term']}**: {item['definition']}")


# ---------- main code ----------
st.set_page_config(page_title="LectureLab", page_icon="🎓", layout="wide")

init_state()
client = get_client()

with st.sidebar:
    language = st.selectbox("Language", LANGUAGES)
    level = st.selectbox("Level", LEVELS)
    flashcard_count = st.slider("Number of flashcards", 5, 20, 10)
    quiz_count = st.slider("Number of quiz questions", 3, 15, 5)
    if st.button("New video"):
        reset_state()

if st.session_state.notes is None:
    show_input_screen(client, level, language)
else:
    left, right = st.columns(2)
    with left:
        st.video(st.session_state.link)
    with right:
        show_notes_panel(st.session_state.notes)

    tab_cards, tab_quiz, tab_usage = st.tabs(["Flashcards", "Quiz", "Usage"])
    with tab_cards:
      show_flashcards_tab(client, flashcard_count, language)
    with tab_quiz:
        show_quiz_tab(client, quiz_count, language)
    with tab_usage:
        show_usage_tab()