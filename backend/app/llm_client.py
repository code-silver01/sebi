"""
Abstracted LLM client for Gemini API.

All AI interactions go through this module:
  - extract_obligations: circular text → structured obligation JSON
  - evaluate_evidence: obligation + evidence → verdict + reasoning
  - diff_amendments: original + amendment → classified changes
  - ask_question: free-text Q&A grounded in obligations
  - generate_quiz: create scenario question from an obligation

Regulatory Corpus: SEBI Master Circulars for Stock Brokers
Model: gemini-2.5-flash via google-genai
"""

import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from app.categories import CATEGORIES, CATEGORY_KEYS

load_dotenv()

_client = None


def get_client() -> genai.Client:
    """Lazy-init the Gemini client."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY not set. Copy .env.example to .env and add your key."
            )
        _client = genai.Client(api_key=api_key)
    return _client


MODEL = "gemini-2.0-flash"

# ─── Category descriptions for LLM context ─────────────────────────────

CATEGORY_DESCRIPTIONS = "\n".join(
    f'- "{k}": {v["label"]} — keywords: {", ".join(v["keywords"][:5])}'
    for k, v in CATEGORIES.items()
)


# ─── 1. Extract obligations from a circular ─────────────────────────────

EXTRACT_SYSTEM = f"""You are a SEBI regulatory analyst. You extract concrete compliance obligations 
from SEBI circulars for stock brokers.

INTERMEDIARY CATEGORY: Stock Brokers (including Qualified Stock Brokers / QSBs)
REGULATORY CORPUS: SEBI Master Circulars for Stock Brokers

For each obligation you find, output a JSON object with these EXACT fields:
- clause_ref: the chapter/paragraph reference (e.g. "Chapter 6, Para 6.1.2")
- title: short title (3-8 words)
- plain_summary: ONE plain-English sentence that a compliance intern understands in 5 seconds. No legalese. No jargon.
- category: one of [{", ".join(f'"{k}"' for k in CATEGORY_KEYS)}]
  Category descriptions:
  {CATEGORY_DESCRIPTIONS}
- applies_to: JSON array of who this applies to, e.g. ["stockbroker"] or ["stockbroker", "qsb"]
- what_to_do: concrete action steps (2-4 sentences max)
- how_often: frequency — "once", "daily", "monthly", "quarterly", "annually", "ongoing"
- effective_date: ISO date string or null
- deadline: ISO date string or null (when this must be completed by)
- evidence_needed: JSON array of document/proof types needed
- penalty_note: what happens if not complied with (1 sentence)
- confidence_score: your confidence in the extraction accuracy (0.0-1.0)

CRITICAL RULES:
1. plain_summary MUST be ONE sentence a non-lawyer understands in 5 seconds
2. Do NOT include obligations that are purely definitional or administrative
3. Focus on actionable requirements that need evidence of compliance
4. If a deadline is mentioned, extract it precisely
5. Output ONLY a JSON array of obligation objects — no markdown, no explanation"""


def extract_obligations(circular_text: str, ref_number: str, issue_date: str) -> list[dict]:
    """
    Extract structured obligations from a SEBI circular.
    Returns a list of obligation dicts matching the schema above.
    """
    client = get_client()

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""Extract all compliance obligations from this SEBI circular.

Circular Reference: {ref_number}
Issue Date: {issue_date}

--- CIRCULAR TEXT START ---
{circular_text}
--- CIRCULAR TEXT END ---

Return ONLY a JSON array of obligation objects. No markdown fences, no explanation.""",
        config=types.GenerateContentConfig(
            system_instruction=EXTRACT_SYSTEM,
            response_mime_type="application/json",
        )
    )

    raw = response.text.strip()
    
    try:
        obligations = json.loads(raw)
    except json.JSONDecodeError:
        # Should be handled by response_mime_type, but just in case
        start = raw.find("[")
        end = raw.rfind("]") + 1
        if start >= 0 and end > start:
            obligations = json.loads(raw[start:end])
        else:
            raise ValueError(f"LLM did not return valid JSON: {raw[:200]}")

    # Validate category assignments
    for ob in obligations:
        if ob.get("category") not in CATEGORY_KEYS:
            ob["category"] = "registration_governance"
            ob["confidence_score"] = min(ob.get("confidence_score", 0.5), 0.5)

    return obligations


# ─── 2. Evaluate evidence against an obligation ─────────────────────────

EVIDENCE_SYSTEM = """You are a SEBI compliance reviewer for stock brokers.

Given an obligation and submitted evidence, determine if the evidence satisfies the requirement.

VERDICT must be one of:
- "pass": evidence fully satisfies the obligation
- "partial": evidence is relevant but incomplete
- "fail": evidence does not satisfy the obligation
- "stale": evidence is outdated (older than the obligation's effective date)

CRITICAL RULES:
1. Your reasoning MUST be ONE plain-English sentence that cites the specific clause
2. If failing, explain exactly what's missing in plain language
3. No jargon — write like you're explaining to a compliance intern on day one

Output ONLY a JSON object with exactly two fields:
- verdict: one of "pass", "partial", "fail", "stale"
- reasoning: one plain sentence citing the clause"""


def evaluate_evidence(
    obligation_title: str,
    obligation_summary: str,
    clause_ref: str,
    what_to_do: str,
    evidence_needed: list[str],
    evidence_text: str,
) -> dict:
    """
    Evaluate submitted evidence against an obligation.
    Returns {verdict: str, reasoning: str}.
    """
    client = get_client()

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""Evaluate this evidence against the obligation.

OBLIGATION: {obligation_title}
CLAUSE: {clause_ref}
SUMMARY: {obligation_summary}
WHAT TO DO: {what_to_do}
EVIDENCE NEEDED: {json.dumps(evidence_needed)}

--- SUBMITTED EVIDENCE ---
{evidence_text}
--- END EVIDENCE ---

Return ONLY a JSON object with "verdict" and "reasoning" fields.""",
        config=types.GenerateContentConfig(
            system_instruction=EVIDENCE_SYSTEM,
            response_mime_type="application/json",
        )
    )

    raw = response.text.strip()
    
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"verdict": "fail", "reasoning": "Could not evaluate evidence."}

    # Validate verdict
    if result.get("verdict") not in ("pass", "partial", "fail", "stale"):
        result["verdict"] = "fail"

    return result


# ─── 3. Diff amendments ─────────────────────────────────────────────────

DIFF_SYSTEM = """You are a SEBI regulatory analyst comparing an amendment circular against existing obligations.

For each paragraph in the amendment, classify it as:
- "new": introduces a brand new requirement
- "changed": modifies an existing requirement
- "repealed": removes/replaces an existing requirement
- "no_change": purely administrative or restatement (SKIP these entirely from output)

For "changed" items, provide both the old and new plain_summary.

CRITICAL: 
1. Skip all "no_change" items — do NOT include them
2. Each plain_summary must be ONE sentence a non-lawyer understands in 5 seconds
3. Include effective_date and deadline if mentioned

Output a JSON object with:
- summary: A 1-2 sentence plain-English description of what changed overall
- changes: array of objects with fields:
  - change_type: "new" | "changed" | "repealed"
  - clause_ref: the clause reference
  - title: short title
  - old_plain_summary: previous version (null for "new")
  - new_plain_summary: new version (null for "repealed")
  - category: category key
  - applies_to: who this affects
  - what_to_do: action steps
  - how_often: frequency
  - effective_date: ISO date or null
  - deadline: ISO date or null
  - evidence_needed: array of evidence types
  - penalty_note: penalty description
  - confidence_score: 0.0-1.0"""


def diff_amendments(
    original_obligations: list[dict],
    amendment_text: str,
    amendment_ref: str,
    amendment_date: str,
) -> dict:
    """
    Compare amendment text against existing obligations.
    Returns {summary: str, changes: list[dict]}.
    """
    client = get_client()

    existing_summary = json.dumps([
        {"clause_ref": ob.get("clause_ref", ""), "title": ob.get("title", ""), 
         "plain_summary": ob.get("plain_summary", "")}
        for ob in original_obligations
    ], indent=2)

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""Compare this amendment against existing obligations.

AMENDMENT: {amendment_ref} (dated {amendment_date})

--- EXISTING OBLIGATIONS ---
{existing_summary}
--- END EXISTING ---

--- AMENDMENT TEXT ---
{amendment_text}
--- END AMENDMENT ---

Return ONLY a JSON object with "summary" and "changes" fields.""",
        config=types.GenerateContentConfig(
            system_instruction=DIFF_SYSTEM,
            response_mime_type="application/json",
        )
    )

    raw = response.text.strip()
    
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"summary": "Could not parse amendment.", "changes": []}

    return result


# ─── 4. Ask a question grounded in obligations ──────────────────────────

ASK_SYSTEM = """You are a SEBI compliance assistant for stock brokers. 
Answer questions ONLY based on the obligations provided. 
Always cite the specific clause reference in your answer.
Write in plain English — no jargon, no legalese.
If the question can't be answered from the provided obligations, say so clearly."""


def ask_question(question: str, obligations_context: list[dict]) -> str:
    """Answer a question grounded in ingested obligations."""
    client = get_client()

    context = json.dumps([
        {
            "clause_ref": ob.get("clause_ref", ""),
            "title": ob.get("title", ""),
            "plain_summary": ob.get("plain_summary", ""),
            "what_to_do": ob.get("what_to_do", ""),
            "category": ob.get("category", ""),
        }
        for ob in obligations_context
    ], indent=2)

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""OBLIGATIONS CONTEXT:
{context}

QUESTION: {question}""",
        config=types.GenerateContentConfig(
            system_instruction=ASK_SYSTEM,
        )
    )

    return response.text.strip()


# ─── 5. Generate a quiz question ────────────────────────────────────────

QUIZ_SYSTEM = """You are a SEBI compliance trainer for stock brokers.
Given an obligation, create a realistic scenario question that tests understanding.

RULES:
1. The scenario must be practical — something that could happen in a broker's office
2. Write in plain English, no jargon
3. The expected answer should be verifiable from the obligation's clause

Output a JSON object with:
- question: the scenario question (2-3 sentences)
- expected_answer: what a correct response should cover (1-2 sentences)
- clause_ref: the relevant clause"""


def generate_quiz(obligation: dict) -> dict:
    """Generate a scenario question from an obligation."""
    client = get_client()

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""Create a quiz question about this obligation:

TITLE: {obligation.get("title", "")}
CLAUSE: {obligation.get("clause_ref", "")}
SUMMARY: {obligation.get("plain_summary", "")}
WHAT TO DO: {obligation.get("what_to_do", "")}

Return ONLY a JSON object.""",
        config=types.GenerateContentConfig(
            system_instruction=QUIZ_SYSTEM,
            response_mime_type="application/json",
        )
    )

    raw = response.text.strip()
    
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "question": "Could not generate quiz question.",
            "expected_answer": "",
            "clause_ref": "",
        }


# ─── 6. Grade a quiz answer ─────────────────────────────────────────────

GRADE_SYSTEM = """You are a SEBI compliance trainer. Grade the user's answer 
to a scenario question. Be fair but thorough.

Output a JSON object with:
- verdict: "pass" or "fail"
- explanation: ONE sentence citing the real rule"""


def grade_quiz(
    question: str,
    expected_answer: str,
    user_answer: str,
    clause_ref: str,
) -> dict:
    """Grade a user's quiz answer."""
    client = get_client()

    response = client.models.generate_content(
        model=MODEL,
        contents=f"""QUESTION: {question}
EXPECTED ANSWER: {expected_answer}
CLAUSE: {clause_ref}

USER'S ANSWER: {user_answer}

Return ONLY a JSON object with "verdict" and "explanation".""",
        config=types.GenerateContentConfig(
            system_instruction=GRADE_SYSTEM,
            response_mime_type="application/json",
        )
    )

    raw = response.text.strip()
    
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"verdict": "fail", "explanation": "Could not grade answer."}
