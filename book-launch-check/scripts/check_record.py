#!/usr/bin/env python3
"""Pre-upload check for a self-published book's listing record.

Usage: python3 check_record.py listing-record.json

Reads the record (see record-template.json), runs every check that can be read from it, and prints a
report. Exit code 0 means every automatic check passed; the manual gate in SKILL.md still applies.
Standard library only. It never opens the network and never changes the record.
"""
import json
import re
import sys

PRINT = ("paperback", "hardcover")
FORMATS = ("ebook",) + PRINT
# The formatting KDP's description box accepts.
ALLOWED_TAGS = {"b", "strong", "i", "em", "u", "br", "p", "ul", "ol", "li", "h4", "h5", "h6"}
# Words that claim something. Each needs proof you could show Amazon, or it comes out.
CLAIM_WORDS = ["bestselling", "best-selling", "best seller", "bestseller", "#1", "number one", "award-winning",
               "guaranteed", "doctor recommended", "clinically proven"]
# KDP's metadata guidelines keep these out of descriptions and keywords.
PROMO_WORDS = ["free", "on sale", "discount", "limited time", "kindle unlimited", "new release", "available now"]
DISCLOSURE = ("none", "assisted", "generated")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")
URL = re.compile(r"(https?://|www\.|\b[\w.-]+\.(com|net|org|io|co)\b)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.\w+")

results = []


def as_dict(rec, key):
    """rec[key] as an object; anything else is reported once and treated as empty."""
    value = rec.get(key)
    if value is None:
        return {}
    if not isinstance(value, dict):
        add("fail", key, f'"{key}" must be an object, as in record-template.json.')
        return {}
    return value


def as_list(rec, key):
    value = rec.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        add("fail", key, f'"{key}" must be a list, as in record-template.json.')
        return []
    return value


def number(value):
    """A real number, not true/false."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def promo_hits(text):
    """Promo words in a phrase. "free" counts only as an offer, not in "gluten free" or "sugar-free"."""
    hits = [w for w in words_in(text, PROMO_WORDS) if w != "free"]
    if re.search(r"(^|[.!?:;,(]\s*)free\b|\bfree\s+(e-?book|book|kindle|download|pdf|copy|gift|bonus|today|now)\b|\bfor free\b",
                 text.strip().lower()):
        hits.insert(0, "free")
    return hits


def add(status, label, detail):
    results.append((status, label, detail))


def isbn13_ok(raw):
    digits = re.sub(r"[\s-]", "", str(raw or ""))
    if not re.fullmatch(r"97[89]\d{10}", digits):
        return False
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits[:12]))
    return (10 - total % 10) % 10 == int(digits[12])


def words_in(text, words):
    low = text.lower()
    return [w for w in words if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]


def check_basics(rec, formats):
    for field in ("title", "author"):
        value = str(rec.get(field) or "").strip()
        add("pass" if value else "fail", field.capitalize(), value or "Missing.")
    if not formats:
        add("fail", "Formats", 'List the editions you are launching: "ebook", "paperback", "hardcover".')
    unknown = [f for f in as_list(rec, "formats") if f not in FORMATS]
    if unknown:
        add("fail", "Formats", "Unknown format(s): " + ", ".join(map(str, unknown)))
    if not str(rec.get("imprint") or "").strip():
        add("warn", "Imprint", "No imprint name. With your own ISBNs it must match the ISBN's registered publisher.")
    if rec.get("series") and not rec.get("seriesNumber"):
        add("warn", "Series", "Series named but no number: readers can't tell the reading order.")


def check_isbns(rec, formats):
    isbns = as_dict(rec, "isbns")
    seen = {}
    for fmt in formats:
        isbn = isbns.get(fmt)
        if not isbn:
            if fmt in PRINT:
                add("warn", f"ISBN ({fmt})", "None recorded. Fine if you are taking the retailer's free ISBN; "
                                               "that edition then can't be printed elsewhere under it.")
            continue
        if not isbn13_ok(isbn):
            add("fail", f"ISBN ({fmt})", f"{isbn} is not a valid ISBN-13 (check digit or length).")
        elif re.sub(r"\D", "", str(isbn)) in seen:
            add("fail", f"ISBN ({fmt})", f"Same ISBN as the {seen[re.sub(r'\D', '', str(isbn))]}. Each format needs its own.")
        else:
            add("pass", f"ISBN ({fmt})", str(isbn))
        seen.setdefault(re.sub(r"\D", "", str(isbn)), fmt)


def check_description(rec):
    html = str(rec.get("descriptionHtml") or "")
    if not html.strip():
        add("fail", "Description", "Missing. Write it before any retailer form is opened.")
        return
    text = re.sub(r"<[^>]+>", " ", html)
    count = len(text.split())
    add("pass" if len(html) <= 4000 else "fail", "Description size", f"{len(html)} of 4,000 characters, tags included.")
    add("pass" if 150 <= count <= 600 else "warn", "Description length",
        f"{count} words." + ("" if 150 <= count <= 600 else " Most strong listings run 150 to 600."))
    bad = sorted({t.lower() for t in re.findall(r"</?\s*([a-zA-Z][a-zA-Z0-9]*)(?=[\s/>])", html)} - ALLOWED_TAGS)
    add("fail" if bad else "pass", "Description formatting",
        ("Tags KDP won't accept: " + ", ".join(bad)) if bad else "Only tags KDP accepts.")
    add("fail" if URL.search(text) or EMAIL.search(text) else "pass", "Description links",
        "Contains a web or email address: remove it." if URL.search(text) or EMAIL.search(text) else "No links.")
    add("fail" if EMOJI.search(html) else "pass", "Description emoji",
        "Contains emoji or symbols: remove them." if EMOJI.search(html) else "None.")
    claims = words_in(text, CLAIM_WORDS)
    add("warn" if claims else "pass", "Description claims",
        ("Says " + ", ".join(claims) + ". Keep each only if you can prove it.") if claims else "No claim words.")
    promo = promo_hits(text)
    add("warn" if promo else "pass", "Description promo wording",
        ("Says " + ", ".join(promo) + ". Check KDP's metadata guidelines: price, availability and "
         "time-sensitive wording can get a listing rejected.") if promo else "None.")


def check_keywords(rec):
    kws = [str(k).strip() for k in as_list(rec, "keywords") if str(k).strip()]
    add("pass" if len(kws) == 7 else "fail" if len(kws) > 7 or not kws else "warn", "Keywords",
        f"{len(kws)} of 7 slots used." + (" KDP has 7 boxes." if len(kws) > 7 else ""))
    for kw in kws:
        if len(kw) > 50:
            add("fail", "Keyword length", f'"{kw}" is over 50 characters.')
        hits = promo_hits(kw) + words_in(kw, CLAIM_WORDS)
        if hits:
            add("fail", "Keyword wording", f'"{kw}" uses {", ".join(hits)}, which KDP does not allow in keywords.')
    if len({k.lower() for k in kws}) < len(kws):
        add("warn", "Keyword repeats", "The same phrase appears twice: a wasted slot.")


def check_categories(rec, formats):
    cats = as_dict(rec, "categories")
    groups = (["ebook"] if "ebook" in formats else []) + (["print"] if any(f in PRINT for f in formats) else [])
    for group in groups:
        chosen = cats.get(group)
        n = len([c for c in chosen if str(c).strip()]) if isinstance(chosen, list) else 0
        add("pass" if n == 3 else "fail" if n > 3 or n == 0 else "warn", f"Categories ({group})", f"{n} of 3 chosen.")


def check_prices(rec, formats):
    prices = as_dict(rec, "pricesUsd")
    costs = as_dict(rec, "printCostUsd")
    rates = as_dict(rec, "royaltyRate")
    for fmt in formats:
        price = prices.get(fmt)
        if not number(price) or price <= 0:
            add("fail", f"Price ({fmt})", "No US price recorded.")
            continue
        if fmt == "ebook":
            ok = 2.99 <= price <= 9.99
            add("pass" if ok else "warn", "Price (ebook)",
                f"${price:.2f}." + ("" if ok else " Outside $2.99 to $9.99, KDP pays 35% instead of 70%."))
            continue
        cost, rate = costs.get(fmt), rates.get(fmt)
        if not number(cost) or not number(rate):
            add("warn", f"Royalty ({fmt})", "Add printCostUsd and royaltyRate from KDP's pricing page, so the royalty can be "
                                             "checked. KDP pays a lower rate on low-priced print books, so read the rate there.")
            continue
        if not 0 < rate <= 1 or cost < 0:
            add("fail", f"Royalty ({fmt})", "royaltyRate is a fraction such as 0.6 for 60%, and printCostUsd can't be negative.")
            continue
        royalty = rate * price - cost
        status = "fail" if royalty <= 0 else "warn" if royalty < 2 else "pass"
        add(status, f"Royalty ({fmt})", f"${price:.2f} x {rate:.0%} - ${cost:.2f} printing = ${royalty:.2f} a copy."
            + (" You would lose money or earn nothing." if royalty <= 0 else " Thin: under $2 a copy." if royalty < 2 else ""))
    pb, hc = prices.get("paperback"), prices.get("hardcover")
    if number(pb) and number(hc) and hc <= pb:
        add("warn", "Price ladder", "Hardcover is not priced above the paperback.")


def whole(value):
    """A page count as an int (160 or 160.0), else None."""
    return int(value) if number(value) and float(value).is_integer() and value > 0 else None


def check_print_files(rec, formats):
    files = as_dict(rec, "print")
    if not str(rec.get("trimSize") or "").strip() and any(f in PRINT for f in formats):
        add("warn", "Trim size", 'No trim size recorded (for example "6 x 9 in"). The interior and the wrap must both use it.')
    limits = {"paperback": (24, 828), "hardcover": (75, 550)}
    for fmt in [f for f in formats if f in PRINT]:
        info = files.get(fmt) if isinstance(files.get(fmt), dict) else {}
        pages, built = whole(info.get("interiorPages")), whole(info.get("coverBuiltForPages"))
        if pages is None:
            add("fail", f"Page count ({fmt})", "No final interior page count. The cover can't be sized without it.")
            continue
        low, high = limits[fmt]
        add("pass" if low <= pages <= high else "fail", f"Page count ({fmt})",
            f"{pages} pages (KDP {fmt}s take {low} to {high}; check KDP's table for your trim and paper).")
        if built is None:
            add("fail", f"Cover size ({fmt})", "Record the page count the cover wrap was built for.")
        elif built != pages:
            add("fail", f"Cover size ({fmt})", f"The wrap was built for {built} pages but the interior has {pages}. "
                                                "The spine is the wrong width: rebuild the wrap.")
        else:
            add("pass", f"Cover size ({fmt})", f"Wrap built for the final {pages} pages.")
        if fmt == "paperback" and info.get("spineText") is True and pages < 79:
            add("fail", "Spine text", f"KDP allows spine text from 79 pages; this book has {pages}.")


def check_declarations(rec, formats):
    ai = as_dict(rec, "aiDisclosure")
    missing = [k for k in ("text", "images", "translation") if ai.get(k) not in DISCLOSURE]
    add("fail" if missing else "pass", "AI disclosure",
        ("Not answered for: " + ", ".join(missing) + '. Use "none", "assisted" or "generated", truthfully.')
        if missing else "Answered for text, images and translation. KDP asks this on every title.")
    if "ebook" in formats:
        add("pass" if isinstance(rec.get("drm"), bool) else "fail", "DRM",
            "Decided." if isinstance(rec.get("drm"), bool) else "Decide true or false: KDP can't change it after publishing.")
        select = rec.get("kdpSelect")
        if not isinstance(select, bool):
            add("fail", "KDP Select", "Decide true or false before publishing.")
        elif select and not isinstance(rec.get("ebookSoldElsewhere"), bool):
            add("fail", "KDP Select", "Enrolled in Select: set ebookSoldElsewhere to true or false. It is true if the whole "
                                      "ebook is sold or given away anywhere but Amazon (a short sample is fine).")
        elif select and rec.get("ebookSoldElsewhere"):
            add("fail", "KDP Select", "Enrolled in Select, but the ebook is sold or given away elsewhere. Select requires "
                                      "the ebook to be exclusive to Amazon.")
        else:
            add("pass", "KDP Select", "Enrolled, ebook exclusive." if select else "Not enrolled.")
    for quote in as_list(rec, "praiseQuotes"):
        if not isinstance(quote, dict) or not str(quote.get("source") or "").strip():
            add("fail", "Praise quotes", "A quote has no source you can point to. Real, traceable quotes only.")
            break
    else:
        add("pass", "Praise quotes", "None, or each has a source.")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        with open(sys.argv[1], encoding="utf-8-sig") as fh:
            rec = json.load(fh)
    except (OSError, ValueError) as err:
        sys.exit(f"Could not read the record: {err}")
    if not isinstance(rec, dict):
        sys.exit("The record must be a JSON object. Start from record-template.json.")
    formats = [f for f in FORMATS if f in (rec.get("formats") if isinstance(rec.get("formats"), list) else [])]
    check_basics(rec, formats)
    check_isbns(rec, formats)
    check_description(rec)
    check_keywords(rec)
    check_categories(rec, formats)
    check_prices(rec, formats)
    check_print_files(rec, formats)
    check_declarations(rec, formats)

    order = {"fail": 0, "warn": 1, "pass": 2}
    for status, label, detail in sorted(results, key=lambda r: order[r[0]]):
        print(f"[{status.upper():4}] {label}: {detail}")
    fails = sum(1 for r in results if r[0] == "fail")
    warns = sum(1 for r in results if r[0] == "warn")
    print(f"\n{fails} to fix, {warns} to look at, {len(results) - fails - warns} passed.")
    print("AUTOMATIC CHECKS: " + ("PASSED. Now confirm the manual gate." if fails == 0 else "NOT READY. Fix the fails and run again."))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
