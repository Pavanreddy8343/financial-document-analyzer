from __future__ import annotations
try:
    from crewai import Task
except Exception:
    # Minimal Task dataclass fallback
    from dataclasses import dataclass
    from typing import Optional, Any
    @dataclass
    class Task:
        description: str
        expected_output: str
        agent: Any
        output_file: Optional[str] = None
        context: Optional[list] = None
from agents import financial_analyst, verifier

ANALYSIS_SCHEMA = """
Return a strict JSON object with the following keys:
- "summary": string (150-300 words)
- "key_metrics": array of objects [{ "name": string, "value": string, "source_page": int|null }]
- "risks": array of strings
- "recommendation": one of ["buy", "hold", "sell"]
- "rationale": string (3-5 bullet points merged as one string)
- "citations": array of objects [{ "quote": string, "page": int, "relevance": string }]
No additional keys. Do not include markdown.
"""

def analyze_financial_document(query: str, pdf_path: str) -> list[Task]:
    analyst = financial_analyst()
    checker = verifier()

    t1 = Task(
        description=(
            "You are given a financial PDF and a user query. "
            "First, call the tool 'Read Financial PDF' with the provided path to load the text. "
            "Then extract only relevant content to answer the query. "
            "You MUST ground every insight in the PDF; if the PDF lacks data, say so. "
            f"User query: {query}\nPDF path: {pdf_path}"
        ),
        expected_output=ANALYSIS_SCHEMA,
        agent=analyst,
        output_file=None,
    )

    t2 = Task(
        description=(
            "Review the analyst's JSON output for factual accuracy, schema compliance, "
            "and adequate citations. If it violates the schema or includes unsupported "
            "claims, rewrite the JSON to fix issues—NEVER invent facts."
        ),
        expected_output=ANALYSIS_SCHEMA,
        agent=checker,
        output_file=None,
        context=[t1],
    )
    return [t1, t2]
