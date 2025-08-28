from __future__ import annotations
import os
import uuid
import json
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
load_dotenv()

# Try importing Crew-related classes; if unavailable, we will run a safe fallback.
try:
    from crewai import Crew, Process  # type: ignore
    CREW_AVAILABLE = True
except Exception:
    CREW_AVAILABLE = False

from task import analyze_financial_document
from agents import financial_analyst, verifier
from tools import read_financial_pdf

# Optional: try to use RQ for background jobs; otherwise synchronous processing.
try:
    import redis
    from rq import Queue
    RQ_AVAILABLE = True
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_conn = redis.from_url(REDIS_URL)
    rq_queue = Queue("analysis", connection=redis_conn)
except Exception:
    RQ_AVAILABLE = False
    rq_queue = None

app = FastAPI(title="Financial Document Analyzer (fallback)")

# Simple in-memory job store for environments without RQ/Redis.
_jobs_store: dict = {}

def _simple_analysis(query: str, pdf_path: str) -> dict:
    """
    Minimal, rule-based fallback analysis that does NOT call any LLM.
    It extracts text from the PDF and returns a simple JSON structure.
    This is provided so the service can run even without CrewAI or an LLM.
    """
    text = ""
    try:
        text = read_financial_pdf(pdf_path)
    except Exception as e:
        text = ""
    # Build a short summary (first 300 chars)
    summary = (text or "").strip()
    summary = summary[:1000] + "..." if len(summary) > 1000 else summary
    result = {
        "summary": summary or "No textual content found in PDF.",
        "key_metrics": [],
        "risks": [],
        "recommendation": "hold",
        "rationale": "Insufficient data for automated recommendation.",
        "citations": [],
    }
    return result

def run_crew(query: str, file_path: str) -> dict:
    """
    Run the analysis pipeline. Use CrewAI if available; otherwise run a safe fallback.
    """
    if CREW_AVAILABLE:
        # An example integration - this requires an installed crewai package and credentials.
        crew = Crew()
        process = Process(tasks=analyze_financial_document(query=query, pdf_path=file_path))
        res = crew.run(process)
        return res
    else:
        # Fallback: simple rule-based analyzer
        return _simple_analysis(query, file_path)

@app.post("/analyze")
async def analyze(query: str = Form(...), file: UploadFile = File(...)):
    # Save uploaded file
    uploads_dir = os.path.abspath(os.getenv("UPLOADS_DIR", "uploads"))
    os.makedirs(uploads_dir, exist_ok=True)
    file_id = str(uuid.uuid4())
    filename = f"{file_id}_{file.filename}"
    file_path = os.path.join(uploads_dir, filename)
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {e}")

    job_id = str(uuid.uuid4())
    # If RQ is configured, enqueue a background job
    if rq_queue is not None:
        try:
            job = rq_queue.enqueue(run_crew, query=query, file_path=file_path, job_timeout="15m")
            # store metadata
            _jobs_store[job.get_id()] = {"status": "queued", "result": None}
            return JSONResponse({"job_id": job.get_id(), "status": "queued"})
        except Exception as e:
            # Fall back to synchronous run
            result = run_crew(query=query, file_path=file_path)
            _jobs_store[job_id] = {"status": "finished", "result": result}
            return JSONResponse({"job_id": job_id, "status": "finished", "result": result})
    else:
        # No queue: run synchronously
        result = run_crew(query=query, file_path=file_path)
        _jobs_store[job_id] = {"status": "finished", "result": result}
        return JSONResponse({"job_id": job_id, "status": "finished", "result": result})

@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    # If RQ is configured, prefer retrieving from RQ
    if rq_queue is not None:
        try:
            job = rq_queue.fetch_job(job_id)
            if job is None:
                raise HTTPException(status_code=404, detail="Job not found.")
            status = job.get_status()
            result = job.result if job.is_finished else None
            return {"job_id": job_id, "status": status, "result": result}
        except Exception:
            # Fall back to local store
            pass

    job = _jobs_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"job_id": job_id, "status": job.get("status"), "result": job.get("result")}
