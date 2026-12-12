# Pattern Chaser: Improvement Plan

We'll work through this one section at a time. Check items off as they're done.

---

## 1. Setup and hygiene

**Goal:** no secrets in the code, installs that can be repeated, and a README that explains how to run the app.

### 1a. Remove API keys from the code
- [x] Move the Ravelry credentials out of `api.py` and into environment variables (`RAVELRY_USERNAME`, `RAVELRY_PASSWORD`)
- [x] Load them from a local `.env` file with `python-dotenv` (`.env` is already in `.gitignore`)
- [x] Add a `.env.example` that has the variable names but no real values
- [x] Fail with a clear error message if the credentials are missing
- [ ] **Rotate the key on Ravelry.** The current key is in the git history and on GitHub, so deleting it from the code doesn't make it secret again. Make a new read-only key and revoke the old one.
- [ ] (Optional) Remove the old key from git history with `git filter-repo`. Once the key is rotated this mostly doesn't matter.

### 1b. Dependencies
- [x] Add `requirements.txt` with pinned, current versions (Flask 3.x, requests, python-dotenv)
- [x] Delete the broken `venv/` (Python 3.7) and standardize on `.venv/`
- [x] Delete `package.json` / `package-lock.json`. They exist only to install the Heroku CLI, which doesn't belong in the project.
- [x] Delete stale files: `.vscode/settings.json` (it points to an old machine), `__pycache__/`, `.DS_Store`
- [x] Delete the unused templates `preferences.html`, `vote.html`, `results.html`. Only the `*_child.html` versions are rendered.
- [x] Delete `TestingRavelryAPI.Rmd` (an old R notebook for testing the API, not used by the app)

### 1c. README
- [x] Add a "Running locally" section: clone, venv, `pip install -r requirements.txt`, set up `.env`, `flask --app app run`
- [x] Explain how to get a Ravelry API key
- [x] Fix the description: it says users vote on 20 patterns, but the code uses `NUM_VOTES = 5`

### 1d. Small bugs to fix while we're here
- [x] `api.py` makes a live API call when it's imported (the `x = API()...` line at the bottom). Remove it.
- [x] `price_text` is computed in `vote()` but never used
- [x] The vote page shows the raw prefs dictionary for debugging (`<p>{{feels}}</p>`)

---

## 2. Performance

**Why it's slow:** every page makes several network calls to Ravelry, one after another.

| Page | Current API calls |
|---|---|
| Each vote | 1 search (for the page count) + 1 search (random page) + 1 pattern fetch = **3 calls** |
| Results | 2 searches + **50 pattern fetches, one at a time** = **52 calls** |

The results page is the main bottleneck. Planned fixes, most impact first:

- [x] **Batch pattern fetches.** Ravelry has a multi-pattern endpoint (`/patterns.json?ids=1+2+3...`), so the 50 fetches can become 1 call (or a few)
- [x] **Cache search results for voting.** Fetch a pool of candidate IDs once when the user submits preferences, then reuse it for all the votes. The results page deliberately runs its own search so patterns from voting don't show up again in the results. (Currently stored on the shared global `user`; this becomes per-session once that fix lands.)
- [x] **Store the page count.** No longer needed: the search now runs only once per round of voting
- [x] **Reuse one `requests.Session`** (keeps the connection open) across all API calls
- [ ] **Cache pattern details** (an in-memory `functools.lru_cache`, or SQLite later) so we never fetch the same pattern twice
- [ ] (Maybe) Prefetch the next vote pattern in the background while the user looks at the current one
- [x] Measure response times before and after. First vote page ~3.8s → ~2.8s, each later vote ~3.8s → ~0.4s, results ~27s → ~3.7s

**Related correctness problem:** `user = Feelings()` is a single global, so **every visitor shares the same votes**, and the vote counter never resets. (The reset in `preferences()` assigns to a local variable and does nothing.) Fixing this means per-user sessions, using Flask's `session` plus a server-side store, and it fits naturally with the session caching above.

- [ ] Replace the global `user` with per-session state
- [x] Make "Find Patterns!" actually start fresh: submitting the preferences form now resets the votes (fixes a `KeyError: 'votebtn'` crash on a second round)
- [x] Handle fewer than 50 results (`random.sample(..., 50)` crashes right now)
- [x] Never show the same pattern twice during voting
- [ ] Handle searches with fewer matches than `NUM_VOTES` (voting runs out of patterns and crashes)
- [ ] Handle Ravelry API errors and timeouts without crashing

---

## 3. Design

**Goal:** a clean, cohesive look that suits knitting and crochet.

- [ ] Choose a visual direction: color palette, fonts (Montserrat is imported but never applied), overall feel
- [ ] Update Bootstrap (the bundled CSS is old) or replace it with a lighter custom stylesheet
- [ ] Home page: a real landing section that explains how the app works
- [ ] Preferences page: tidier form layout, better controls (e.g. a real knit/crochet toggle)
- [ ] Vote page:
  - [ ] Large pattern photo, with the details neatly arranged around it
  - [ ] Show a progress indicator ("3 of 5")
  - [ ] Clear Love / Skip / Pass buttons with icons
  - [ ] Show notes as cleaned-up, shortened text instead of raw HTML/markdown
  - [ ] Fix the price display (show "Free", or the price with its currency)
- [ ] Results page: a grid of cards, with a short "why we picked this" note for each
- [ ] Make it work on mobile
- [ ] Either fill in the "About" nav link or remove it
- [ ] Use `url_for('static', ...)` instead of relative `../static/` paths

---

## 4. Algorithm

### Current algorithm (for reference)
- Each Love/Hate vote adds +1/−1 to each of the pattern's **attributes**, **categories**, and **yarn weight**
- The score for a candidate pattern is the sum of those counts for the features it has
- All features count equally. `scale_prefs` / `mega_scaling_dict` were the start of a weighting system, but they're never called (and `scale_prefs` also changes `prefs` in place)
- The first form submission doesn't record a vote, so only `NUM_VOTES - 2` votes actually feed into the model

### 4a. Use more features
Fields Ravelry provides that we could add:
- [ ] Pattern type / category hierarchy (e.g. both "Sweater" and its parent "Pullover")
- [ ] Difficulty rating (`difficulty_average`)
- [ ] Popularity / rating (`rating_average`, `favorites_count`, `projects_count`)
- [ ] Yardage (scaled down, or grouped into ranges)
- [ ] Needle/hook sizes
- [ ] Designer
- [ ] Free vs. paid
- [ ] (Stretch) Keywords from notes, or image similarity

### 4b. Improve the model
- [ ] Normalize scores so patterns with many attributes don't get an unfair advantage (e.g. average instead of sum, or TF-IDF-style weighting so very common attributes count less)
- [ ] Learn separate weights for each feature group (attributes vs. categories vs. weight vs. difficulty...)
- [ ] Treat Skip as a neutral or slightly negative vote
- [ ] Choose which patterns to show during voting more cleverly (diverse samples teach the model more than random ones)
- [ ] Add some variety to results so the top 5 aren't near-duplicates
- [ ] Rank a larger candidate pool (feasible once performance is fixed)
- [ ] Rewrite the scoring as a separate, testable module with unit tests

### 4c. Evaluation and A/B testing
A/B testing needs (1) a way to measure whether a recommendation was good and (2) enough users to compare groups. Plan:
- [ ] **Collect feedback on results:** add 👍/👎 (or "save") buttons on the results page, and log clicks through to Ravelry
- [ ] **Log events** (votes, results shown, feedback) to SQLite, with a session ID and algorithm variant on each
- [ ] **Assign variants:** randomly assign each session to algorithm A or B (e.g. different feature weights)
- [ ] **Metrics:** share of results liked, click-through rate, and where in the top 5 the liked results appear
- [ ] **Small dashboard / script** to compare the variants
- [ ] **Offline evaluation** (works with little traffic): hold out some of each user's votes and measure how well each variant predicts them. This lets us tune weights without waiting for live users.

---

## 5. Hosting

**Goal:** a public URL where anyone can use the app, deployed in a way we can repeat.

### 5a. Choose a host
Heroku dropped its free tier in 2022. Options worth considering:

| Host | Free tier | Notes |
|---|---|---|
| **Render** | Yes (sleeps when idle, ~30s to wake up) | Easiest setup; deploys from GitHub on every push; files on disk are wiped on redeploy unless you pay for a disk |
| **Fly.io** | Small allowance / low cost | Runs a Docker container; persistent volumes make SQLite workable |
| **Railway** | Trial credit, then usage-based | Simple GitHub deploys, easy to add Postgres |
| **PythonAnywhere** | Yes (limited outbound internet on free plan) | Built for Flask, but the free plan only allows certain outside sites, so check that `api.ravelry.com` is allowed |

- [ ] Choose a host. Keep in mind whether the A/B logging database (4c) needs to survive redeploys.

### 5b. Make the app production-ready
- [ ] Add `gunicorn` to `requirements.txt` and add a start command (`gunicorn app:app`, as a `Procfile` or in the host's config)
- [ ] Set `SECRET_KEY` (needed for Flask sessions) and the Ravelry credentials as environment variables on the host
- [ ] Make sure debug mode is off in production
- [ ] Choose a home for persistent data (sessions, cache, event logs): SQLite on a persistent volume, or a managed Postgres/Redis
- [ ] Add a basic `/health` endpoint for the host's health checks
- [ ] Respect Ravelry API rate limits and terms of use for a public app (the caching in section 2 helps)

### 5c. Deploy and maintain
- [ ] Set up automatic deploys from the `master` branch on GitHub
- [ ] (Optional) Set up a custom domain
- [ ] Basic monitoring: the host's logs, plus error alerts (e.g. Sentry's free tier)
- [ ] Add a "Deployment" section to the README

**Order:** Section 1 (secrets and dependencies) and the per-user sessions from section 2 must be done before the app goes public. Otherwise all visitors share the same votes, and the app gets slow quickly as traffic grows. Sections 3 and 4 can come after it's live.

---

## Open questions
- Roughly how many users do you expect? (This decides whether live A/B testing is realistic or whether to rely mainly on offline evaluation, and which hosting plan we need.)
- Do you have a design reference or color scheme in mind?
