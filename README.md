# Umrah Travel Agent

A multi-agent Umrah route planner built with **crewAI**, **Streamlit** and **Groq**.
LIVE LINK : https://umrah-planner-gynkrj63yqploavq2nvplt.streamlit.app/
Three agents work one after another:

1. **Route Researcher** suggests route options (flights, airports, Makkah-Madinah transfer)
2. **Itinerary Planner** builds a day-by-day plan
3. **Budget and Visa Advisor** estimates costs and lists required documents

## Files

| File | Purpose |
|---|---|
| `app.py` | The whole app (UI, agents, tasks) |
| `requirements.txt` | Python dependencies |
| `.env` | Local API key (never upload this) |
| `.gitignore` | Keeps `.env` out of GitHub |

## Run locally

1. Put your key in `.env`: `GROQ_API_KEY=your_key`
2. Install and start:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy publicly (Streamlit Community Cloud, free)

1. Create a **public GitHub repository** and upload `app.py`, `requirements.txt`, `README.md` and `.gitignore`. **Do not upload `.env`.**
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, choose your repository, branch `main`, and main file `app.py`.
4. Open **Advanced settings**:
   - Python version: **3.11** or **3.12**
   - Secrets: paste `GROQ_API_KEY = "your_key"`
5. Click **Deploy**. You get a public link like `https://your-app-name.streamlit.app`.

## Notes

- The agents use only the LLM's knowledge (no web search), so prices are approximate.
- Anyone with the link uses your Groq key, so watch your Groq usage limits.
- Visa rules change. Confirm with official sources.
