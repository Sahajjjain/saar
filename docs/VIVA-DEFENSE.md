# SAAR | Engineering defense (private presentation notes)

**Academic title:** Multilingual Quote Curation and Neural TTS System Using FastAPI and React. SAAR is the consumer-facing brand; this document is not displayed in the application.

## 60-second pitch

SAAR is an accessible multilingual literary discovery and listening platform. A conventional quote application presents isolated text and expects the user to browse manually. We wanted to solve a more useful problem: how to make short-form Indian literary wisdom discoverable across scripts, understandable through contextual meanings, and accessible through speech, even when a remote service is slow or unavailable. SAAR combines a curated corpus, explainable recommendation and cross-language retrieval, script-aware neural narration, responsive reading, and persistent quote management. Instead of asking users to learn a new interface, we make the engineering invisible and let them read, listen, and reflect. The system is an end-to-end product prototype, not a trained foundation model.

## Why a quote app? Why not a big ML project?

**Suggested answer:** The project was selected for the problem, not for the size of the algorithm. Existing quote feeds often do not prioritize Indic scripts, contextual interpretation, audio accessibility and resilience together. We can demonstrate an end-to-end system that addresses these requirements: multilingual retrieval, personalization, inference-service integration, a REST API, data validation, a relational database and graceful degradation. Training a large model on a 48-item starter corpus would be difficult to justify and likely produce a weak or unmeasurable model. We chose transparent content-based ranking because the available data is sparse and we can explain every recommendation. We integrate an external neural TTS model where it adds measurable functionality. A trained multilingual embedding model or collaborative filtering would be justified once a larger, licensed corpus and interaction dataset are available.

Do not imply that ML is inferior or that the app itself trains a neural network. The project is primarily full-stack engineering, information retrieval, accessibility and integration of pre-trained neural speech synthesis. It is not a medical or mental health intervention. No claim of superior engagement or mental health outcomes has been validated.

## What makes the recommendation engine technical?

`frontend/src/discovery.js` is a deterministic content-based engine. Each record is represented using Unicode-normalized tokens from quote text, author, category, language, editorial meaning, tags and multilingual keyword expansions. A small hand-curated synonym and author-alias dictionary supports cross-script retrieval. For a query, term-frequency/inverse-document-frequency-like weighting ranks documents:

- term contribution: `(1 + ln(tf)) × ln(1 + N/(1 + df))`, for matching terms
- literal substring boost: 5
- selected-intention tag match: 7
- saved-topic affinity: `0.45 × min(sum of capped saved-topic counts, 6)`
- novelty: 1.4 for an item outside recent history

The query path discards records with zero relevance. Language is a hard filter when explicitly selected. Results are sorted by score, with ID as deterministic tie-breaker. This is interpretable lexical retrieval and a heuristic recommender, not semantic embedding search or a learned ranking model. We do not claim translation coverage for arbitrary queries. Metadata follows matching text and author, not IDs; edited text does not accidentally inherit the original interpretation.

Evaluation: automated tests verify intention ranking, language filtering, cross-language matching, author aliases, irrelevant queries, score ordering, exclusion, saved-topic effects and stale metadata protection. A future formal evaluation could use a human-labelled set of queries and report Precision@5, Recall@5, MRR and nDCG. No such user study has been performed yet.

## Architecture

```mermaid
flowchart LR
  R[React reader and listening room] --> D[Local retrieval and recommendation]
  R --> C[Browser cache / private journal]
  R -->|REST JSON| F[FastAPI + Pydantic]
  F --> S[SQLAlchemy ORM]
  S --> DB[(SQLite or PostgreSQL)]
  F -->|script-aware voice request| T[External Edge neural TTS]
  T -->|MP3| F
  F --> R
  R -->|fallback| W[Web Speech API]
```

React is the presentation layer; FastAPI handles API validation and business operations; SQLAlchemy abstracts persistence; Edge-TTS requests a pre-trained upstream neural voice. The MP3 is assembled into a bounded in-memory cache (not true progressive audio streaming) and returned as audio/mpeg. If the upstream call fails, browser narration is tried. Sanskrit is spoken using a Hindi voice approximation and Latin transliteration may not receive perfect pronunciation.

## Report traceability (FR-01–FR-15, pages 14–15)

| Requirement | Implementation |
|---|---|
| FR-01 hero | Discover reading room, SAAR branding instead of old joke title |
| FR-02 random quote | random API endpoint, local selection with language preference |
| FR-03 palette | six changing atmospheres, no adjacent repeat on quote swap |
| FR-04 menu | sidebar on desktop, drawer on mobile |
| FR-05 create | Contribute / POST quotes |
| FR-06 edit | Contribute / PUT quotes |
| FR-07 delete | confirmed deletion, optimistic UI rollback |
| FR-08 search/filter | ranked local search, language and category filters |
| FR-09 sorting | newest, likes and relevance |
| FR-10 likes | atomic database increment and local browser guard |
| FR-11 featured | badge appears at 20 actual likes; no fabricated starter likes |
| FR-12 neural TTS | Edge-TTS endpoint, cached MP3 response |
| FR-13 fallback | Web Speech, language routing, speed and pitch |
| FR-14 share | native/clipboard/text/X fallback, server deep link and poster |
| FR-15 seed | 48 entries on an empty database (expanded from eight) |

Changes from the report: root redirects to the app; use `/api/health` for health. The tested bundled distribution uses React 16, custom CSS rather than Tailwind and Framer Motion; an optional React 18/Vite build is included but unverified. The API delivers completed MP3 bytes rather than progressive streaming. The system supports PostgreSQL configuration, but only SQLite has been tested in this environment. The report's sub-100ms perceived-load target is a design objective, not a measured guarantee. PostgreSQL startup migration and sequence recovery are included but not tested against a live cloud database.

## Questions you should be ready to answer

**What is novel?** Not a claim of a new ML algorithm: the product's contribution is integration of script-aware narration, multilingual retrieval and curation, explainable personalization, and resilient client/server architecture.

**Why FastAPI?** Declarative Pydantic validation, OpenAPI docs, ASGI and asynchronous external audio I/O; synchronous database operations run in normal FastAPI worker threads.

**Why React?** Component-based state and immediate UI updates without page reloads; the same source supports the standalone and API-backed versions.

**Why SQL?** Structured records, primary keys, atomic likes, durable CRUD, and a simple migration path between development SQLite and managed PostgreSQL.

**Why no LLM for meanings?** Curated meanings are inexpensive, auditable and consistent with the seed corpus. An LLM could introduce ungrounded interpretations or incorrect attributions. Future generated meanings should be grounded in verified source texts and reviewed.

**How do you handle offline access?** The bundled corpus and last cached API response provide reading/search without a reachable API. In full-stack mode, shared writes are disabled when disconnected. Local demo edits stay on that device. This is graceful degradation, not guaranteed offline PWA installation.

**How do you protect data?** Pydantic constraints, ORM parameterization, controlled CORS, optional editor key for shared mutations, and local-only journal. A production multi-user service needs user authentication, rate limiting, moderation and backups. Journals are browser-local, not encrypted.

**Why not call the system production-ready?** Local API and browser behavior have been tested separately; upstream neural synthesis, cloud database, full browser-to-server behavior and production traffic are not independently validated. A reliable demonstration is not proof of production readiness.

**Future scope:** verified corpus expansion and citations; trained multilingual embeddings and offline index; accessibility testing with users; true audio streaming; consent-based multi-device personalization; moderated contributions; user accounts; production benchmarks.

## Corpus notes

48 starter entries: traditional Kabir/Rahim couplets, Sanskrit excerpts and original SAAR editorial verses in English, Hindi and Urdu. Traditional wording may vary between editions. The short meanings are editorial paraphrases, not scholarly translations. The seed data records that distinction and no starter likes are fabricated. The corpus is a demonstration collection, not a comprehensive critical edition.
