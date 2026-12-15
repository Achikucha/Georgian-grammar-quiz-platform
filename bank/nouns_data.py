"""Hand-checked noun paradigms shared by the noun, case and postposition generators.

Each noun: nom, erg, dat, gen, ins, adv, voc (or None), plural (or None),
who ("ვინ"/"რა"), stem type, and the *wrong* un-syncopated/un-truncated forms
that make good distractors.
"""

STEM_CONS = "თანხმოვანფუძიანი"
STEM_A = "ხმოვანფუძიანი (ფუძე „ა“-ზე ბოლოვდება)"
STEM_E = "ხმოვანფუძიანი (ფუძე „ე“-ზე ბოლოვდება)"
STEM_O = "ხმოვანფუძიანი (ფუძე „ო“-ზე ბოლოვდება)"
STEM_TYPES = [STEM_CONS, STEM_A, STEM_E, STEM_O]


def _noun(nom, who, stem, erg, dat, gen, ins, adv, voc, plural, bad):
    return {"nom": nom, "who": who, "stem": stem, "erg": erg, "dat": dat, "gen": gen, "ins": ins,
            "adv": adv, "voc": voc, "plural": plural, "bad": bad}


def cons(nom, who, voc=False, short=None):
    """Consonant stem: კაცი → კაც-. `short` is the syncopated stem (მეგობარი → მეგობრ-)."""
    s = nom[:-1]
    k = short or s
    bad = {}
    if short:
        bad = {"gen": s + "ის", "ins": s + "ით", "adv": s + "ად", "plural": s + "ები"}
    return _noun(nom, who, STEM_CONS, s + "მა", s + "ს", k + "ის", k + "ით", k + "ად",
                 s + "ო" if voc else None, k + "ები", bad)


def a_stem(nom, who, voc=None, short=None):
    """ა-stem (truncating): მაგიდა → მაგიდის. `short` for syncopating ones (ფანჯარა → ფანჯრ-)."""
    s = nom[:-1]
    k = short or s
    bad = {"gen": nom + "ის", "ins": nom + "ით"}
    if short:
        bad.update({"gen": s + "ის", "ins": s + "ით", "adv": s + "ად", "plural": s + "ები"})
    adv = k + "ად" if short else nom + "დ"
    return _noun(nom, who, STEM_A, nom + "მ", nom + "ს", k + "ის", k + "ით", adv, voc, k + "ები", bad)


def e_stem(nom, who, plural=True):
    s = nom[:-1]
    return _noun(nom, who, STEM_E, nom + "მ", nom + "ს", s + "ის", s + "ით", nom + "დ", None,
                 nom + "ები" if plural else None, {"gen": nom + "ის", "ins": nom + "ით"})


def o_stem(nom, who):
    return _noun(nom, who, STEM_O, nom + "მ", nom + "ს", nom + "ს", nom + "თი", nom + "დ", None,
                 nom + "ები", {"gen": nom + "ის", "ins": nom + "ით"})


NOUNS = [
    cons("კაცი", "ვინ", voc=True), cons("ქალი", "ვინ", voc=True), cons("ბავშვი", "ვინ", voc=True),
    cons("ბიჭი", "ვინ", voc=True), cons("ექიმი", "ვინ", voc=True),
    cons("ძაღლი", "რა"), cons("ცხენი", "რა"), cons("სახლი", "რა"), cons("წიგნი", "რა"),
    cons("ქალაქი", "რა"), cons("ვაშლი", "რა"), cons("ოთახი", "რა"), cons("თვალი", "რა"),
    cons("მეგობარი", "ვინ", voc=True, short="მეგობრ"),
    cons("მასწავლებელი", "ვინ", voc=True, short="მასწავლებლ"),
    cons("სტუმარი", "ვინ", voc=True, short="სტუმრ"),
    cons("წყალი", "რა", short="წყლ"), cons("კალამი", "რა", short="კალმ"),
    cons("კედელი", "რა", short="კედლ"), cons("ამბავი", "რა", short="ამბ"),
    cons("ნიგოზი", "რა", short="ნიგვზ"), cons("ქათამი", "რა", short="ქათმ"),
    a_stem("ფანჯარა", "რა", short="ფანჯრ"), a_stem("ქვეყანა", "რა", short="ქვეყნ"),
    a_stem("ძმა", "ვინ", voc="ძმაო"), a_stem("დედა", "ვინ"), a_stem("კატა", "რა"),
    a_stem("მაგიდა", "რა"), a_stem("მთა", "რა"), a_stem("ზღვა", "რა"), a_stem("სკოლა", "რა"),
    a_stem("სიტყვა", "რა"), a_stem("ენა", "რა"),
    e_stem("ხე", "რა"), e_stem("ტყე", "რა"), e_stem("მეფე", "ვინ"), e_stem("მდინარე", "რა"),
    e_stem("მოსწავლე", "ვინ"), e_stem("მზე", "რა", plural=False),
    o_stem("რადიო", "რა"), o_stem("გოგო", "ვინ"), o_stem("მეტრო", "რა"),
]
BY_NOM = {n["nom"]: n for n in NOUNS}

CASES = ["erg", "dat", "gen", "ins", "adv", "voc"]
CASE_ADJ = {"erg": "მოთხრობით", "dat": "მიცემით", "gen": "ნათესაობით", "ins": "მოქმედებით",
            "adv": "ვითარებით", "voc": "წოდებით"}
