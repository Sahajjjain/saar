# SAAR — Words to live by

A quiet, multilingual reading and listening experience. Discover a verse, explore its meaning, find something suited to your intention, and keep a private reflection.

## Start here

**No setup:** extract this folder, then open `OPEN-DEMO.html` in a regular desktop browser. This self-contained reading experience includes the full 48-entry starter library, local quote management, recommendations, the listening queue, journal and poster export. It uses the device's available speech voices. Changes stay in that browser; there is no shared server in this mode.

**Full stack (Windows):** install Python 3.11+ and double-click `START-WINDOWS.bat`. It creates a virtual environment, installs the dependencies (internet required on first setup), starts the API and opens the browser. The application is at http://127.0.0.1:8000/ and Swagger at http://127.0.0.1:8000/docs. Keep the terminal running. Stop it with Ctrl+C.

**Full stack (manual):**

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python start.py
```

If the optional Edge-TTS or PostgreSQL dependency fails to install, use `requirements-demo.txt` instead (local SQLite and browser narration only). Python 3.11 or 3.12 is recommended. No Node.js install is required for the bundled interface. A fresh SQLite database is created in `backend/quotes.db` on startup. A database already containing quotes is deliberately not overwritten; back it up before upgrading.

## Product experience

- Discover: cinematic reading room, six atmospheric palettes, attributed verses and editorial interpretations.
- Explore: full-text, author-alias and intention search across Hindi, Sanskrit, Urdu and Latin script; ranked search, category/language filters, newest/likes sort.
- Personalization: explicit language and intention, saved-topic affinity, recent-reading novelty, transparent recommendation reasons.
- Listen: five-verse queue, previous/next, playback speeds, optional automatic continuation, neural audio when the upstream service is available, device speech fallback. Sanskrit uses a Hindi voice as a pronunciation approximation, not a dedicated Sanskrit neural model.
- Journal: local private reflections with mood and quote context, export, deletion. Local browser storage is not encrypted and not shared across devices.
- Saved: personal bookmark collection; shared likes are real counters (starter values are zero).
- Contribute: create, edit and delete library entries; optional editor-key authorization. Content is not AI-generated on demand.
- Share: native share/clipboard/text fallback, direct quote links in server mode and downloadable 1080×1080 posters.
- Resilience: bundled React UI renders starter/cached content before API sync; bounded network requests, optimistic mutations with rollback, SQLite or configured PostgreSQL. Browser cache is not a substitute for server persistence. The installed server must be started to use shared data.

## Architecture and code

`frontend/src/app.js` — React UI and state; `frontend/src/discovery.js` — deterministic recommendation/retrieval engine; `frontend/seed.js` — bundled starter metadata and fallback; `frontend/style.css` — responsive design; `backend/main.py` — REST API, editor protection, script routing and neural synthesis; `backend/models.py`, `schemas.py`, `database.py` — relational persistence and validation; `backend/seed.json` — curated dataset. `build_demo.py` produces the standalone HTML from the same UI files. The bundled offline distribution uses React 16. The optional React 18/Vite source is included for the report-aligned build:

```sh
cd frontend
npm install
npm run dev
# open http://127.0.0.1:5173/react18.html
npm run build
```

React 18/Vite package installation and build were not verified in this restricted environment. The supplied bundled distribution is the tested interface. Styling uses custom CSS rather than Tailwind/Framer Motion. The exact academic report title remains in the separate defense notes, not the product.

## Hosted deployment

The included `render.yaml` is a starting point for a single FastAPI service serving the bundled UI and API on one origin. Set `DATABASE_URL` to a managed PostgreSQL connection string (use the appropriate IPv4-compatible pooler if required by your host), and set a strong random `SAAR_EDITOR_TOKEN` in the server environment. Do not commit either value. With the key configured, write operations require `X-Editor-Token`; the Contribute page provides an editor key field. Without the key, write access is open for trusted local demonstrations only. Root redirects to the product; API health is `/api/health`. The separate frontend build can use `VITE_API_URL` and explicitly allowed `CORS_ORIGINS`.

Public release still needs stronger abuse prevention, individual accounts/authorization, moderation, backups, monitoring, accessibility audit and load testing. Anonymous likes are browser-deduplicated in the UI, not a fraud-proof voting system. Cloud PostgreSQL connectivity and live Edge-TTS synthesis require your external accounts/network and have not been verified here. Do not claim verified cloud latency or guaranteed uptime.

## Tests

```sh
python -m pip install pytest httpx
python -m pytest -q tests/test_api.py
node tests/test_discovery.mjs
# optional browser checks (Linux; requires installed Chromium and Playwright)
python -m pip install playwright
python tests/browser_product.py
```

Test outputs and current screenshots are in `docs/`. Browser checks use embedded HTML in Chromium because this environment blocks direct page navigation; they do not establish live server/browser end-to-end connectivity or real audio playback. API tests use FastAPI TestClient and temporary SQLite. No real user research or deployment benchmarks have been performed.

## Presentation and engineering defense

See `docs/VIVA-DEFENSE.md` for the product rationale, why a large custom ML model is not necessary here, ranking formula, system architecture, report mapping, demonstration sequence, and honest limitations. `docs/DEMO-GUIDE.md` contains the quick demo checklist.
