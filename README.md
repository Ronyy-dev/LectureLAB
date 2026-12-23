# LectureLAB

Streamlit app that turns YouTube lecture links into AI-generated study notes, flashcards, and quizzes.

## Prerequisites

- Python 3.11
- `pip3`
- A Gemini API key

## Install

```bash
pip3 install --user -r requirements.txt
```

## Environment variables

- `GEMINI_API_KEY`

Set this variable in the environment or in a `.env` file.

## Run

```bash
streamlit run app.py --server.enableCORS false --server.enableXsrfProtection false
```

The app listens on port `8501`.

## Project structure

```text
.
├── app.py                 # Streamlit application
├── config.py              # Model, language, level, and response schemas
├── gemini_client.py       # Gemini client and generation functions
├── helpers.py             # YouTube URL, quiz, error, and usage helpers
├── helper.py              # Standalone YouTube ID helper
├── youtubeid.py           # Standalone YouTube ID helper
├── Phase1.py              # Standalone Gemini video-summary script
├── requirements.txt       # Python dependencies
├── .env                   # Local environment variables
├── .gitignore             # Git ignore rules
├── .devcontainer/
│   └── devcontainer.json  # Python 3.11 dev container configuration
└── .vscode/
    └── settings.json      # VS Code settings
```