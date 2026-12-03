# 🍁 Maple Store Support Assistant

A document-grounded support assistant that searches store policies and generates answers with source references. Built with **FastAPI, Gemini, PostgreSQL, and pgvector**, with a browser interface and Docker deployment.

**[🌐 Live demo](https://maple-store-support-us.onrender.com/)** · **[📖 API docs](https://maple-store-support-us.onrender.com/docs)** · **[💚 Health](https://maple-store-support-us.onrender.com/health)**

> Deployed learning demo using fictional policies. Render Free services can sleep after inactivity, so the first visit may take about a minute. Application limits and provider quotas apply.

## 📑 Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Technology choices](#-technology-choices)
- [Local setup](#-local-setup)
- [API reference](#-api-reference)
- [Automated tests](#-automated-tests)
- [Docker](#-docker)
- [Deployment](#-deployment)
- [Usage limits and client identification](#-usage-limits-and-client-identification)
- [Project structure](#-project-structure)
- [Limitations and roadmap](#-limitations-and-roadmap)

## 🎯 Overview

Customers should be able to ask policy questions without searching a document manually. The assistant retrieves relevant passages, supplies them to an answering model, and returns an answer with identifiable sources.

The current knowledge base contains **Maple Store's return policy**: return windows, item conditions, exclusions, and refunds. Shipping and warranty documents are not included.

| Example question | Expected behavior |
|---|---|
| Can I return a gift card? | Explain the exclusion and cite its passage |
| How long do I have to return an item? | State 30 days from delivery and cite the policy |
| Do you ship internationally? | Return insufficient information with no sources |

### Implemented features

- ✅ Browser form with loading, error, answer, and source states
- ✅ Whitespace cleanup and question-length validation
- ✅ Markdown section splitting and repeatable database upserts
- ✅ Normalized, 1,536-dimensional embeddings and semantic retrieval
- ✅ Structured model output and retrieved-source ID checks
- ✅ Shared database counters for daily and per-minute allowances
- ✅ Controlled dependency API error and network timeout responses
- ✅ Docker packaging and a live Render deployment

## 🏗️ Architecture

The application uses **retrieval-augmented generation (RAG)**: retrieve policy evidence, then ask a model to compose an answer. Loading policies into the database does not train or fine-tune the model.

```mermaid
flowchart TD
    subgraph Ingestion[Policy preparation — run separately]
        P[Return policy Markdown] --> C[Split into sections]
        C --> E[Gemini document embeddings]
        E --> N[Normalize vectors]
        N --> DB[(Supabase PostgreSQL + pgvector)]
    end

    subgraph Application[Question answering]
        B[Browser] --> V[FastAPI input validation]
        V --> L[Shared request allowances]
        L --> Q[Gemini question embedding]
        Q --> S[Cosine similarity search]
        DB --> S
        S --> G[Gemini generation with retrieved evidence]
        G --> J[Validate output structure and cited IDs]
        J --> R[Answer and source references]
        R --> B
    end

    L --> DB
```

One FastAPI application serves the website and API. Supabase stores policies, embeddings, and counters outside the container, so they survive application restarts. Search retrieves up to three passages; similarity scores are ranking signals, not confidence percentages.

## 🛠️ Technology Choices

| Component | Technology | Reason |
|---|---|---|
| Backend | Python 3.12 + FastAPI | Typed requests and interactive API documentation |
| Validation | Pydantic | Explicit request, model-output, and response structures |
| Frontend | HTML, CSS, JavaScript | A focused interface without a frontend build pipeline |
| Database | Supabase PostgreSQL + pgvector | Text, metadata, vectors, and counters in one database |
| Embeddings | `gemini-embedding-001` | Document/query modes and configurable dimensions |
| Answers | `gemini-3.5-flash-lite` | Structured answers from retrieved evidence |
| Tests | `unittest`, mocks, TestClient | Checks without external service requests |
| Hosting | Docker + Render Free | A tested Linux package at a public HTTPS URL |

Models, dimensions, allowances, and timeouts are defined in [`config.py`](config.py). Changing the embedding model requires regenerating stored embeddings; matching dimensions alone does not make different models compatible.

## 🚀 Local Setup

These commands target **Windows PowerShell** and a fresh clone. Prerequisites: Git, Python 3.12, a Supabase project, and a Gemini project/key with access to the configured models. Keep services on their free plans for this demo; eligibility and quotas can change.

### 1. Clone and install

```powershell
git clone https://github.com/yashpatel1797/maple-store-support.git
cd maple-store-support
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item -LiteralPath .env.example -Destination .env
```

The commands use the environment's Python directly, so activation is optional. Copy the template only for a new setup; preserve an existing configured `.env`.

### 2. Configure credentials

Edit the root `.env` locally:

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
SUPABASE_URL=https://your-project-reference.supabase.co
SUPABASE_SECRET_KEY=your_supabase_secret_key_here
```

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Authenticate embedding and generation requests |
| `SUPABASE_URL` | Project base URL, without `/rest/v1` |
| `SUPABASE_SECRET_KEY` | Backend-only database credential |

`.env` is excluded from Git and the Docker build context. Commit only the placeholder template. Supabase secret keys bypass row level security and must never appear in browser code. Revoke and replace exposed credentials.

### 3. Initialize a fresh database

Run these files **once, in order**, in Supabase's SQL Editor:

| File | Database change |
|---|---|
| [001_enable_vector.sql](sql/001_enable_vector.sql) | Enable pgvector |
| [002_create_policy_chunks.sql](sql/002_create_policy_chunks.sql) | Create policy table and enable RLS |
| [003_grant_backend_access.sql](sql/003_grant_backend_access.sql) | Grant backend table access |
| [004_match_policy_chunks.sql](sql/004_match_policy_chunks.sql) | Create similarity search |
| [005_grant_search_access.sql](sql/005_grant_search_access.sql) | Restrict search execution |
| [006_create_request_counters.sql](sql/006_create_request_counters.sql) | Create shared counters |
| [007_reserve_request.sql](sql/007_reserve_request.sql) | Create atomic counter reservation |
| [008_grant_counter_access.sql](sql/008_grant_counter_access.sql) | Restrict reservation execution |

These are ordered setup scripts, not an automatic migration runner. Several create objects without replacement; do not rerun the entire sequence against an initialized database.

### 4. Ingest policies

```powershell
.\.venv\Scripts\python.exe ingest.py
```

This reads [returns.md](data/policies/returns.md), generates four document embeddings, and upserts `returns-001` through `returns-004`. It makes live Gemini requests and writes to Supabase. Rerunning updates matching IDs instead of duplicating them.

### 5. Run locally

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

| Local address | Purpose |
|---|---|
| http://127.0.0.1:8000/ | Customer interface |
| http://127.0.0.1:8000/health | Application liveness |
| http://127.0.0.1:8000/docs | Interactive API documentation |

Local and hosted instances share data and daily counters when configured with the same Supabase project. Restart the process after changing credentials.

## 🔌 API Reference

| Method | Path | Behavior |
|---|---|---|
| `GET` | `/` | Serve the webpage |
| `GET` | `/health` | Return `{"status":"ok"}` without external requests |
| `POST` | `/api/ask` | Validate, reserve allowances, retrieve, and answer |

### Ask a question

```json
{
  "question": "Can I return a gift card?"
}
```

`question` must be text containing 1–1,000 characters after trimming leading and trailing whitespace.

Example supported response (`200`):

```json
{
  "status": "answered",
  "answer": "Gift cards cannot be returned.",
  "sources": [
    {"chunk_id": "returns-003", "title": "Return Policy"}
  ]
}
```

Example insufficient-information response (`200`):

```json
{
  "status": "insufficient_information",
  "answer": "The available policies do not contain that information.",
  "sources": []
}
```

Answer wording may vary. Application errors use a `detail` field; validation errors can contain a list of details.

| Code | Meaning |
|---|---|
| `200` | Answered, or determined information was insufficient |
| `422` | Invalid question input |
| `429` | Minute or daily application allowance exhausted |
| `503` | Dependency API error or unavailable/invalid client identification |
| `504` | A network timeout reached the endpoint |

Unhandled transport, model-output, and application errors can still produce `500` responses. Comprehensive error translation remains unfinished.

## 🧪 Automated Tests

From the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The eight test methods cover dependency failures, input rejection, timeout responses, minute/daily rejection behavior, Render client-IP selection, and counter timestamp formatting. External boundaries are mocked; the suite makes no Gemini or Supabase requests.

The suite does not establish model answer quality or actual database concurrency behavior. Live supported/unsupported questions and container operation were checked separately.

## 🐳 Docker

Complete configuration, database setup, and ingestion first. With Docker Desktop's Linux engine running:

```powershell
docker build -t maple-store-support:local .
docker run --rm --name maple-store-local --env-file .env -p 127.0.0.1:8001:8000 maple-store-support:local
```

Open http://127.0.0.1:8001/. Health and API docs use the same host and port. Port `8001` avoids conflicting with a local Uvicorn process on `8000`.

Run tests in a second terminal while the container is running:

```powershell
docker exec maple-store-local python -m unittest discover -s tests -v
```

Press **Ctrl+C** in the container terminal to stop it. The image runs as a non-root user. Credentials are supplied at runtime and excluded from the build context through `.dockerignore`.

Rebuild after code or dependency changes. Recreate the container after changing `.env`; editing the file does not update a running container's environment.

## ☁️ Deployment

| Setting | Current deployment |
|---|---|
| Service | `maple-store-support-us` |
| Hosting / region | Render Free / Oregon (US West) |
| Runtime / branch | Docker / `main` |
| Root directory | Empty; Dockerfile is at repository root |
| Health check | `/health` |
| Docker command override | Empty; use the Dockerfile's `CMD` |
| Port | Render's `PORT`, defaulting to `8000` locally |

Supply the three settings from `.env.example` as environment variables in Render. Render provides `RENDER=true` and `PORT`; do not upload `.env`. No `FORWARDED_ALLOW_IPS` variable is required.

Render builds committed source, not uncommitted changes. With auto-deploy enabled, pushes to `main` trigger a build. Database setup and ingestion run separately from application startup.

`/health` checks application liveness only, not Gemini or Supabase availability. A successful deployment does not guarantee question processing will succeed. Gemini failures are logged with their API code and message; credentials must not be logged.

The demo was verified in Oregon after Gemini rejected requests from the Singapore deployment with a location error. This observation is specific to that deployment, not a guarantee for every server in either region. Provider eligibility and quotas apply independently; this setup does not require enabling paid billing.

## 🚦 Usage Limits and Client Identification

| Allowance | Limit | Reset |
|---|---:|---|
| Per client IP | 5 reserved requests | Each UTC clock minute |
| Entire demo | 100 reserved requests | Midnight UTC / 5:30 AM India time |

Minute allowance is checked first. Minute rejection consumes no daily slot; daily rejection still consumes a minute slot. Reservations remain counted if subsequent work fails. Fixed windows permit bursts across boundaries, and visitors sharing a public IP share the minute allowance.

Each reservation uses one database insert/update operation, avoiding a separate read-then-increment race. The two allowances are reserved separately. Counter failures stop processing before retrieval or answer generation. Limits count attempts, not exact spending or provider quotas. Ingestion and diagnostic scripts call services separately from web request counters.

### Client IP handling

Uvicorn starts with `--no-proxy-headers`, so it does not automatically accept visitor-supplied forwarding headers.

On Render, the application reads and validates `True-Client-IP`. Locally, it uses the direct connection address. Live checks showed the current Render ingress replaced a forged `True-Client-IP`; a regression test checks that application logic ignores conflicting `X-Forwarded-For`. Temporary header diagnostics have been removed from `/health`.

This depends on Render's ingress behavior. Review the rule when changing hosts or proxy topology. IP-based limits are a demo safeguard, not user authentication. Counter keys contain a SHA-256 fingerprint of the IP; hashing does not guarantee anonymity.

## 📂 Project Structure

```text
maple-store-support/
├── main.py                 # Routes, request validation, error handling
├── schemas.py              # API and generated-answer structures
├── config.py               # Environment loading and settings
├── database.py             # Supabase client configuration
├── ingest.py               # Read, split, embed, and upsert policies
├── embeddings.py           # Document/query vectors and normalization
├── retrieval.py            # Database similarity search
├── answers.py              # Context, generation, citation ID checks
├── usage_limits.py         # Shared request allowance helpers
├── list_models.py          # Model-discovery utility
├── data/policies/returns.md
├── sql/                    # Ordered setup and permission scripts
├── static/                 # HTML, CSS, and browser JavaScript
├── tests/                  # Mocked application and counter tests
├── .env.example            # Dummy configuration template
├── .gitignore
├── .dockerignore
├── Dockerfile
└── requirements.txt
```

## 📌 Limitations and Roadmap

This is a deployed learning demo, not a production support system.

| Current limitation | Next improvement |
|---|---|
| One return-policy file with section-based splitting | Add policies and more robust ingestion |
| Position-based IDs; deleted sections can leave stale rows | Define stable IDs and ingestion cleanup |
| Three nearest passages without a relevance threshold | Evaluate retrieval and insufficient-information behavior |
| Citation IDs checked against retrieval, not claim truth | Add grounding evaluations and strengthen empty/conflicting-output checks |
| Some output and transport errors remain unhandled | Complete validation and error handling |
| No counter-retention cleanup | Add a maintenance and retention policy |
| Free hosting can sleep; model availability can vary | Document recovery and monitor dependencies |
| No accounts, uploads, or order integration | Define access and data requirements before expanding scope |

### License

No license has been selected yet. A public repository alone does not grant an open-source license; add an appropriate `LICENSE` before presenting the project as open source.