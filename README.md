# 🍁 Maple Store Support Assistant

A document-grounded support assistant for answering store policy
questions with supporting sources.

> 🚧 Learning demo, deployed on Render Free. The web interface supports
> policy questions, answers with source references, and clear responses
> when the available policies do not contain enough information.

## 🌐 Live Demo

[Try Maple Store Support](https://maple-store-support-us.onrender.com/)

Example question: “Can I return a gift card?”

Try “Do you ship internationally?” to see an insufficient-information
response. The fictional knowledge base currently contains return policies.

Hosted on Render's Free plan. After inactivity, the first visit
may take about a minute while the service wakes up.
Usage limits and provider quotas apply.

## 🎯 Project Goal

Help customers understand store policies through answers supported
by source documents. When the documents do not provide enough
information, the assistant should say so.

## ✨ Implementation Status

| Component | Status |
|---|---|
| Health endpoint | ✅ Implemented |
| Question validation | ✅ Implemented |
| Structured API responses | ✅ Implemented |
| Policy reading and section splitting | ✅ Implemented |
| Gemini embeddings and Supabase storage | ✅ Implemented |
| Semantic policy retrieval | ✅ Implemented |
| AI-generated answers with source references | ✅ Implemented |
| Citation ID validation | ✅ Implemented |
| Insufficient-information responses | ✅ Implemented |
| Service failure handling | ✅ API errors and network timeouts handled |
| Public usage limits | ✅ Shared daily and per-minute counters |
| Web interface | ✅ Implemented |
| Docker packaging | ✅ Built and verified locally |
| Public deployment | ✅ Deployed on Render Free |

## 🧪 Automated Tests

Run from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests cover input rejection, dependency error responses,
usage-limit enforcement, and counter request formatting.
External services are mocked, so this suite makes no Gemini
or Supabase requests.

## 🚦 Demo Usage Limits

| Allowance | Limit | Reset |
|---|---:|---|
| Per client IP | 5 reserved requests | Each UTC clock minute |
| Entire demo | 100 reserved requests | Midnight UTC / 5:30 AM India time |

Reservations count even if subsequent processing fails.
Visitors sharing an IP share the per-minute allowance.
Provider quotas apply independently.

The Render deployment uses forwarded client IPs for the minute allowance.
Forwarded-header spoof resistance has not been independently verified;
per-IP limits are a demo safeguard, not user authentication.

## ☁️ Deployment

| Setting | Value |
|---|---|
| Hosting | Render Free web service |
| Region | Oregon (US West) |
| Runtime | Docker |
| Branch | `main` |
| Health check | `/health` |
| Application port | Render-provided `PORT`, with a local default of `8000` |

Configure `GEMINI_API_KEY`, `SUPABASE_URL`, and `SUPABASE_SECRET_KEY`
as private environment variables in Render. Use `.env.example` for the
required setting names; never commit real credentials.

The current Render service also sets `FORWARDED_ALLOW_IPS=*` to process
forwarded client addresses. This trusts all connecting proxies and relies
on Render's managed ingress. Do not reuse this setting on other hosts
without reviewing their proxy trust boundaries.

The database remains in Supabase and is shared with local development.
Run SQL migrations in filename order and ingest policies separately;
application startup does not initialize or populate the database.

## 🐳 Run with Docker

Create a root `.env` file using `.env.example` as a template,
then supply your own credentials. Keep `.env` out of Git.

Build the image:

```powershell
docker build -t maple-store-support:local .
```

Run the application:

```powershell
docker run --rm --name maple-store-local --env-file .env -p 127.0.0.1:8001:8000 maple-store-support:local
```

Open:

- Application: http://127.0.0.1:8001/
- Health check: http://127.0.0.1:8001/health
- API documentation: http://127.0.0.1:8001/docs

Run the automated tests while the container is running:

```powershell
docker exec maple-store-local python -m unittest discover -s tests -v
```

Press **Ctrl+C** in the container's terminal to stop it.

Credentials are supplied at runtime and excluded from the build
context through `.dockerignore`. Rebuild the image after changing
application files or dependencies.

The application uses the `PORT` environment variable when provided,
defaulting to `8000`.
