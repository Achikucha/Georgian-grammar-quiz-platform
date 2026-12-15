"""რიცხვითი სახელი – Georgian numerals are built by rule (vigesimal system)."""
from .common import rng, wrong_from

CATEGORY = "რიცხვითი სახელი"

UNITS = {1: "ერთი", 2: "ორი", 3: "სამი", 4: "ოთხი", 5: "ხუთი", 6: "ექვსი", 7: "შვიდი", 8: "რვა",
         9: "ცხრა", 10: "ათი", 11: "თერთმეტი", 12: "თორმეტი", 13: "ცამეტი", 14: "თოთხმეტი",
         15: "თხუთმეტი", 16: "თექვსმეტი", 17: "ჩვიდმეტი", 18: "თვრამეტი", 19: "ცხრამეტი"}
TWENTIES = {1: "ოც", 2: "ორმოც", 3: "სამოც", 4: "ოთხმოც"}
HUNDREDS = {1: "ას", 2: "ორას", 3: "სამას", 4: "ოთხას", 5: "ხუთას", 6: "ექვსას",
            7: "შვიდას", 8: "რვაას", 9: "ცხრაას"}


def cardinal(n):
    if n < 20:
        return UNITS[n]
    if n < 100:
        t, r = divmod(n, 20)
        return TWENTIES[t] + ("ი" if r == 0 else "და" + UNITS[r])
    if n < 1000:
        h, r = divmod(n, 100)
        return HUNDREDS[h] + ("ი" if r == 0 else " " + cardinal(r))
    t, r = divmod(n, 1000)
    head = "ათას" if t == 1 else cardinal(t) + " ათას"
    return head + ("ი" if r == 0 else " " + cardinal(r))


def ordinal(n):
    """Ordinal for 1..100: მეორე, მეოცე, ოცდამეერთე…"""
    if n == 1:
        return "პირველი"
    if n < 20 or (n < 100 and n % 20 == 0) or n == 100:
        return "მე" + cardinal(n)[:-1] + "ე"
    t, r = divmod(n, 20)
    return TWENTIES[t] + "და" + "მე" + UNITS[r][:-1] + "ე"


def ordinal_abbr(n):
    """Standard abbreviation: 1-ლი, მე-2, მე-20, 21-ე."""
    if n == 1:
        return "1-ლი"
    return f"მე-{n}" if ordinal(n).startswith("მე") else f"{n}-ე"


def explain_cardinal(n):
    if n < 20:
        return "ერთიდან ცხრამეტამდე რიცხვებს საკუთარი სახელები აქვს: ერთი, ორი… თერთმეტი, თორმეტი… ცხრამეტი."
    if n < 100:
        t, r = divmod(n, 20)
        if r == 0:
            return f"{n} = {t} × 20 → {cardinal(n)}. ქართული თვლა ოცობითია."
        return f"{n} = {t * 20} + {r} → {TWENTIES[t]}და{UNITS[r]}. ქართული თვლა ოცობითია."
    if n < 1000:
        h, r = divmod(n, 100)
        return f"{n} = {h * 100} + {r}: ასეულს ({HUNDREDS[h]}-) დანარჩენი ცალკე სიტყვით ერთვის – {cardinal(n)}." if r else \
            f"{n} – {cardinal(n)}."
    return f"ათასეულს, ასეულს და დანარჩენს ცალ-ცალკე ვწერთ: {cardinal(n)}."


def _decimal_mistake(n):
    """A typical wrong 'decimal' form such as ხუთმოცდახუთი for 55."""
    if 30 <= n < 100 and n % 10:
        return UNITS[n // 10][:-1] + "მოცდა" + UNITS[n % 10]
    return None


TO_WORDS = [3, 6, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18, 19, 21, 25, 33, 38, 42, 47, 55, 64, 73, 76,
            88, 91, 100, 101, 150, 248, 365, 500, 777, 999, 1000, 2000, 1991, 2026]
TO_DIGITS = [14, 26, 31, 37, 43, 49, 59, 61, 68, 72, 79, 85, 93, 97, 120, 305, 460, 812,
             1300, 1783, 1801, 1918, 2015]
ORDINALS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 21, 22, 28, 30, 40, 45, 60, 77, 99, 100]


def generate():
    r = rng(CATEGORY)
    out = []
    for n in TO_WORDS:
        deltas = (1, -1, 2, -2, 10) if n < 20 else (1, -1, 10, -10, 20, -20, 100)
        cands = [cardinal(n + d) for d in deltas if 0 < n + d < 10000] + [_decimal_mistake(n)]
        ans = cardinal(n)
        out.append((CATEGORY, f"როგორ იწერება სიტყვებით რიცხვი {n}?", ans,
                    wrong_from(r, ans, cands), explain_cardinal(n)))
    for n in TO_DIGITS:
        cands = [str(n + d) for d in (1, -1, 10, -10, 20, -20, 100) if n + d > 0]
        out.append((CATEGORY, f"რომელი რიცხვია „{cardinal(n)}“?", str(n),
                    wrong_from(r, str(n), cands), explain_cardinal(n)))
    for n in ORDINALS:
        ans = ordinal(n)
        cands = [cardinal(n), "მე" + cardinal(n)]
        if n < 100:
            cands.append(ordinal(n + 1))
        if n > 2:
            cands.append(ordinal(n - 1))
        if n > 20 and n % 20:
            t, rest = divmod(n, 20)
            cands += ["მე" + cardinal(n)[:-1] + "ე", TWENTIES[t] + "და" + "მე" + UNITS[rest]]
        out.append((CATEGORY, f"როგორ იწერება სიტყვებით რიგობითი რიცხვითი სახელი „{ordinal_abbr(n)}“?", ans,
                    wrong_from(r, ans, cands),
                    "რიგობითი რიცხვითი სახელი მე-ე აფიქსით იწარმოება (მეორე, მეოცე); "
                    "შედგენილ რიცხვებში მე- მხოლოდ ბოლო ნაწილს ერთვის: ოცდამეერთე. გამონაკლისია „პირველი“."))
    return out
