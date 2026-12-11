# GTM Intelligence Platform

[![CI](https://github.com/syed-waleed-ahmed/GTM-Intelligence-Platform/actions/workflows/ci.yml/badge.svg)](https://github.com/syed-waleed-ahmed/GTM-Intelligence-Platform/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/syed-waleed-ahmed/GTM-Intelligence-Platform?sort=semver)](https://github.com/syed-waleed-ahmed/GTM-Intelligence-Platform/releases/latest)
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A lightweight go-to-market intelligence pipeline for one company, configured here for **Revolut**. It collects recent news from Google News, classifies each item into GTM themes such as Product, Funding, Partnerships or Regulatory/Risk, and writes a short summary with a GTM recommendation for each theme. It can also post a daily digest to Slack.

## How it works

```
sources.yml ──► fetch_signals.py ──► signals_template.csv ──► GTM_Intel.py ──► out/ ──► slack_digest.py ──► Slack
 (feeds, keywords)   (collect)                                 (classify, summarize)       (optional)
```

1. **Collect.** [`fetch_signals.py`](fetch_signals.py) reads the Google News RSS feeds in [`sources.yml`](sources.yml), keeps items that match the include keywords and none of the exclude keywords, removes duplicates, and writes the 25 most recent to `signals_template.csv`.
2. **Classify.** [`GTM_Intel.py`](GTM_Intel.py) tags each signal with every theme whose keywords appear in it, using the rules in [`category_rules.json`](category_rules.json). Signals that match nothing are tagged `Misc`.
3. **Summarize.** It counts signals per theme and writes `out/summary.md`: the theme breakdown, then for each theme a GTM recommendation and its three most recent signals.
4. **Notify.** [`slack_digest.py`](slack_digest.py) posts the top themes and the latest signals to a Slack webhook.

## Run it

```bash
pip install -r requirements.txt
python fetch_signals.py
python GTM_Intel.py
```

Outputs:

| File | Contents |
| --- | --- |
| `out/signals_classified.csv` | Every signal with its date, source, title, URL, snippet and themes |
| `out/category_counts.csv` | Number of signals per theme |
| `out/summary.md` | The written summary with GTM recommendations |

To send the Slack digest:

```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
python slack_digest.py
```

### Run it every weekday

[`gtm-intel-daily.yml`](gtm-intel-daily.yml) is a GitHub Actions workflow that runs all three steps at 07:00 UTC on weekdays and uploads `out/` as an artifact. To turn it on, move it to `.github/workflows/` and add a repository secret named `SLACK_WEBHOOK_URL`.

## Track a different company

Change the keywords and feed URLs in [`sources.yml`](sources.yml), the theme keywords in [`category_rules.json`](category_rules.json), and the company name and profile in [`icp_profile.json`](icp_profile.json). The summary title and the Slack message header both take the company name from the `company` field of `icp_profile.json`; the header drops a trailing qualifier in parentheses, so `Revolut (Global)` gives `GTM Intel — Revolut (daily)`. The `company` field in `sources.yml` is not read by the scripts. The recommendation text for each theme is in the `hints` dictionary in [`GTM_Intel.py`](GTM_Intel.py).

## Stack

Python · pandas · feedparser · PyYAML · Requests · GitHub Actions · Slack webhooks

## License

Released under the [MIT License](LICENSE).
