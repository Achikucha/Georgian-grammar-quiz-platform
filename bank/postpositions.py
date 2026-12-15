"""თანდებულები – which case each postposition attaches to, and the resulting form."""
from .common import VOWELS, rng, wrong_from
from .nouns_data import NOUNS

CATEGORY = "თანდებულები"

# postposition -> (case it attaches to, case name in instrumental-adjective form)
POSTS = {"ში": ("dat", "მიცემით"), "ზე": ("dat", "მიცემით"), "თან": ("dat", "მიცემით"),
         "თვის": ("gen", "ნათესაობით"), "კენ": ("gen", "ნათესაობით"), "გან": ("gen", "ნათესაობით"),
         "დან": ("ins", "მოქმედებით"), "მდე": ("adv", "ვითარებით")}


def attach(noun, p):
    case = POSTS[p][0]
    base = noun[case]
    if p in ("ში", "ზე"):
        return base[:-1] + p
    if p == "თან":
        return base + p if base[-2] in VOWELS else base[:-1] + p
    if case == "gen":
        return base + p
    if p == "დან":
        return base[:-2] + "იდან" if base.endswith("ით") else base[:-2] + "დან"
    return base[:-2] + "ამდე" if base.endswith("ად") else base[:-1] + "მდე"


def generate():
    r = rng(CATEGORY)
    out = []
    for noun in NOUNS:
        for p, (case, case_name) in POSTS.items():
            if p == "ში" and noun["who"] == "ვინ":   # "in the man" is grammatical but odd
                continue
            ans = attach(noun, p)
            cands = [noun["nom"] + p, noun["gen"] + p, noun["ins"] + p, noun["adv"] + p]
            if p != "თან":
                cands.append(noun["dat"] + p)
            bad = noun["bad"].get(case)
            if bad and case in ("gen", "ins", "adv"):
                cands.append(attach({**noun, case: bad}, p))
            out.append((CATEGORY, f"როგორ დაიწერება სიტყვა „{noun['nom']}“ თანდებულით -{p}?", ans,
                        wrong_from(r, ans, cands),
                        f"თანდებული -{p} {case_name} ბრუნვას ერთვის: {noun[case]} → {ans}."))
    return out
