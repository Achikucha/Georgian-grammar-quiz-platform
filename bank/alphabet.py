"""ანბანი და ფონეტიკა – alphabet order, letter positions, syllable and letter counts."""
from .common import VOWELS, near_numbers, rng, wrong_from
from .numerals import ordinal, ordinal_abbr

CATEGORY = "ანბანი და ფონეტიკა"
ALPHABET = "აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ"
assert len(ALPHABET) == 33 and len(set(ALPHABET)) == 33

# Words without adjacent vowels, so syllables == vowels with no debate.
SYLLABLE_WORDS = ["დედა", "მამა", "სახლი", "ქალაქი", "მაგიდა", "ფანჯარა", "ტელეფონი", "ავტობუსი",
                  "გაზაფხული", "ზამთარი", "შემოდგომა", "უნივერსიტეტი", "მთა", "ძმა", "თბილისი",
                  "ბათუმი", "მეგობარი", "ხელმძღვანელი", "ბრწყინვალე", "მწვრთნელი", "ცისარტყელა",
                  "თვითმფრინავი", "კალათბურთი", "ყვავილი", "პეპელა", "ტელევიზორი", "რესტორანი",
                  "მატარებელი", "ჩიტი", "ფეხბურთი"]
LETTER_WORDS = ["სახლი", "მეგობარი", "ქართველი", "ბავშვი", "ზღვა", "მზესუმზირა", "წყალი", "ცხენი",
                "მთვარე", "ყვავილი", "სკოლა", "დედამიწა", "ვარსკვლავი", "ხორბალი", "ღრუბელი"]
CONSONANT_WORDS = ["მწვრთნელი", "ბრწყინვალე", "სკოლა", "ხელმძღვანელი", "მთვარე", "ვარსკვლავი",
                   "ფრთხილად", "მკვლევარი", "თბილისი", "ღვინო", "პრწყინავს", "ზღვა"]
POSITIONS = [2, 5, 8, 11, 13, 16, 19, 21, 23, 25, 27, 29, 30, 31, 32]


def _seq(i, before=2, after=3):
    return ", ".join(ALPHABET[max(0, i - before):i + after])


def generate():
    r = rng(CATEGORY)
    out = []
    for i in range(0, 32, 2):
        a, ans = ALPHABET[i], ALPHABET[i + 1]
        cands = [ALPHABET[j] for j in (i + 2, i + 3, i - 1, i - 2, i + 4) if 0 <= j < 33]
        out.append((CATEGORY, f"რომელი ასო მოსდევს ანბანში „{a}“-ს?", ans, wrong_from(r, ans, cands),
                    f"ანბანის რიგი: …{_seq(i)}…"))
    for i in range(1, 33, 2):
        a, ans = ALPHABET[i], ALPHABET[i - 1]
        cands = [ALPHABET[j] for j in (i - 2, i - 3, i + 1, i + 2, i - 4, i + 3) if 0 <= j < 33]
        out.append((CATEGORY, f"რომელი ასო უსწრებს ანბანში „{a}“-ს?", ans, wrong_from(r, ans, cands),
                    f"ანბანის რიგი: …{_seq(i, 3, 2)}…"))
    for pos in POSITIONS:
        a = ALPHABET[pos - 1]
        ans = ordinal_abbr(pos)
        cands = [ordinal_abbr(p) for p in (pos - 1, pos + 1, pos - 2, pos + 2) if 1 <= p <= 33]
        out.append((CATEGORY, f"რომელ ადგილზეა ასო „{a}“ ანბანში?", ans, wrong_from(r, ans, cands),
                    f"„{a}“ ქართული ანბანის {ordinal(pos)} ასოა."))
    for w in SYLLABLE_WORDS:
        assert not any(x in VOWELS and y in VOWELS for x, y in zip(w, w[1:])), w
        vowels = [ch for ch in w if ch in VOWELS]
        n = len(vowels)
        out.append((CATEGORY, f"რამდენი მარცვალია სიტყვაში „{w}“?", str(n), near_numbers(r, n),
                    f"ქართულში მარცვლების რაოდენობა ხმოვნების რაოდენობას ემთხვევა: „{w}“ "
                    f"სიტყვაში {n} ხმოვანია ({', '.join(vowels)})."))
    for w in LETTER_WORDS:
        n = len(w)
        out.append((CATEGORY, f"რამდენი ასოა სიტყვაში „{w}“?", str(n), near_numbers(r, n),
                    f"{'-'.join(w)} – სულ {n} ასო."))
    for w in CONSONANT_WORDS:
        cons = [ch for ch in w if ch not in VOWELS]
        n = len(cons)
        out.append((CATEGORY, f"რამდენი თანხმოვანია სიტყვაში „{w}“?", str(n), near_numbers(r, n),
                    f"თანხმოვნებია: {', '.join(cons)} – სულ {n}."))
    return out
