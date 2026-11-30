# AI Daily

> A self-running AI news agent. Every morning it reads seven AI news feeds,
> explains each new story as **What / How / Why**, and publishes a simple,
> searchable web page — all on GitHub Actions and GitHub Pages. Your computer
> can be off.

## What it does

| | |
|---|---|
| **Collects** | 7 AI news feeds in parallel: OpenAI, Google DeepMind, Google AI, Hugging Face, TechCrunch, MIT Technology Review, and The Verge |
| **Explains** | Each new story as What (what happened), How (how it works / came about), Why (why it matters), using only the source article text |
| **Publishes** | A static, searchable briefing page (`docs/index.html`) via GitHub Pages, updated daily |
| **Runs itself** | On a schedule — 07:17 Dubai time with a backup run at 11:17 — no server, no cron on your machine |

## How it works

1. `agent.py` fetches each RSS/Atom feed concurrently.
2. Stories from the last 48 hours are kept; duplicates across runs are dropped;
   no single source can flood the list (max 4 per source, 18 new per run).
3. If you provide a Gemini API key, a free-tier model writes What / How / Why for
   each story, grounded to the article text — any number not found in the source
   is replaced with "Not stated in the source." Full article pages are fetched
   when the feed teaser is too short.
4. Without a key, stories show the source's own opening words instead ("excerpt"
   mode).
5. Results are written to `docs/news.json`; `docs/index.html` loads it and
   renders a searchable briefing. Stories older than 14 days age out.
6. GitHub Actions commits the updated `news.json` and deploys the `docs/` folder
   to GitHub Pages.

## Project layout

```
ai-news-agent/
├── agent.py            # The news agent (Python standard library only)
├── docs/               # Published site
│   ├── index.html      # Searchable briefing page
│   └── news.json       # Generated briefing data
├── tests/              # unittest suite
│   └── test_agent.py
├── .github/
│   └── workflows/
│       └── daily.yml   # Scheduled run + GitHub Pages deploy
├── LICENSE             # Apache License 2.0
└── README.md
```

## Quick start — GitHub Pages (~10 minutes)

1. On github.com, create a new **public** repository with a `main` branch.
2. Upload the contents of this folder (**Add file > Upload files**).
   The `.github` folder is hidden on many computers. If it did not upload, use
   **Add file > Create new file**, name it `.github/workflows/daily.yml`, and
   paste the contents from this repository.
3. Get a free Gemini API key: https://aistudio.google.com/apikey
4. Repository **Settings > Secrets and variables > Actions > New repository
   secret**: name `GEMINI_API_KEY`, value = your key. Never put the key in a file.
5. Optional: add a repository **variable** `GEMINI_MODEL` to switch models
   (default: `gemini-3.5-flash-lite`).
6. **Settings > Pages > Source: GitHub Actions**.
7. Run **Actions > Daily AI news > Run workflow**. When the run turns green,
   your page link is shown on the deploy step.

## Run locally

Python 3.13+ is recommended. Only the standard library is used — no `pip install`
and no dependencies to manage.

```bash
# Fetch feeds and write docs/news.json once
python agent.py

# Run the test suite
python -m unittest discover -s tests
```

Set `GEMINI_API_KEY` in your shell for AI-written summaries; without it you get
source excerpts.

No Tavily or general web-search API key is required. News is collected from RSS
and Atom feeds, while Gemini is used only to summarize the collected article text.

## Configuration

| Environment / setting | Where it goes | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Actions secret (or shell env var) | Gemini API key for What/How/Why summaries |
| `GEMINI_MODEL` | Actions variable | Model name (default `gemini-3.5-flash-lite`) |
| `GEMINI_INPUT_COST_PER_1M` | Optional Actions variable | Input-token price used to estimate run cost |
| `GEMINI_OUTPUT_COST_PER_1M` | Optional Actions variable | Output-token price used to estimate run cost |
| `TELEGRAM_BOT_TOKEN` | Optional Actions secret | Bot token for a Telegram digest notification |
| `TELEGRAM_CHAT_ID` | Optional Actions secret | Telegram user or channel chat ID |

Constants at the top of `agent.py`: `LOOKBACK_HOURS` (48), `KEEP_DAYS` (14),
`MAX_NEW` (18), `PER_SOURCE` (4), `BATCH` (6).

## Output — `docs/news.json`

```json
{
  "updated": "2026-11-30T03:17:00+00:00",
  "sources": {
    "OpenAI": "ok",
    "Google DeepMind": "ok",
    "The Verge": "failed: HTTPError"
  },
  "items": [
    {
      "title": "Model X launches",
      "url": "https://example.com/x",
      "source": "OpenAI",
      "official": true,
      "published": "2026-11-30T08:00:00+00:00",
      "what": "A new model was announced.",
      "how": "It comes in 5 sizes.",
      "why": "Costs fell 90%.",
      "mode": "ai"
    }
  ]
}
```

- `mode` is `"ai"` when the Gemini model wrote the summary, `"excerpt"` when no
  API key was available.
- `official` marks feeds from the company itself versus third-party coverage.
- `topics` provides local topic filtering for models, robotics, regulation,
  health, research, security, business, and image/video news.
- `gemini_usage` records API call and token counts. When both per-million
  Gemini pricing variables are set, it also includes `estimated_cost_usd`.

For Telegram notifications, create a bot, obtain its token, and set
`TELEGRAM_BOT_TOKEN` plus `TELEGRAM_CHAT_ID` as Actions secrets. The digest is
sent after a successful run.

## Accuracy

- Links, titles, and dates come from the feeds — never from the AI.
- The AI is told to use only the article text, and any field with a number not
  found in it is dropped.
- This reduces errors but cannot remove them. Open the source before relying on
  a claim.
- The page warns you if the briefing is more than 36 hours old.

## Contributing

Pull requests welcome. Run `python -m unittest discover -s tests` before
submitting, and keep `agent.py` dependency-free (standard library only).

## License

Apache License 2.0 — see `LICENSE`.
