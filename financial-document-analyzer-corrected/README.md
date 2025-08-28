# Financial Document Analyzer (CrewAI) — Debugged and Upgraded ✅

A production‑ready FastAPI service that analyzes financial PDFs using **CrewAI** agents and returns a **grounded, citation‑rich JSON**. This repository fixes the deterministic bugs from the assignment and replaces inefficient prompts with safe, high‑signal instructions.

> **Highlights**
> - Deterministic bug fixes across `main.py`, `agents.py`, `task.py`, and `tools.py`
> - Robust PDF reader tool (no undefined variables, no async misuse)
> - Evidence‑based prompts with a strict JSON output schema
> - **Bonus**: Redis **RQ queue** for concurrent requests
> - **Bonus**: SQLite (**SQLAlchemy**) to persist analysis results

---

## 🧰 Tech Stack

- **FastAPI** for the API
- **CrewAI** for multi‑agent orchestration
- **crewai-tools** for search/tooling (Serper optional)
- **PyPDF2** to extract text
- **Redis + RQ** (optional) for background jobs
- **SQLite + SQLAlchemy** for persistence

---

## ⚙️ Setup

1. **Clone** this repository and move into it.
2. Create and activate a virtualenv.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` (copy the example below) and set your LLM provider:

```bash
# .env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# Optional: enable Serper search tool
SERPER_API_KEY=<your-serper-key>

# Optional: database (defaults to local SQLite file)
DATABASE_URL=sqlite:///./analysis.db

# Optional: Redis for async queue
REDIS_URL=redis://localhost:6379/0
```

5. Run the API:

```bash
uvicorn main:app --reload --port 8000
```

Open Swagger UI at `http://localhost:8000/docs`.

---

## 🚀 Usage

### Synchronous analysis

`POST /analyze` (multipart form):
- `query` — your analysis prompt (e.g. *"Summarize Q2 results and risks"*)
- `file`  — financial PDF

Response: JSON with keys: `summary`, `key_metrics`, `risks`, `recommendation`, `rationale`, `citations`.

### Asynchronous analysis (bonus)

Enable Redis and start a worker:

```bash
redis-server  # or use a managed Redis
python worker.py
```

Then:

- `POST /analyze/async` → returns `{ "job_id": "..." }`
- `GET  /jobs/{{job_id}}` → returns status and result

### Database API

- `GET /result/{{result_id}}` → fetch a persisted result

---

## 🧪 Local Smoke Test

Use the sample PDF at `data/TSLA-Q2-2025-Update.pdf` (or any of yours). Example with `curl`:

```bash
curl -X POST "http://localhost:8000/analyze"   -F "query=Summarize performance and list top risks with citations"   -F "file=@data/TSLA-Q2-2025-Update.pdf"
```

---

## 🧱 What Was Broken & How I Fixed It

### 1) `main.py`
- ❌ **Missing crew runner, endpoints**, and broken comments injected into code.
- ✅ Implemented `run_crew()` that builds a sequential crew and normalizes output to JSON.
- ✅ Added `/analyze` and `/analyze/async` endpoints with file upload handling.
- ✅ Wired SQLite persistence and fetch endpoint.

### 2) `agents.py`
- ❌ `llm = llm` (undefined), ambiguous tools, ellipses, and dead code.
- ✅ Added `_default_llm()` using `crewai.LLM`, temperature=0.2 (deterministic).
- ✅ Implemented `financial_analyst()` and `verifier()` with clear goals and no hallucinations.

### 3) `task.py`
- ❌ Hallucination‑prone, vague instructions; unsafe to “make up” content; stray code blocks.
- ✅ Rewrote into **two tasks**: analysis and verification.
- ✅ Added **strict JSON schema** (no markdown, fixed keys).
- ✅ Enforced tool usage and “no unsupported claims.”

### 4) `tools.py`
- ❌ Invalid imports, async method used incorrectly, undefined identifiers, truncated code.
- ✅ Implemented `@tool` **`read_financial_pdf`** using `PyPDF2`, deterministic whitespace.
- ✅ Added optional `SerperDevTool` behind `SERPER_API_KEY` guard.

---

## 🧠 Prompt Upgrades (Inefficiency → Precision)

- **Before:** “Use imagination”, “make up investment recommendations”, “random URLs”.  
- **After:** Ground every claim in the PDF, cite exact pages and quotes, return a fixed schema, reject if data is missing.

Benefits: higher precision, easier to parse programmatically, predictable output, safer for production.

---

## 🗄️ Database Schema

`analysis_results`:
- `id` (UUID)
- `filename`
- `query`
- `output` (JSON serialized)
- `created_at`

Backend: SQLite by default; configurable via `DATABASE_URL` for Postgres/MySQL in production.

---

## 🔐 Environment Variables

- `OPENAI_API_KEY` — required for OpenAI models
- `OPENAI_MODEL` — default `gpt-4o-mini`
- `SERPER_API_KEY` — optional, enables web search tool
- `DATABASE_URL` — optional, SQLite by default
- `REDIS_URL` — optional, enables async `/analyze/async`

---

## 📦 API Reference

### `POST /analyze`
Analyze a financial PDF synchronously.

**Form fields**  
- `query`: string  
- `file`: binary (PDF)

**Response (200)**
```json
{
  "result": {{Analysis JSON}},
  "id": "uuid"
}
```

**Errors**
- `400` invalid input
- `500` model/tool failures

---

### `POST /analyze/async`
Enqueue an analysis job (Redis RQ).  
Response: `{ "job_id": "..." }`

---

### `GET /jobs/{{job_id}}`
Fetch RQ job status/result.

---

### `GET /result/{{result_id}}`
Fetch a persisted result by id.

---

## 🧪 Notes on Reproducibility

- Temperature set low for stable outputs.
- PDF reader normalizes whitespace to make downstream parsing consistent.
- Verification task enforces schema adherence.

---

## 🛡️ Production Tips

- Run with `process=Process.hierarchical` if you add managers.
- Add retry/timeout policies around LLM calls.
- Use Postgres for production persistence and set connection pool sizes.
- Store uploaded PDFs in object storage (S3/GCS) and save the URI in DB.

---

## 📁 Project Structure

```
.
├─ agents.py
├─ data/
│  └─ TSLA-Q2-2025-Update.pdf
├─ main.py
├─ task.py
├─ tools.py
├─ worker.py
├─ requirements.txt
└─ README.md
```

---

## ✅ Submission Notes

- Deterministic bugs and prompt inefficiencies fixed.
- Bonus features (queue + DB) implemented.
- Clear setup/usage instructions and full API documentation included above.

Good luck reviewing! 🚀
