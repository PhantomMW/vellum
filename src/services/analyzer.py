import copy
import json

from src.services.prompts import resume_analysis_prompt
from src.core.gemini_client import generate_ai_response
from src.core.utils import extract_json_object, safe_int, MAX_RESUME_CHARS, MAX_JD_CHARS

DEFAULT_RESPONSE = {
    "ats_score": 0,
    "resume_score": 0,
    "job_match": 0,
    "grammar_score": 0,
    "formatting_score": 0,
    "keyword_score": 0,

    "career_level": "Not Available",
    "industry_fit": "Not Available",

    "summary": "",

    "hard_skills": [],
    "soft_skills": [],

    "strengths": [],
    "weaknesses": [],
    "matched_skills": [],
    "missing_skills": [],
    "improvements": [],

    "experience_review": "",
    "education_review": "",
    "projects_review": "",
    "certifications_review": "",

    "overall_recommendation": "",

    "hiring_decision": "Needs Improvement",
    "hiring_reason": "",

    "interview_questions": []
}

SCORE_KEYS = (
    "ats_score",
    "resume_score",
    "job_match",
    "grammar_score",
    "formatting_score",
    "keyword_score",
)

LIST_KEYS = (
    "hard_skills",
    "soft_skills",
    "strengths",
    "weaknesses",
    "matched_skills",
    "missing_skills",
    "improvements",
    "interview_questions",
)


def _to_str_list(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if item is not None and str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _sanitize_result(raw):
    sanitized = copy.deepcopy(DEFAULT_RESPONSE)
    if not isinstance(raw, dict):
        return sanitized

    for key in DEFAULT_RESPONSE:
        if key not in raw or raw[key] is None:
            continue
        if key in SCORE_KEYS:
            sanitized[key] = safe_int(raw[key])
        elif key in LIST_KEYS:
            sanitized[key] = _to_str_list(raw[key])
        else:
            val = str(raw[key]).strip()
            if val:
                sanitized[key] = val

    return sanitized


def _error_result(message, recommendation=""):
    err = copy.deepcopy(DEFAULT_RESPONSE)
    err["_error"] = True
    err["_error_message"] = message
    err["summary"] = message
    err["overall_recommendation"] = recommendation or message
    return err


def analyze_resume(resume_text, job_title, job_description):
    prompt = resume_analysis_prompt(
        (resume_text or "")[:MAX_RESUME_CHARS],
        job_title,
        (job_description or "")[:MAX_JD_CHARS],
    )

    try:
        response = generate_ai_response(prompt, json_mode=True)

        if response.startswith("⚠️"):
            return _error_result(
                response,
                "The AI service returned an error. Please check your API key or try again."
            )

        parsed = extract_json_object(response)
        return _sanitize_result(parsed)

    except (json.JSONDecodeError, ValueError):
        return _error_result(
            "⚠️ Failed to parse the AI analysis response as valid JSON. Please retry.",
            "The AI returned a malformed response. Retry to regenerate."
        )

    except Exception as e:
        return _error_result(
            f"⚠️ Unexpected error occurred while analyzing the resume ({type(e).__name__}). Please retry.",
            "Please retry or verify your input file."
        )
