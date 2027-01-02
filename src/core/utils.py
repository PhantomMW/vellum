import html
import json
import re
import textwrap
import streamlit as st


MAX_RESUME_CHARS = 25000
MAX_JD_CHARS = 12000
MAX_JOB_TITLE_CHARS = 150
MAX_CHAT_QUERY_CHARS = 2000
MAX_INTERVIEW_ANSWER_CHARS = 6000
MAX_CHAT_MESSAGES = 40

WEAK_PHRASES = (
    "responsible for",
    "duties included",
    "helped with",
    "worked on",
    "assisted in",
    "assisted with",
    "tasked with",
    "participated in",
    "involved in",
    "various tasks",
)


def safe_int(value, default=0, min_val=0, max_val=100):
    """
    Safely coerce numeric values (int, float, '85%', None, bool) into a clamped int.
    """
    if isinstance(value, bool) or value is None:
        return default
    if isinstance(value, (int, float)):
        return max(min_val, min(max_val, int(round(value))))
    if isinstance(value, str):
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        if match:
            return max(min_val, min(max_val, int(round(float(match.group())))))
    return default


def compute_overall_score(result):
    """
    Compute the unified 6-vector overall benchmark score (0-100).
    """
    if not isinstance(result, dict):
        return 0
    scores = [
        safe_int(result.get("ats_score", 0)),
        safe_int(result.get("resume_score", 0)),
        safe_int(result.get("job_match", 0)),
        safe_int(result.get("grammar_score", 0)),
        safe_int(result.get("formatting_score", 0)),
        safe_int(result.get("keyword_score", 0)),
    ]
    return round(sum(scores) / 6)


def score_tier(score):
    """
    Unified color + tier label across Sidebar, Hero Ring, Metric Cards, and Charts.
    """
    val = safe_int(score)
    if val >= 85:
        return "#34D399", "Strong"
    if val >= 70:
        return "#60A5FA", "Competitive"
    if val >= 50:
        return "#D8B46C", "Fair"
    return "#F87171", "Needs Work"


def slugify_filename(text, fallback="Resume"):
    """
    Create a clean, filesystem-safe filename slug from a job title.
    """
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", str(text or "")).strip("_")
    return (cleaned[:48] or fallback)


def clean_text(text):
    """
    Clean extracted resume text while preserving meaningful line structure.
    """
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def escape_html(text):
    if text is None:
        return ""
    return html.escape(str(text), quote=True)


def wrap_untrusted_xml(tag, text):
    """
    Wrap untrusted user/document input in explicit XML data tags, neutralizing any
    embedded closing tag so user text cannot break out of the data boundary.
    """
    raw = str(text or "")
    safe_close = re.compile(rf"</\s*{re.escape(tag)}\s*>", flags=re.IGNORECASE)
    neutralized = safe_close.sub(f"[/{tag}]", raw)
    return f"<{tag}>\n{neutralized}\n</{tag}>"


def format_html_text(text):
    if text is None:
        return ""
    escaped = html.escape(str(text), quote=True)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b style='color:#FFFFFF;'>\1</b>", escaped)
    return escaped.replace("\n", "<br>")


def extract_json_object(text):
    """
    Robustly extract and parse a JSON object (dict) from an LLM response.
    """
    if not text or not isinstance(text, str):
        raise ValueError("Empty AI response.")

    cleaned = text.strip()
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.IGNORECASE | re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]

    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Expected a JSON object from AI response.")
    return parsed


def inject_css(css_str):
    cleaned = "\n".join(line.lstrip() for line in css_str.splitlines()).strip()
    st.markdown(cleaned, unsafe_allow_html=True)


def _metric_regex():
    return (
        r"(?:[$€£]\s*\d[\d,]*(?:\.\d+)?\s*[kmb]?\b"
        r"|\b(?!19\d\d\b|20\d\d\b)\d[\d,]*(?:\.\d+)?\s*(?:%|\+|x\b|ms\b|μs\b|khz\b|mhz\b|ghz\b|gb\b|mb\b|tb\b|k\b|m\b|sec\b|hrs\b|users\b|clients\b)"
        r"|\b\d+(?:\.\d+)?us\b)"
    )


def extract_resume_signals(text):
    """
    Fast, local (zero-API) pre-scan of resume text with accurate contact, section, and metric detection.
    """
    if not text:
        return {
            "words": 0,
            "lines": 0,
            "read_min": 0,
            "has_email": False,
            "has_phone": False,
            "has_linkedin": False,
            "has_github": False,
            "sections": [],
            "metrics_count": 0,
        }

    lower = text.lower()
    words = len(re.findall(r"\b\w+\b", text))
    non_empty_lines = [line.strip() for line in text.splitlines() if line.strip()]
    read_min = max(1, round(words / 220))

    has_email = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text))

    text_no_years = re.sub(r"\b(?:19|20)\d{2}\s*[-–—]\s*(?:(?:19|20)\d{2}|present|current)\b", " ", lower)
    phone_candidates = re.findall(r"(?:\+?\d[\d\s\-().]{8,}\d)", text_no_years)
    has_phone = any(len(re.sub(r"\D", "", p)) >= 10 for p in phone_candidates)

    has_linkedin = "linkedin.com" in lower
    has_github = "github.com" in lower

    section_keywords = {
        "Summary": ("summary", "profile", "objective", "about me"),
        "Experience": ("experience", "employment", "work history", "career history"),
        "Education": ("education", "academic", "qualifications"),
        "Skills": ("skills", "technologies", "competencies", "tech stack"),
        "Projects": ("projects", "portfolio"),
        "Certifications": ("certifications", "certificates", "licenses"),
    }
    heading_lines = [
        re.sub(r"[^a-z\s]", " ", ln.lower()).strip()
        for ln in non_empty_lines
        if len(ln.split()) <= 5
    ]
    sections = [
        name for name, kws in section_keywords.items()
        if any(any(re.search(rf"\b{re.escape(kw)}\b", hl) for kw in kws) for hl in heading_lines)
    ]

    metrics_count = len(re.findall(_metric_regex(), lower))

    return {
        "words": words,
        "lines": len(non_empty_lines),
        "read_min": read_min,
        "has_email": has_email,
        "has_phone": has_phone,
        "has_linkedin": has_linkedin,
        "has_github": has_github,
        "sections": sections,
        "metrics_count": metrics_count,
    }


def _split_atomic_skills(skills):
    """
    Split compound skill labels like 'C / C++17' or 'SPI / I2C / UART' into searchable atomic tokens.
    """
    tokens = []
    seen = set()
    for raw in (skills or []):
        parts = re.split(r"[/,()|]+", str(raw))
        for part in parts:
            t = part.strip()
            if len(t) >= 2 and t.lower() not in seen:
                seen.add(t.lower())
                tokens.append(t)
    # Longest first so 'C++17' matches before 'C++'
    tokens.sort(key=len, reverse=True)
    return tokens


def build_resume_xray(resume_text, matched_skills, show_skills=True, show_metrics=True, show_weak=True):
    """
    Build an HTML-safe annotated X-Ray view of the user's resume text + diagnostics:
    - Sage green spans for matched keywords
    - Champagne gold spans for quantified metrics
    - Coral rose underlines for weak passive phrases
    - Section provenance detection (skills listed ONLY in Skills section and never proven in Experience/Projects)
    """
    if not resume_text:
        return "", {"skill_hits": 0, "metric_hits": 0, "weak_hits": 0, "skills_only": []}

    atomic_skills = _split_atomic_skills(matched_skills)
    raw = str(resume_text)

    # Collect non-overlapping match spans on raw text
    spans = []  # (start, end, kind)

    def _add_matches(pattern, kind, flags=re.IGNORECASE):
        for m in re.finditer(pattern, raw, flags=flags):
            if m.start() < m.end():
                spans.append((m.start(), m.end(), kind))

    if show_weak:
        weak_pat = r"\b(?:" + "|".join(re.escape(w) for w in WEAK_PHRASES) + r")\b"
        _add_matches(weak_pat, "weak")

    if show_skills and atomic_skills:
        skill_parts = []
        for tok in atomic_skills:
            esc = re.escape(tok)
            prefix = r"\b" if tok[0].isalnum() else r"(?<!\w)"
            suffix = r"\b" if tok[-1].isalnum() else r"(?!\w)"
            skill_parts.append(f"{prefix}{esc}{suffix}")
        _add_matches("|".join(skill_parts), "skill")

    if show_metrics:
        _add_matches(_metric_regex(), "metric")

    # Resolve overlaps greedily (start ascending, longer span first, priority weak > skill > metric)
    priority = {"weak": 0, "skill": 1, "metric": 2}
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0]), priority.get(s[2], 9)))

    accepted = []
    last_end = 0
    counts = {"skill_hits": 0, "metric_hits": 0, "weak_hits": 0}
    for start, end, kind in spans:
        if start >= last_end:
            accepted.append((start, end, kind))
            last_end = end
            counts[f"{kind}_hits"] += 1

    # Assemble safely escaped HTML
    out = []
    cursor = 0
    cls_map = {"skill": "xray-skill", "metric": "xray-metric", "weak": "xray-weak"}
    for start, end, kind in accepted:
        if start > cursor:
            out.append(html.escape(raw[cursor:start], quote=True))
        seg = html.escape(raw[start:end], quote=True)
        out.append(f'<span class="{cls_map[kind]}">{seg}</span>')
        cursor = end
    if cursor < len(raw):
        out.append(html.escape(raw[cursor:], quote=True))

    annotated_html = "".join(out).replace("\n", "<br>")

    # Section provenance check: detect skills present in SKILLS block but absent in Experience/Projects
    lower_lines = raw.splitlines()
    exp_proj_lines = []
    skills_lines = []
    current_sec = "other"
    for ln in lower_lines:
        stripped = re.sub(r"[^a-z\s]", " ", ln.lower()).strip()
        if len(ln.split()) <= 5:
            if any(k in stripped for k in ("experience", "employment", "work history", "projects", "portfolio")):
                current_sec = "proof"
                continue
            if any(k in stripped for k in ("skills", "technologies", "tech stack", "competencies")):
                current_sec = "skills"
                continue
            if any(k in stripped for k in ("education", "certifications", "summary", "profile")):
                current_sec = "other"
                continue
        if current_sec == "proof":
            exp_proj_lines.append(ln.lower())
        elif current_sec == "skills":
            skills_lines.append(ln.lower())

    proof_blob = "\n".join(exp_proj_lines)
    skills_blob = "\n".join(skills_lines)
    skills_only = []
    if proof_blob and skills_blob:
        for tok in atomic_skills:
            t_low = tok.lower()
            if t_low in skills_blob and t_low not in proof_blob:
                skills_only.append(tok)

    counts["skills_only"] = skills_only[:8]
    return annotated_html, counts


def render_html(html_str):
    lines = [line.strip() for line in textwrap.dedent(html_str).splitlines() if line.strip()]
    compact = "\n".join(lines)
    st.markdown(compact, unsafe_allow_html=True)
