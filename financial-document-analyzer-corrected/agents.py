from __future__ import annotations
import os
from typing import List, Optional
from dotenv import load_dotenv
load_dotenv()
try:
    from crewai import Agent, LLM
except Exception:
    # Minimal fallbacks when `crewai` package is not available.
    class LLM:
        def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.2):
            self.model = model
            self.temperature = temperature
        def generate(self, prompt: str) -> str:
            # Very small stub - in real usage replace with a real LLM client.
            return f"[Simulated LLM output — model={self.model}] {prompt[:500]}"

    class Agent:
        def __init__(self, role: str, goal: str = "", backstory: str = "", allow_delegation: bool = False, verbose: bool = False, llm: LLM | None = None, tools: list | None = None, max_iter: int = 1):
            self.role = role
            self.goal = goal
            self.backstory = backstory
            self.allow_delegation = allow_delegation
            self.verbose = verbose
            self.llm = llm or LLM()
            self.tools = tools or []
            self.max_iter = max_iter

        def run(self, input_text: str) -> dict:
            # Very lightweight simulation of an agent run.
            out = {
                "role": self.role,
                "summary": (self.llm.generate(input_text) if self.llm else "[no llm]") 
                           if isinstance(input_text, str) else {"note": "invalid input"},
            }
            return out
from tools import read_financial_pdf, build_search_tool

def _default_llm() -> LLM:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return LLM(model=model, temperature=0.2)

def financial_analyst(llm: Optional[LLM] = None) -> Agent:
    tools: List[object] = [read_financial_pdf]
    search_tool = build_search_tool()
    if search_tool is not None:
        tools.append(search_tool)
    return Agent(
        role="Financial Analyst",
        goal=(
            "Analyze uploaded financial documents precisely. Extract key metrics, "
            "summarize performance, identify risks, and provide grounded investment "
            "insights strictly supported by the document content."
        ),
        backstory=(
            "A senior equity research analyst with a decade of experience dissecting "
            "earnings reports, 10-Ks, and investor presentations."
        ),
        allow_delegation=False,
        verbose=True,
        llm=llm or _default_llm(),
        tools=tools,
        max_iter=12,
    )

def verifier(llm: Optional[LLM] = None) -> Agent:
    return Agent(
        role="Compliance & Fact Checker",
        goal=(
            "Validate that all insights are accurate, grounded in sources, and "
            "include citations to the PDF sections or page numbers."
        ),
        backstory=(
            "A meticulous reviewer ensuring financial analyses are correct, "
            "reproducible, and free from hallucinations."
        ),
        allow_delegation=False,
        verbose=True,
        llm=llm or _default_llm(),
        tools=[],
        max_iter=8,
    )
