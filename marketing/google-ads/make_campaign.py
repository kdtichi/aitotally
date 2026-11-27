#!/usr/bin/env python3
"""Generate the Google Ads Editor import files for AI Totally's search campaigns.

Run from the repository root:  python3 marketing/google-ads/make_campaign.py
Writes CSVs next to this script. Landing URLs come from data/brands.json, so a
listing that is removed or renamed fails loudly here instead of in Google Ads.
Nothing here talks to Google: import the CSVs in Google Ads Editor, review,
and keep everything PAUSED until Google has confirmed in writing that the
account may advertise.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = "https://www.aitotally.com"
UTM = "utm_source=google&utm_medium=cpc&utm_campaign={campaign}&utm_content={slug}"

# Phase 1 = low-risk verticals with a real published phone number and no
# account-recovery or tech-support scam pattern. Later phases only after the
# previous phase has run two weeks with zero policy issues.
# Phase 0 = non-brand: no company names in keywords or ads. Lowest trademark
# and "looks affiliated" risk, so it is the first thing to run after approval.
NONBRAND = {
    "Find customer service numbers": ("/", [
        ("customer service phone number directory", "Exact"), ("find customer service number", "Exact"),
        ("how to find a company's customer service number", "Exact"), ("customer service numbers list", "Exact"),
        ("customer service phone number directory", "Phrase"),
    ]),
    "Spot fake support numbers": ("/how-it-works/", [
        ("fake customer service number", "Exact"), ("is this customer service number real", "Exact"),
        ("how to spot a fake customer service number", "Exact"), ("customer service phone scam", "Phrase"),
    ]),
    "Companies with no phone support": ("/research/companies-without-phone-support/", [
        ("companies with no customer service number", "Exact"), ("companies without phone support", "Exact"),
        ("no customer service phone number", "Phrase"),
    ]),
}
NONBRAND_CAMPAIGN = "AIT - P0 - Non-brand"

PHASES = {
    "AIT - P1 - Insurance & Shipping": {
        "geico": "geico", "state-farm": "state farm", "allstate": "allstate", "progressive": "progressive",
        "ups": "ups", "fedex": "fedex", "usps": "usps",
    },
    "AIT - P2 - Airlines & Retail": {
        "delta": "delta", "american-airlines": "american airlines", "united-airlines": "united airlines",
        "southwest": "southwest airlines", "jetblue": "jetblue", "home-depot": "home depot",
        "costco": "costco", "walmart": "walmart", "target": "target",
    },
}
# Deliberately never advertised: social networks, email, money apps, banks,
# tech, streaming, rideshare, Amazon. See the plan for the reasons.

KEYWORD_PATTERNS = [
    ("{b} customer service", "Exact"), ("{b} customer service number", "Exact"),
    ("{b} contact number", "Exact"), ("how to contact {b}", "Exact"),
    ("{b} customer service hours", "Exact"),
    ("{b} customer service", "Phrase"), ("contact {b}", "Phrase"),
]

HEADLINES = [  # (text, pinned position or "")
    ("Independent Directory", "1"),
    ("Not Affiliated With Any Brand", "2"),
    ("Sourced From Company Sites", ""), ("Every Listing Dated & Sourced", ""),
    ("See Published Support Hours", ""), ("Free, No Sign-Up Needed", ""),
    ("Phone, Chat & Hours", ""), ("Help Center Links Included", ""),
    ("Tips Before You Contact", ""), ("Spot Fake Support Numbers", ""),
    ("Clear Answers, No Runaround", ""), ("Updated, Source-Linked Info", ""),
    ("We Never Ask for Your Data", ""), ("Plain-English Help Guides", ""),
    ("Toll-Free Status Shown", ""),
]
DESCRIPTIONS = [
    ("AI Totally is an independent guide, not affiliated with any company listed.", "1"),
    ("See the contact options each company publishes, with the source and date we checked.", ""),
    ("Free and independent. We never ask for passwords, codes or payment details.", ""),
    ("Practical tips, published hours and scam warnings, in plain English.", ""),
]
PATH1, PATH2 = "Contacts", "Verified"

NEGATIVES = """jobs|job|careers|career|hiring|salary|employment|internship|stock|shares|investor|earnings|
login|log in|sign in|password|username|hacked|hack|recover account|account recovery|unlock|
lawsuit|settlement|attorney|lawyer|class action|near me|headquarters|corporate office|ceo|fax|
tracking|track package|track my package|quote|quotes|cheap|discount|coupon|promo code|free|
app download|apk|arena|stadium|mascot|commercial|actor|actress|song|lyrics|jake from state farm|flo|gecko|
progressive lens|progressive lenses|progressive glasses|progressive tax|progressive party|progressive era|
ups battery|ups power|power supply|uninterruptible|ups and downs|stock price|reddit|wiki""".replace("\n", "").split("|")

SITELINKS = [
    ("How We Verify Listings", "Every number is checked against", "the company's own website.", "/how-it-works/"),
    ("Editorial Policy", "Sourcing, dates and corrections", "standards for every listing.", "/editorial-policy/"),
    ("Who Has No Phone Line?", "Our research on big companies", "with no support number.", "/research/companies-without-phone-support/"),
    ("Browse All Companies", "Shopping, airlines, insurance,", "shipping and more.", "/"),
]
CALLOUTS = ["Independent Directory", "Source-Linked Listings", "Free to Use", "No Sign-Up", "Dated Verification"]

CAMPAIGN_SETTINGS = {"Campaign Type": "Search", "Networks": "Google search", "Budget type": "Daily",
                     "Bid Strategy Type": "Maximize clicks", "Maximum CPC bid limit": "1.50",
                     "Languages": "en", "Location": "United States", "Campaign Status": "Paused"}
CAMPAIGN_CODES = {"AIT - P0 - Non-brand": "p0-nonbrand", "AIT - P1 - Insurance & Shipping": "p1-insurance-shipping", "AIT - P2 - Airlines & Retail": "p2-airlines-retail"}
BUDGETS = {"AIT - P0 - Non-brand": "10.00", "AIT - P1 - Insurance & Shipping": "15.00", "AIT - P2 - Airlines & Retail": "15.00"}


def load_brands() -> dict:
    with open(os.path.join(ROOT, "data", "brands.json"), encoding="utf-8") as f:
        return {b["slug"]: b for b in json.load(f)["brands"]}


def check_copy() -> None:
    banned = ("call", "official", "helpline", "hotline", "support line", "dial", "phone us", "speak to")
    for text, _ in HEADLINES + DESCRIPTIONS:
        low = text.lower()
        assert not any(w in low for w in banned if w != "call") and " call" not in f" {low}", text
    for text, _ in HEADLINES:
        assert len(text) <= 30, ("headline too long", text, len(text))
    for text, _ in DESCRIPTIONS:
        assert len(text) <= 90, ("description too long", text, len(text))
    assert len(HEADLINES) == 15 and len(DESCRIPTIONS) == 4


def ad_row(campaign: str, group: str, url: str) -> list:
    ad = [campaign, group, "Responsive search ad"]
    for text, pin in HEADLINES:
        ad += [text, pin]
    for text, pin in DESCRIPTIONS:
        ad += [text, pin]
    return ad + [PATH1, PATH2, url, "Paused"]


def add_assets(campaign: str, neg_rows: list, sl_rows: list, co_rows: list) -> None:
    neg_rows += [[campaign, "", n.strip(), "Negative Phrase"] for n in NEGATIVES if n.strip()]
    sl_rows += [[campaign, t, d1, d2, BASE + path] for t, d1, d2, path in SITELINKS]
    co_rows += [[campaign, c] for c in CALLOUTS]


def add_nonbrand(kw_rows, ad_rows, camp_rows, neg_rows, sl_rows, co_rows) -> None:
    campaign = NONBRAND_CAMPAIGN
    camp_rows.append([campaign, BUDGETS[campaign]] + list(CAMPAIGN_SETTINGS.values()))
    for group, (path, keywords) in NONBRAND.items():
        url = BASE + path + "?" + UTM.format(campaign=CAMPAIGN_CODES[campaign], slug=group.lower().replace(" ", "-"))
        kw_rows += [[campaign, group, k, m, "", url, "Paused"] for k, m in keywords]
        ad_rows.append(ad_row(campaign, group, url))
    add_assets(campaign, neg_rows, sl_rows, co_rows)


def write(name: str, header: list, rows: list) -> None:
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main() -> None:
    check_copy()
    brands = load_brands()
    kw_rows, ad_rows, camp_rows, neg_rows, sl_rows, co_rows = [], [], [], [], [], []
    add_nonbrand(kw_rows, ad_rows, camp_rows, neg_rows, sl_rows, co_rows)
    for campaign, groups in PHASES.items():
        camp_rows.append([campaign, BUDGETS[campaign]] + list(CAMPAIGN_SETTINGS.values()))
        slug_campaign = CAMPAIGN_CODES[campaign]
        for slug, term in groups.items():
            b = brands[slug]  # KeyError here means the listing no longer exists
            assert b.get("phone"), f"{slug} has no published phone number; do not advertise it"
            group = b["name"]
            url = f"{BASE}/brand/{slug}/?" + UTM.format(campaign=slug_campaign, slug=slug)
            for pattern, match in KEYWORD_PATTERNS:
                kw_rows.append([campaign, group, pattern.format(b=term), match, "", url, "Paused"])
            ad = [campaign, group, "Responsive search ad"]
            for text, pin in HEADLINES:
                ad += [text, pin]
            for text, pin in DESCRIPTIONS:
                ad += [text, pin]
            ad += [PATH1, PATH2, url, "Paused"]
            ad_rows.append(ad)
        for neg in NEGATIVES:
            neg = neg.strip()
            if neg:
                neg_rows.append([campaign, "", neg, "Negative Phrase"])
        for text, d1, d2, path in SITELINKS:
            sl_rows.append([campaign, text, d1, d2, BASE + path])
        for c in CALLOUTS:
            co_rows.append([campaign, c])

    write("campaigns.csv", ["Campaign", "Budget"] + list(CAMPAIGN_SETTINGS.keys()), camp_rows)
    write("keywords.csv", ["Campaign", "Ad group", "Keyword", "Criterion Type", "Max CPC", "Final URL", "Status"], kw_rows)
    ad_header = ["Campaign", "Ad group", "Ad type"]
    for i in range(1, 16):
        ad_header += [f"Headline {i}", f"Headline {i} position"]
    for i in range(1, 5):
        ad_header += [f"Description {i}", f"Description {i} position"]
    ad_header += ["Path 1", "Path 2", "Final URL", "Status"]
    write("ads.csv", ad_header, ad_rows)
    write("negative_keywords.csv", ["Campaign", "Ad group", "Keyword", "Criterion Type"], neg_rows)
    write("sitelinks.csv", ["Campaign", "Sitelink text", "Description line 1", "Description line 2", "Final URL"], sl_rows)
    write("callouts.csv", ["Campaign", "Callout text"], co_rows)


if __name__ == "__main__":
    main()
