# AI Daily: a news agent that runs itself

Every morning (07:17 Dubai time, with a backup run at 11:17) it reads 7 AI news feeds,
explains each new story as What / How / Why, and publishes a simple web page.
Your computer can be off.

## What it connects to
| Connection | Purpose | Needed? |
|---|---|---|
| RSS feeds (OpenAI, Google DeepMind, Google AI, Hugging Face, TechCrunch, MIT Technology Review, The Verge) | News | Built in, no sign-up |
| Gemini API key (free tier) | Writes What / How / Why | Recommended. Without it you see excerpts |
| GitHub Actions + Pages | Daily run and web hosting | Free for a public repository |

## Setup (about 10 minutes)
1. On github.com create a new **public** repository with a `main` branch.
2. Upload the contents of this folder (**Add file > Upload files**).
   The `.github` folder is hidden on many computers. If it did not upload, use
   **Add file > Create new file**, name it `.github/workflows/daily.yml`, and paste the contents.
3. Get a key at https://aistudio.google.com/apikey
4. Repository **Settings > Secrets and variables > Actions > New repository secret**:
   name `GEMINI_API_KEY`, value = your key. Never put the key in a file.
5. **Settings > Pages > Source: GitHub Actions**.
6. **Actions > Daily AI news > Run workflow**. When it turns green, the page link is shown on the run.

## Check the first run
Open the `python agent.py` step. Each source prints `ok`, `empty` or `failed`.
If one keeps failing, fix or remove its line in `FEEDS` in `agent.py`.

## Accuracy
- Links, titles and dates come from the feeds, never from the AI.
- The AI is told to use only the article text, and any field with a number not found in it is dropped.
- This reduces errors but cannot remove them. Open the source before relying on a claim.

## Good to know
- It runs on a daily schedule, not continuously. GitHub can start scheduled runs late.
- The page warns you if it is more than 36 hours old.
- Free API limits and model names change. To switch model, add a repository *variable* `GEMINI_MODEL`.
- The starting `docs/news.json` was researched by hand on 30 Nov 2026; stories age out after 14 days.
