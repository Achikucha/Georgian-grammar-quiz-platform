"""Netlify build step.

Writes dist/ (the static files Netlify publishes) and build/quiz-data.json (the
questions and templates bundled into netlify/functions/quiz.mts).
Importing questions.py also validates every question, so a bad one fails the build.
"""
import json
import shutil
from pathlib import Path

from questions import CATEGORIES, QUESTIONS

ROOT = Path(__file__).resolve().parent


def main():
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(ROOT / "static", dist / "static")

    data = {
        "categories": CATEGORIES,
        "questions": QUESTIONS,
        "templates": {p.name: p.read_text(encoding="utf-8")
                      for p in sorted((ROOT / "templates").glob("*.html"))},
    }
    out = ROOT / "build" / "quiz-data.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"Exported {len(QUESTIONS)} questions in {len(CATEGORIES)} topics")


if __name__ == "__main__":
    main()
