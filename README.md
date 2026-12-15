# Georgian Grammar Quiz

Flask app that serves a random Georgian grammar quiz (UI and questions fully in Georgian).
Pick a topic and a length (10 / 20 / 30) on the home page; results show a per-topic breakdown.

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python app.py     # http://127.0.0.1:5000

Hand-written questions live in `questions.py`; the rest come from `bank/` (one module per topic):
rule-based drills built from checked tables (declensions, conjugations, numerals…) plus curated lists
(authors, synonyms/antonyms, spelling). Each topic is capped at 100 questions (`PER_CATEGORY`).
Add questions in either place as (category, question, correct answer, 3 wrong answers, explanation).
All text must be in Georgian script — the app refuses to start if a question contains
Latin/Cyrillic letters, duplicate options, the wrong number of options, or duplicates another question.
