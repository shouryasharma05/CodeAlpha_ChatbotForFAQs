# Cold-Chain & Packaging FAQ Chatbot

A lightweight FAQ retrieval chatbot for cold-chain and thermal packaging questions (gel packs, conditioning, void fill, data loggers, temperature excursions, and pack reuse). It preprocesses questions with `nltk`, ranks matches using TF-IDF and cosine similarity via `scikit-learn`, and serves an interactive chat UI with `streamlit`.

## Project Structure

- `faq_store.py` — Domain FAQ pairs and text normalization (`clean_text`) with `nltk` lemmatization and custom stopword filtering.
- `matcher.py` — TF-IDF vectorizer (`TfidfVectorizer` with unigrams and bigrams), cosine similarity scoring, and confidence threshold fallback handling.
- `app.py` — Streamlit chat interface with quick-prompt buttons, chat history, and match confidence metadata.
- `requirements.txt` — Python dependencies (`nltk`, `scikit-learn`, `streamlit`).
- `.gitignore` — Excludes `.venv/`, `__pycache__/`, and editor/OS artifacts.

## Setup & Run

1. **Create and activate a virtual environment (Windows PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
