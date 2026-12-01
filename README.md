# EduMate AI — independent website starter

This is a separate Next.js website with a FastAPI + Gemini backend, based on the features and choices in your supplied `EDUMATEAI.py`.

## Local setup
### Backend
1. Open terminal in `backend`.
2. `py -m venv .venv` then activate it (`.venv\\Scripts\\activate` on Windows).
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`, then set `GEMINI_API_KEY` privately.
5. `uvicorn main:app --reload --port 8000`

### Frontend
1. Install Node.js LTS.
2. Open terminal in `frontend`.
3. `npm install`
4. Copy `.env.local.example` to `.env.local`.
5. Set `NEXT_PUBLIC_API_URL=http://localhost:8000`
6. `npm run dev`, then open http://localhost:3000.

## Deploy
- Backend: Render Web Service, root directory `backend`, build `pip install -r requirements.txt`, start `uvicorn main:app --host 0.0.0.0 --port $PORT`. Set `GEMINI_API_KEY` and `FRONTEND_ORIGIN` in Render environment.
- Frontend: Vercel project, root directory `frontend`, environment variable `NEXT_PUBLIC_API_URL` set to the Render service URL.
- Custom domain: buy/register a domain separately, then add it in Vercel Project → Settings → Domains and follow the DNS records Vercel provides. Test first on the free Vercel URL.

## Important
- Gemini model IDs are carried over from your supplied `EDUMATEAI.py`; model access depends on your Google API account. If one returns an unsupported-model error, select another enabled model.
- Chat history is stored in this browser's local storage; it is not yet account-synced.
- Voice input uses browser speech recognition and requires microphone permission. Voice output uses browser speech synthesis.
- Image questions work with Gemini online mode.
- Ollama local offline mode is not included in the hosted public website; it can be added for a local-only version.
- Keep `GEMINI_API_KEY` only in Render environment variables, never in frontend code.
