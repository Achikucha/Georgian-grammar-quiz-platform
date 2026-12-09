import os
import random
import secrets

from flask import Flask, redirect, render_template, request, session, url_for

from questions import BY_ID, QUESTIONS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

QUIZ_LENGTH = 10


def new_quiz():
    """Pick 10 random questions and shuffle each question's answer options."""
    picked = random.sample(QUESTIONS, QUIZ_LENGTH)
    quiz = []
    for q in picked:
        options = [q["answer"]] + q["wrong"]
        random.shuffle(options)
        quiz.append({"id": q["id"], "options": options})
    return quiz


@app.route("/")
def index():
    return render_template("index.html", total=len(QUESTIONS), length=QUIZ_LENGTH)


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        # starting a fresh quiz
        session["quiz"] = new_quiz()
        return redirect(url_for("quiz"))

    stored = session.get("quiz")
    if not stored:
        return redirect(url_for("index"))
    items = [
        {**BY_ID[s["id"]], "options": s["options"], "number": n}
        for n, s in enumerate(stored, 1)
    ]
    return render_template("quiz.html", items=items, length=QUIZ_LENGTH)


@app.route("/result", methods=["POST"])
def result():
    stored = session.get("quiz")
    if not stored:
        return redirect(url_for("index"))
    review, score = [], 0
    for n, s in enumerate(stored, 1):
        q = BY_ID[s["id"]]
        chosen = request.form.get(f"q{n}")
        correct = chosen == q["answer"]
        score += correct
        review.append({**q, "number": n, "chosen": chosen, "correct": correct})
    pct = round(score / len(stored) * 100)
    if score == len(stored):
        message = "Perfect! გაუმარჯოს! 🎉"
    elif pct >= 70:
        message = "Great job! კარგია! 👏"
    elif pct >= 40:
        message = "Good effort – review the explanations below. 💪"
    else:
        message = "Keep practising – you'll improve quickly! 📚"
    return render_template("result.html", review=review, score=score,
                           total=len(stored), pct=pct, message=message)


if __name__ == "__main__":
    app.run(debug=True)
