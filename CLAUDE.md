# CLAUDE.md

Guidance for AI coding agents working in this repository. The [README](README.md) explains the pipeline and how to
track another company; CI is in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## What this is

A small go-to-market intelligence pipeline, configured for Revolut: it pulls Google News RSS items, tags each with
GTM themes by keyword, writes a summary with a recommendation per theme, and can post a digest to Slack. Three flat
Python scripts (pandas, feedparser, PyYAML, requests), run from the repository root. No package, API or UI.

## Environment

```bash
uv venv --seed --python 3.11 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
```

## Commands

Run from the repository root; every script uses relative paths.

```bash
.venv/Scripts/python fetch_signals.py              # live Google News, overwrites signals_template.csv
.venv/Scripts/python GTM_Intel.py                  # offline: signals_template.csv -> out/
.venv/Scripts/python tests/check_slack_digest.py   # builds the Slack message with requests.post stubbed; needs out/
.venv/Scripts/python -m py_compile GTM_Intel.py fetch_signals.py slack_digest.py tests/check_slack_digest.py
```

`slack_digest.py` posts to a real webhook and needs `SLACK_WEBHOOK_URL`; do not run it unless asked. CI (Ubuntu,
Python 3.11) runs the compile check, imports `fetch_signals` and parses `sources.yml`, deletes `out/` and reruns
`GTM_Intel.py` on the committed `signals_template.csv`, asserts on the outputs, then runs the digest check. It never
fetches the network. There is no linter, formatter or pytest suite; `tests/check_slack_digest.py` is a plain script.

## Architecture in brief

`sources.yml` (feeds, include and exclude keywords) -> `fetch_signals.py` -> `signals_template.csv` ->
`GTM_Intel.py` (rules in `category_rules.json`, company from `icp_profile.json`) -> `out/` (`signals_classified.csv`,
`category_counts.csv`, `summary.md`) -> `slack_digest.py`. The per-theme recommendation text is the `hints`
dictionary inside `GTM_Intel.py`, written for Revolut.

## Gotchas

- `signals_template.csv` and `out/` are committed, and CI regenerates `out/` from the committed CSV. Running
  `fetch_signals.py` replaces the CSV with live news (at most 25 rows total, newest first), so the next
  `GTM_Intel.py` run changes `out/` too. A feed that fails only prints `[warn]`, and the CSV is still overwritten.
- `gtm-intel-daily.yml` sits at the repository root, so GitHub does not run it. It must be moved to
  `.github/workflows/` to take effect (README, "Run it every weekday").
- Classification is case-insensitive substring matching, not word matching, so short keywords in
  `category_rules.json` such as `AI` or `Q1` match inside longer words.
- The summary title and the Slack header both embed the company from `icp_profile.json`, and CI and
  `tests/check_slack_digest.py` assert both strings exactly. Change the format in the scripts and the checks together.
  The `company` field in `sources.yml` is not read by any script.
- Workflows pin every action to a full commit SHA with a `# vX.Y.Z` comment, which Dependabot updates, and check
  out with `persist-credentials: false`. Keep both when adding a step.

## Knowledge graph

`graphify-out/` holds a locally generated graphify knowledge graph of this repository; it is gitignored.

- For architecture questions, read `graphify-out/GRAPH_REPORT.md` (most connected nodes and communities) before
  opening many files. Leave the folder out of searches and edits.
- After changing code, refresh it with `graphify update .` (AST only, no LLM calls).
