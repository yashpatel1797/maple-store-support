# 🍁 Maple Store Support Assistant

A document-grounded support assistant for answering store policy
questions with supporting sources.

> 🚧 In development. The backend supports policy ingestion, semantic
> retrieval, and AI-generated answers with source references.
> The web interface and public deployment are planned.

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
| Public deployment | 📋 Planned |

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

Client IP handling must be reviewed against the hosting
provider's trusted proxy configuration before public deployment.