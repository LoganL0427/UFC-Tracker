# UFC Fighter Summarizer

Search for a UFC fighter by name and get a profile with their record, wins by method, weight class, physical stats, and upcoming fight details when available. Recent searches are stored in the browser, and repeat searches keep the more complete profile.

The React frontend sends the fighter name to a Flask API. A LangChain agent researches the fighter using Tavily search and a scraper that extracts text from pages with Beautiful Soup. A second model call uses a Pydantic schema to format the results for the fighter card. The data comes from web sources, so results can be incomplete or out of date.

## Run locally

You’ll need Python 3.12, Node.js 22.12+ with npm, and API keys for OpenAI and Tavily. Run the commands below from the repository root, using a separate terminal for each server.

Create a `.env` file in the repository root with your own keys:

```dotenv
OPENAI_API_KEY=your_openai_key
TAVILY_API_KEY=your_tavily_key
```

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python ufc.py
```

Flask listens on port `3000`.

### Frontend

```bash
cd ufc-react-app
npm ci
npm run dev -- --port 5173 --strictPort
```

Open [http://localhost:5173](http://localhost:5173) and search for a fighter. The frontend expects Flask on port `3000`, and Flask allows requests from the frontend on port `5173`.
