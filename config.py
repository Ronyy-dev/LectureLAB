MODEL="gemini-3.5-flash-lite"
LANGUAGES=["English","Hindi","Hinglish"]
LEVELS=["Rookie","Intermediate","Advanced"]
NOTES_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "summary": {
            "type": "string",
            "description": "Clear overview of the lecture in 4 to 6 sentences covering the main takeaways.",
        },
        "chapters": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "start": {"type": "string"},
                    "heading": {"type": "string"},
                    "key_points": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
                "required": ["start", "heading", "key_points"],
            },
        },
        "key_terms": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "term": {"type": "string"},
                    "definition": {"type": "string"},
                },
                "required": ["term", "definition"],
            },
        },
    },
    "required": ["title", "summary", "chapters", "key_terms"],
}

NOTES_PROMPT = """Watch this video and create structured study notes as if you are the class topper.
Include what is shown (slides, diagrams, code, whiteboard) and what is said in the video.
- Write a clear 4 to 6 sentence summary covering the core takeaways.
- Split the video into chapters in time order, with the real start time as MM:SS or HH:MM:SS.
- Write 3 to 6 concise, important bullet key points for each chapter.
- List the key terms with a clear one-line definition for each, including any formulas, differences, or conversions.
Write for a {level} audience in {language}.
Include only what is in the video."""

FLASHCARD_SCHEMA = {
    "type": "object",
    "properties": {
        "cards": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "front": {"type": "string"},
                    "back": {"type": "string"},
                },
                "required": ["front", "back"],
            },
        }
    },
    "required": ["cards"],
}


FLASHCARD_PROMPT="""
You are a class topper making revision flashcards from lecture notes.
Make exactly {count} flashcards in {language}, using only the notes below.
The front of each card is a short question.
The back is a clear answer in 1 to 2 lines.
Cover the most important ideas, key terms and formulas across the whole lecture.
Do not repeat the same idea on two cards.

Notes:
{notes}
"""

QUIZ_SCHEMA = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "options": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "correct_index": {"type": "integer"},
                    "explanation": {"type": "string"},
                },
                "required": ["question", "options", "correct_index", "explanation"],
            },
        }
    },
    "required": ["questions"],
}

QUIZ_PROMPT = """
You are a class topper creating a {count}-question practice quiz in {language} from the lecture notes below.

Rules:
- Each question must have exactly 4 options and only one correct answer.
- correct_index starts at 0 (so it must be 0, 1, 2, or 3).
- Make the wrong options believable, not obviously silly.
- Write a 1 to 2 line explanation for the correct answer.

Notes:
{notes}
"""