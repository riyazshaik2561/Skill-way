# Skill Way voice coach

1. `cd web && npm install && npm run build`
2. `cd ../backend && pip install -r requirements.txt && cp .env.example .env`, then add your API key.
3. `python seed.py` (prints a test token), then `uvicorn main:app`
4. On your computer open `http://localhost:8000/#token=YOUR_TOKEN`.
5. For Android, deploy behind HTTPS, set `HOST` in MainActivity.java, add the permissions,
   and pass the token as the `token` intent extra (for a first test, hardcode it, then remove it).

For PostgreSQL: `pip install "psycopg[binary]"` and set
`DATABASE_URL=postgresql+psycopg://user:pass@host/skillway`.

Before release: replace the seed token with real login and expiring sessions, and rate-limit the signed URL route.
