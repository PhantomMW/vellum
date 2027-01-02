import functools
import re
import time
import streamlit as st

from src.core.config import get_api_key, MODEL_NAME

try:
    from google import genai as modern_genai
    from google.genai import types as modern_genai_types
    _USE_MODERN_SDK = True
except ImportError:
    modern_genai = None
    modern_genai_types = None
    _USE_MODERN_SDK = False
    import google.generativeai as legacy_genai

# Per-session sliding-window rate limit (protects shared server API quota from abuse)
RATE_LIMIT_MAX_CALLS = 30
RATE_LIMIT_WINDOW_SEC = 300.0  # 5 minutes

_SECRET_REDACT_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z\-_]{12,}"),
    re.compile(r"([?&](?:key|api_key|token)=)[^&\s'\"]+", flags=re.IGNORECASE),
    re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", flags=re.IGNORECASE),
)


def sanitize_error_text(text):
    """
    Strip any API keys, query tokens, or bearer secrets before logging or surfacing messages.
    """
    cleaned = str(text or "")
    for pat in _SECRET_REDACT_PATTERNS:
        if pat.groups:
            cleaned = pat.sub(r"\1[REDACTED]", cleaned)
        else:
            cleaned = pat.sub("[REDACTED_KEY]", cleaned)
    return cleaned


def _check_session_rate_limit():
    """
    Enforce a per-session sliding-window rate limit when using the shared server API key.
    Skipped cleanly if the user provides their own BYOK session key or outside Streamlit runtime.
    """
    try:
        custom_key = str(st.session_state.get("custom_gemini_api_key", "") or "").strip()
        if custom_key:
            return None  # User is using their own API key

        now = time.monotonic()
        timestamps = st.session_state.get("_ai_call_timestamps")
        if not isinstance(timestamps, list):
            timestamps = []

        cutoff = now - RATE_LIMIT_WINDOW_SEC
        timestamps = [t for t in timestamps if t > cutoff]

        if len(timestamps) >= RATE_LIMIT_MAX_CALLS:
            wait_sec = max(1, int(round(RATE_LIMIT_WINDOW_SEC - (now - timestamps[0]))))
            st.session_state["_ai_call_timestamps"] = timestamps
            return (
                f"⚠️ Rate limit reached ({RATE_LIMIT_MAX_CALLS} AI requests per 5 minutes).\n\n"
                f"Please wait ~{wait_sec}s or add your own Gemini API key under **API Configuration** in the sidebar."
            )

        timestamps.append(now)
        st.session_state["_ai_call_timestamps"] = timestamps
        return None
    except Exception:
        # Outside active Streamlit session (e.g. direct unit tests)
        return None


@functools.lru_cache(maxsize=16)
def _get_modern_client(api_key):
    http_opts = None
    if hasattr(modern_genai_types, "HttpOptions"):
        http_opts = modern_genai_types.HttpOptions(timeout=60_000)
    return modern_genai.Client(api_key=api_key, http_options=http_opts)


def _classify_error_message(err):
    lower = str(err).lower()

    if any(k in lower for k in ("429", "resource_exhausted", "quota", "rate limit")):
        return (
            "⚠️ Gemini API quota has been exceeded.\n\n"
            "Please wait a moment or provide another key under **API Configuration** in the sidebar."
        )
    if any(k in lower for k in ("401", "403", "api_key_invalid", "invalid api key", "permission", "unauthenticated")):
        return (
            "⚠️ Invalid or unauthorized Gemini API Key.\n\n"
            "Verify your key under **API Configuration** in the sidebar, `.env`, or Streamlit Secrets."
        )
    return None


def _is_transient_error(err):
    lower = str(err).lower()
    return any(k in lower for k in ("503", "504", "unavailable", "deadline", "timeout", "temporarily"))


def generate_ai_response(prompt, retries=3, json_mode=False):
    current_key = get_api_key()

    if not current_key:
        return (
            "⚠️ Gemini API Key is missing.\n\n"
            "Add your key under **API Configuration** in the sidebar, or set `GEMINI_API_KEY` "
            "in `.env` or `.streamlit/secrets.toml`."
        )

    rate_msg = _check_session_rate_limit()
    if rate_msg:
        return rate_msg

    for attempt in range(retries):
        try:
            if _USE_MODERN_SDK:
                client = _get_modern_client(current_key)
                cfg = (
                    modern_genai_types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2,
                    )
                    if json_mode else None
                )
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt,
                    config=cfg,
                )
            else:
                legacy_genai.configure(api_key=current_key)
                gen_cfg = (
                    {"response_mime_type": "application/json", "temperature": 0.2}
                    if json_mode else None
                )
                model = legacy_genai.GenerativeModel(MODEL_NAME, generation_config=gen_cfg)
                response = model.generate_content(prompt)

            text = getattr(response, "text", None)
            if not text:
                return "⚠️ Gemini returned an empty response. Please try again."
            return text

        except Exception as e:
            classified = _classify_error_message(e)
            if classified:
                return classified

            if _is_transient_error(e):
                if attempt < retries - 1:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                return (
                    "⚠️ Gemini service is temporarily unavailable.\n\n"
                    "Please try again in a few moments."
                )

            # Never leak raw exception messages (which may embed URLs, headers, or API keys) to the client
            return (
                f"⚠️ Unexpected AI service error ({type(e).__name__}).\n\n"
                "Please try again in a moment."
            )

    return "⚠️ Unable to reach Gemini AI after multiple attempts."
