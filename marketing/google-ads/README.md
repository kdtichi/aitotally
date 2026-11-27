# Google Ads: search campaign files

Import-ready files for Google Ads Editor. **Everything is set to Paused.** Do not enable anything until Google has confirmed in writing that this account may advertise.

| File | What it holds |
|---|---|
| `campaigns.csv` | Three Search campaigns: Phase 0 (no company names, $10/day), Phase 1 and Phase 2 ($15/day each). US only, English, Google Search only, Maximize clicks with a $1.50 max CPC cap |
| `keywords.csv` | Phase 0: 12 non-brand keywords (finding numbers, spotting fakes, companies with no phone line). Phases 1–2: 7 phrase/exact keywords per company, landing on that company's page |
| `ads.csv` | One responsive search ad per ad group; the independence headline and description are pinned so every impression shows them |
| `negative_keywords.csv` | Campaign-level negative phrases (jobs, login/hacked, lawsuits, quotes, unrelated meanings) |
| `sitelinks.csv`, `callouts.csv` | Campaign assets. No call assets, ever |

Regenerate after editing the lists or the site data:

```bash
python3 marketing/google-ads/make_campaign.py
```

The script refuses ad copy containing "call", "official", "helpline", "hotline", "support line" or "dial", checks headline/description lengths, and stops if a company has no published phone number or no longer exists in `data/brands.json`.

## Import

Google Ads Editor → **Account → Import → From file**, one file at a time in this order: campaigns, keywords, ads, negative keywords, sitelinks, callouts. Check Editor's column mapping on the first import (Editor names columns slightly differently between versions), then **Post**. Everything arrives paused.

## Launch order

Phase 0 first. Move to the next phase only after two weeks with zero policy issues.

## Rules that must not be broken

- Never put a company name in ad text next to "call", "number", "helpline" or "support". No dynamic keyword insertion.
- No call assets, call-only ads, location assets or lead forms.
- Keep the two pinned positions: "Independent Directory" (headline 1) and the "not affiliated" description (description 1).
- Phrase and exact match only. No broad match.
- Never advertise social networks, email providers, money apps, banks, tech support, streaming, rideshare or Amazon.
- Any disapproval or policy warning: pause the campaign and stop. Don't edit and resubmit repeatedly.
