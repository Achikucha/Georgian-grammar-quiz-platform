"""ბრუნვები – case forms generated from the checked paradigms in nouns_data."""
from .common import rng, wrong_from
from .nouns_data import CASE_ADJ, CASES, NOUNS, STEM_CONS, STEM_O  # noqa: F401

CATEGORY = "ბრუნვები"

RULES = {
    "erg": "მოთხრობითი ბრუნვის ნიშანია -მა თანხმოვანფუძიან სახელებთან და -მ ხმოვანფუძიანებთან.",
    "dat": "მიცემითი ბრუნვის ნიშანია -ს.",
    "gen": "ნათესაობითი ბრუნვის ნიშანია -ის.",
    "ins": "მოქმედებითი ბრუნვის ნიშანია -ით.",
    "adv": "ვითარებითი ბრუნვის ნიშანია -ად თანხმოვანფუძიანებთან და -დ ხმოვანფუძიანებთან.",
    "voc": "წოდებითი ბრუნვის ნიშანია -ო.",
}
O_RULES = {"gen": "-ო ფუძიანი სახელები ფუძეს არ კვეცენ და ნათესაობითში მხოლოდ -ს ერთვით.",
           "ins": "-ო ფუძიანი სახელები ფუძეს არ კვეცენ და მოქმედებითში -თი ერთვით."}


def _note(noun, case):
    if case in ("gen", "ins", "adv") and "adv" in noun["bad"]:  # syncopating stem
        return f" „{noun['nom']}“ კუმშვადი ფუძისაა, ამიტომ ფუძის ხმოვანი აქ იკარგება."
    if case in ("gen", "ins") and noun["stem"] not in (STEM_CONS, STEM_O):
        return " ფუძის ბოლოკიდური ხმოვანი ამ ბრუნვაში იკვეცება."
    return ""


def generate():
    r = rng(CATEGORY)
    out = []
    for noun in NOUNS:
        forms = [noun[c] for c in ["nom", *CASES] if noun.get(c)]
        for case in CASES:
            ans = noun.get(case)
            if not ans:
                continue
            cands = forms + [noun["bad"].get(case)]
            rule = O_RULES[case] if noun["stem"] == STEM_O and case in O_RULES else RULES[case]
            out.append((CATEGORY, f"როგორია სიტყვა „{noun['nom']}“ {CASE_ADJ[case]} ბრუნვაში?", ans,
                        wrong_from(r, ans, cands),
                        f"{rule} {noun['nom']} → {ans}.{_note(noun, case)}"))
    return out
