"""Generated and list-based questions, grouped by topic.

Every module exposes CATEGORY and generate() -> list of
(category, question, answer, [3 wrong answers], explanation).
"""
from . import (adjectives, alphabet, cases, lexicon, literature, nouns, numerals, parts_of_speech,
               postpositions, pronouns, qwords, spelling, syntax, verbs, word_formation)

MODULES = [alphabet, literature, nouns, cases, postpositions, pronouns, qwords, adjectives, numerals,
           verbs, parts_of_speech, syntax, spelling, word_formation, lexicon]


def extra_questions():
    """Return {category: [question tuples]} from every module."""
    out = {}
    for m in MODULES:
        out.setdefault(m.CATEGORY, []).extend(m.generate())
    return out
