import os
import random
import secrets

from flask import Flask, redirect, render_template, request, session, url_for

from questions import BY_ID, CATEGORIES, QUESTIONS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

LENGTHS = (10, 20, 30)
DEFAULT_LENGTH = LENGTHS[0]
OPTION_LETTERS = "აბგდ"


def pool_for(category):
    return [q for q in QUESTIONS if not category or q["category"] == category]


def new_quiz(category, length):
    """Pick random questions and a random option order for each.

    Only ids and option-order indices go into the session cookie (index 0 is
    the correct answer), which keeps the cookie small even for long quizzes.
    """
    pool = pool_for(category)
    picked = random.sample(pool, min(length, len(pool)))
    return [{"id": q["id"], "order": random.sample(range(4), 4)} for q in picked]


def options_of(q, order):
    choices = [q["answer"], *q["wrong"]]
    return [choices[i] for i in order]


def load_quiz():
    """Return the stored quiz, or None if missing or stale (e.g. questions changed)."""
    stored = session.get("quiz")
    if not stored or any(s.get("id") not in BY_ID for s in stored):
        return None
    return stored


@app.context_processor
def inject_globals():
    return {"letters": OPTION_LETTERS}


@app.route("/")
def index():
    counts = {c: len(pool_for(c)) for c in CATEGORIES}
    settings = session.get("settings", {})
    return render_template(
        "index.html", total=len(QUESTIONS), categories=counts, lengths=LENGTHS,
        selected_category=settings.get("category", ""),
        selected_length=settings.get("length", DEFAULT_LENGTH),
    )


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        # Start a fresh quiz. The home page sends settings; "new questions"
        # buttons elsewhere reuse the last settings.
        settings = session.get("settings", {})
        category = request.form.get("category", settings.get("category", ""))
        if category not in CATEGORIES:
            category = ""
        try:
            length = int(request.form.get("length", settings.get("length", DEFAULT_LENGTH)))
        except ValueError:
            length = DEFAULT_LENGTH
        if length not in LENGTHS:
            length = DEFAULT_LENGTH
        session["settings"] = {"category": category, "length": length}
        session["quiz"] = new_quiz(category, length)
        return redirect(url_for("quiz"))

    stored = load_quiz()
    if not stored:
        return redirect(url_for("index"))
    items = [
        {**BY_ID[s["id"]], "options": options_of(BY_ID[s["id"]], s["order"]), "number": n}
        for n, s in enumerate(stored, 1)
    ]
    category = session.get("settings", {}).get("category", "")
    return render_template("quiz.html", items=items, length=len(items), category=category)


@app.route("/result", methods=["POST"])
def result():
    stored = load_quiz()
    if not stored:
        return redirect(url_for("index"))

    review, score, skipped = [], 0, 0
    by_cat = {}
    for n, s in enumerate(stored, 1):
        q = BY_ID[s["id"]]
        options = options_of(q, s["order"])
        correct_pos = s["order"].index(0)
        raw = request.form.get(f"q{n}", "")
        chosen = int(raw) if raw.isdigit() and int(raw) < len(options) else None
        correct = chosen == correct_pos
        score += correct
        skipped += chosen is None
        stats = by_cat.setdefault(q["category"], [0, 0])
        stats[0] += correct
        stats[1] += 1
        review.append({**q, "number": n, "options": options, "chosen": chosen,
                       "correct_pos": correct_pos, "correct": correct})

    total = len(stored)
    pct = round(score / total * 100)
    if score == total:
        message = "შესანიშნავია! ყველა პასუხი სწორია! 🎉"
    elif pct >= 70:
        message = "ძალიან კარგი შედეგია! 👏"
    elif pct >= 40:
        message = "კარგი მცდელობაა – გადახედეთ ქვემოთ მოცემულ განმარტებებს. 💪"
    else:
        message = "განაგრძეთ ვარჯიში – მალე გაუმჯობესდებით! 📚"

    breakdown = [
        {"name": c, "right": by_cat[c][0], "total": by_cat[c][1],
         "pct": round(by_cat[c][0] / by_cat[c][1] * 100)}
        for c in CATEGORIES if c in by_cat
    ]
    return render_template(
        "result.html", review=review, score=score, total=total, pct=pct,
        wrong=total - score - skipped, skipped=skipped, message=message,
        breakdown=breakdown,
    )


if __name__ == "__main__":
    app.run(debug=True)
