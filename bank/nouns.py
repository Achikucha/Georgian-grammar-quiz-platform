"""არსებითი სახელი – plurals, ვინ/რა classes and stem types."""
from .common import rng, wrong_from
from .nouns_data import NOUNS, STEM_CONS, STEM_TYPES

CATEGORY = "არსებითი სახელი"

EXTRA_WHO = ["მძღოლი", "მეზობელი", "ბებია", "ბაბუა", "პოეტი", "მხატვარი", "სტუდენტი", "ჯარისკაცი",
             "მწერალი", "მეგობარი"]
EXTRA_WHAT = ["ფრინველი", "თევზი", "დათვი", "მგელი", "ლომი", "ფუტკარი", "მანქანა", "ყვავილი",
              "ღრუბელი", "ქვა", "კატა"]


def _plural_distractors(noun):
    nom, pl = noun["nom"], noun["plural"]
    root = pl[:-3]  # strip -ები
    return [nom + "ები", root + "იები", root + "ებები", root + "ეები", nom[:-1] + "ები",
            noun["bad"].get("plural")]


def generate():
    r = rng(CATEGORY)
    out = []
    for noun in NOUNS:
        if not noun["plural"]:
            continue
        ans = noun["plural"]
        note = ""
        if noun["bad"].get("plural"):
            note = f" „{noun['nom']}“ კუმშვადი ფუძისაა: მრავლობითში ფუძის ხმოვანი იკარგება."
        elif noun["nom"][-1] == "ა":
            note = " ფუძის ბოლოკიდური „ა“ -ებ სუფიქსის წინ იკვეცება."
        out.append((CATEGORY, f"როგორია სიტყვა „{noun['nom']}“ მრავლობით რიცხვში?", ans,
                    wrong_from(r, ans, _plural_distractors(noun)),
                    f"მრავლობითის ნიშანია -ებ: {noun['nom']} → {ans}.{note}"))

    who_words = [(n["nom"], n["who"]) for n in NOUNS] + [(w, "ვინ") for w in EXTRA_WHO] + \
                [(w, "რა") for w in EXTRA_WHAT]
    seen = set()
    for word, who in who_words:
        if word in seen:
            continue
        seen.add(word)
        ans = who + "?"
        other = "რა?" if who == "ვინ" else "ვინ?"
        out.append((CATEGORY, f"რომელ კითხვას პასუხობს არსებითი სახელი „{word}“?", ans,
                    [other, "როგორი?", "რამდენი?"],
                    "„ვინ?“ კითხვას ადამიანის აღმნიშვნელი სახელები პასუხობს, „რა?“ კითხვას კი – "
                    "ყველა დანარჩენი, ცხოველების ჩათვლით."))

    for noun in NOUNS:
        ans = noun["stem"]
        if noun["stem"] == STEM_CONS:
            why = f"სიტყვის „{noun['nom']}“ ფუძეა „{noun['nom'][:-1]}“; ბოლოკიდური „ი“ სახელობითი ბრუნვის ნიშანია."
        else:
            why = f"„{noun['nom']}“ ხმოვანზე ბოლოვდება და სახელობითში „-ი“ ნიშანს არ იღებს."
        out.append((CATEGORY, f"რომელ ჯგუფს მიეკუთვნება სახელი „{noun['nom']}“ ფუძის მიხედვით?", ans,
                    [t for t in STEM_TYPES if t != ans], why))
    return out
