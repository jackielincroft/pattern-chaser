# pattern-chaser
ML Knit and Crochet Pattern Recommender using Ravelry API

Personal project created with @hannahfriedman during quarantine, summer 2020.  Inspired by Stitch Fix and similar style prediction algorithms, we designed a web application that allows users to vote on a handful of random patterns fitting their specified qualifications, then predicts patterns that we think they'll enjoy.

This application was built using Python and Flask, and utilizes the Ravelry API for knit and crochet patterns.

## Running locally

You'll need Python 3 and a Ravelry API key.

1. **Get a Ravelry API key.** Log in to Ravelry, go to https://www.ravelry.com/pro/developer, and create a "Basic Auth" app with read-only access. This gives you a username and password for the API.

2. **Clone the repo and set up a virtual environment:**
   ```bash
   git clone https://github.com/jackielincroft/pattern-chaser.git
   cd pattern-chaser
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Add your API key.** Copy the example file and fill in your username and password:
   ```bash
   cp .env.example .env
   ```
   The `.env` file is ignored by git, so your key stays private.

4. **Run the app:**
   ```bash
   flask --app app run --debug
   ```
   Then open http://127.0.0.1:5000 in your browser.
