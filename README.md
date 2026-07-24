# Web Search Chatbot

A chatbot that searches the live web for each question, then answers using an LLM — with source links. Runs entirely on free tiers.

**Stack:** Streamlit (UI) · Groq (LLM, free) · Tavily (web search, free)

## 1. Get two free API keys (no credit card needed)

- **Groq**: go to https://console.groq.com/keys, sign up, click "Create API Key"
- **Tavily**: go to https://app.tavily.com, sign up, copy the API key from your dashboard (free tier = 1,000 searches/month)

## 2. Add your keys to a .env file

Copy the example file and fill in your real keys:

```bash
cp .env.example .env
```

Then edit `.env` so it looks like:

```
GROQ_API_KEY=gsk_your_actual_key
TAVILY_API_KEY=tvly_your_actual_key
```

`.env` is already listed in `.gitignore`, so it won't accidentally get committed or pushed to GitHub.

## 3. Install and run locally

```bash
# create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt

# run the app
streamlit run app.py
```

Your browser will open at `http://localhost:8501`. The sidebar will show "API keys loaded from .env" if everything is set up correctly.

## 4. Deploy it for free (so you can use it from your phone, share it, etc.)

1. Push this folder to a GitHub repo (public or private).
2. Go to https://share.streamlit.io, sign in with GitHub, click "New app", and point it at your repo's `app.py`.
3. In the app's **Settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "your-groq-key"
   TAVILY_API_KEY = "your-tavily-key"
   ```
4. Deploy. You'll get a free public URL like `yourapp.streamlit.app`.

## How it works

1. Your question goes to Tavily, which returns a handful of relevant, cleaned-up web results (not just raw links).
2. Those results are stuffed into a prompt as numbered context.
3. Groq's LLM (Llama 3.3 70B by default) reads the context and writes an answer, citing sources like `[1]`, `[2]`.
4. The sources are shown below the answer so you can verify anything.

## Staying within free limits

- **Groq free tier**: ~30 requests/minute, ~14,400/day — plenty for personal use.
- **Tavily free tier**: 1,000 searches/month — each question uses 1 search credit.
- If you outgrow these, switch the model dropdown to a lighter model, or reduce "Search results to use" in the sidebar to use fewer tokens per answer.

## Customizing

- **Change the model**: edit the `model` selectbox options in `app.py` — see https://console.groq.com/docs/models for the current list.
- **Change how many sources are used**: adjust the slider default in `app.py`.
- **Swap search providers**: if you'd rather not sign up for Tavily, `duckduckgo-search` works with no API key at all (unofficial, occasionally rate-limited) — ask if you'd like that version instead.
