import copy
import hashlib
import json
import streamlit as st
import plotly.graph_objects as go

from src.ui.theme import (
    configure_page,
    render_sidebar,
    render_header,
    upload_section,
)

from src.ui.components.icons import svg_icon
from src.ui.components.skills import render_skills
from src.ui.components.reviews import render_reviews
from src.ui.components.interview import render_interview
from src.ui.results import render_results

from src.services.analyzer import analyze_resume
from src.core.utils import (
    render_html,
    escape_html,
    format_html_text,
    safe_int,
    slugify_filename,
    MAX_CHAT_QUERY_CHARS,
    MAX_CHAT_MESSAGES,
)
from src.core.demo_data import DEMO_RESULT, DEMO_RESUME_TEXT, DEMO_JOB_TITLE, DEMO_JOB_DESCRIPTION

from src.services.cover_letter import generate_cover_letter
from src.services.rewrite import rewrite_resume
from src.services.linkedin_summary import generate_linkedin_summary
from src.services.resume_chat import ask_resume_ai
from src.services.career_advisor import generate_career_advice
from src.core.grounding import find_unverified_terms
from src.core.history import save_analysis, load_history, clear_history
from src.services.report import (
    generate_pdf,
    generate_cover_letter_pdf,
    generate_rewritten_resume_pdf,
    generate_interview_prep_pdf,
    build_career_kit_zip,
)

PLOTLY_CONFIG = {"displayModeBar": False}


# ==========================================
# Session-Scoped In-Memory Export Cache (Zero Cross-Session PII Retention)
# ==========================================

def _session_export_get_or_build(namespace, parts, builder):
    cache = st.session_state.setdefault("_session_export_cache", {})
    h = hashlib.sha256(namespace.encode("utf-8"))
    for p in parts:
        h.update(b"\x00")
        h.update(str(p or "").encode("utf-8"))
    key = h.hexdigest()
    if key in cache:
        return cache[key]
    data = builder()
    if len(cache) >= 12:
        cache.clear()
    cache[key] = data
    return data


def _cached_report_pdf(result_json, job_title):
    return _session_export_get_or_build(
        "report_pdf",
        (result_json, job_title),
        lambda: generate_pdf(json.loads(result_json), job_title),
    )


def _cached_cover_pdf(letter_text):
    return _session_export_get_or_build(
        "cover_pdf",
        (letter_text,),
        lambda: generate_cover_letter_pdf(letter_text),
    )


def _cached_rewrite_pdf(resume_text):
    return _session_export_get_or_build(
        "rewrite_pdf",
        (resume_text,),
        lambda: generate_rewritten_resume_pdf(resume_text),
    )


def _cached_interview_pdf(result_json, job_title, answers_json, evals_json):
    def _build():
        answers = {int(k): v for k, v in json.loads(answers_json).items()}
        evals = {int(k): v for k, v in json.loads(evals_json).items()}
        return generate_interview_prep_pdf(json.loads(result_json), job_title, answers, evals)

    return _session_export_get_or_build(
        "interview_pdf",
        (result_json, job_title, answers_json, evals_json),
        _build,
    )


def _cached_career_kit_zip(
    result_json,
    job_title,
    cover_letter,
    rewritten_resume,
    linkedin_summary,
    career_json,
    answers_json,
    evals_json,
):
    def _build():
        answers = {int(k): v for k, v in json.loads(answers_json).items()}
        evals = {int(k): v for k, v in json.loads(evals_json).items()}
        career = json.loads(career_json) if career_json else None
        return build_career_kit_zip(
            result=json.loads(result_json),
            job_title=job_title,
            cover_letter=cover_letter,
            rewritten_resume=rewritten_resume,
            linkedin_summary=linkedin_summary,
            career=career,
            interview_answers=answers,
            interview_evals=evals,
        )

    return _session_export_get_or_build(
        "career_kit_zip",
        (result_json, job_title, cover_letter, rewritten_resume, linkedin_summary, career_json, answers_json, evals_json),
        _build,
    )


# ==========================================
# Session State Initialization
# ==========================================

DEFAULT_STATES = {
    "active_page": "intake",
    "result": None,
    "previous_result": None,
    "resume_text": "",
    "job_title": "",
    "job_description": "",
    "cover_letter": "",
    "rewritten_resume": "",
    "linkedin_summary": "",
    "chat_messages": [],
    "career": None,
    "interview_evals": {},
    "interview_answers": {},
    "skill_bridge_output": None,
    "selected_rewrite_fixes": [],
    "simulated_ats_score": None,
    "is_demo": False,
    "show_api_override": False,
    "uploader_version": 0,
}

for key, value in DEFAULT_STATES.items():
    if key not in st.session_state:
        st.session_state[key] = copy.deepcopy(value)


# ==========================================
# Session Helpers
# ==========================================

def clear_generated_assets():
    st.session_state.cover_letter = ""
    st.session_state.rewritten_resume = ""
    st.session_state.linkedin_summary = ""
    st.session_state.chat_messages = []
    st.session_state.career = None
    st.session_state.interview_evals = {}
    st.session_state.interview_answers = {}
    st.session_state.skill_bridge_output = None
    st.session_state.selected_rewrite_fixes = []
    st.session_state.simulated_ats_score = None

    ephemeral_keys = [
        "cl_editor",
        "rw_editor",
        "rw_orig_view",
        "li_editor",
        "interview_selected_q",
        "skills_search_query",
        "skills_view_filter",
        "bridge_skill_select",
        "_session_export_cache",
    ]
    for k in ephemeral_keys:
        st.session_state.pop(k, None)

    for k in list(st.session_state.keys()):
        if str(k).startswith(("practice_answer_", "sim_check_")):
            st.session_state.pop(k, None)


def reset_analysis():
    st.session_state.result = None
    st.session_state.previous_result = None
    st.session_state.resume_text = ""
    st.session_state.job_title = ""
    st.session_state.job_description = ""
    st.session_state.is_demo = False
    clear_generated_assets()
    st.session_state.pop("_session_extract_cache", None)
    st.session_state.uploader_version = st.session_state.get("uploader_version", 0) + 1
    st.session_state.active_page = "intake"


def load_demo_audit():
    clear_generated_assets()
    st.session_state.previous_result = None
    st.session_state.result = copy.deepcopy(DEMO_RESULT)
    st.session_state.resume_text = DEMO_RESUME_TEXT
    st.session_state.job_title = DEMO_JOB_TITLE
    st.session_state.job_description = DEMO_JOB_DESCRIPTION
    st.session_state.is_demo = True
    st.session_state.active_page = "dashboard"


def _handle_ai_error(message):
    st.error(message)
    lower = str(message).lower()
    if any(k in lower for k in ("quota", "api key", "unauthorized")):
        st.session_state.show_api_override = True


def render_empty_audit_gate(workspace_name):
    render_html(
        f"""
        <div class="studio-card" style="padding: 36px 28px; text-align: center; max-width: 620px; margin: 20px auto;">
            <div style="width: 46px; height: 46px; border-radius: 12px; background: rgba(216,180,108,0.10); border: 1px solid rgba(216,180,108,0.28); display: inline-flex; align-items: center; justify-content: center; margin-bottom: 14px;">
                {svg_icon("upload", 20, "#D8B46C")}
            </div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 0 0 8px 0; color: #F4F4F5;">{escape_html(workspace_name)}</h3>
            <p style="font-size: 13.5px; color: #A1A1AA; margin: 0 0 8px 0; line-height: 1.6;">
                Run an audit on your resume first — or load the Interactive Demo to explore every feature immediately.
            </p>
        </div>
        """
    )
    _, col_a, col_b, _ = st.columns([1, 1.3, 1.3, 1])
    with col_a:
        if st.button("Go to Document Intake  →", type="primary", width="stretch", key=f"gate_intake_{workspace_name}"):
            st.session_state.active_page = "intake"
            st.rerun()
    with col_b:
        if st.button("Load Interactive Demo", width="stretch", key=f"gate_demo_{workspace_name}"):
            load_demo_audit()
            st.rerun()


# ==========================================
# Page Bootstrap
# ==========================================

configure_page()
render_sidebar(on_reset=reset_analysis)

page = st.session_state.get("active_page", "intake")


# ==========================================
# Workspace 1: Document Intake & Audit
# ==========================================

if page == "intake":
    render_header(on_load_demo=load_demo_audit)
    uploaded_file, extracted_text, job_title, job_description, analyze = upload_section()

    if analyze:
        if not extracted_text:
            st.error("Upload a readable PDF/DOCX resume or paste your resume text before running an audit.")
            st.stop()

        if not job_title or not job_title.strip():
            st.error("Enter a target job title (or select one of the Quick Role Presets above).")
            st.stop()

        with st.spinner("Calibrating ATS criteria, skill gaps, and executive dossier..."):
            result = analyze_resume(
                resume_text=extracted_text,
                job_title=job_title.strip(),
                job_description=(job_description or "").strip(),
            )

        if result.get("_error"):
            _handle_ai_error(result.get("_error_message", "Analysis failed. Please try again."))
            st.stop()

        clear_generated_assets()
        st.session_state.previous_result = None
        st.session_state.result = result
        st.session_state.resume_text = extracted_text
        st.session_state.job_title = job_title.strip()
        st.session_state.job_description = (job_description or "").strip()
        st.session_state.is_demo = False

        save_analysis(
            st.session_state.job_title,
            result,
            resume_text=st.session_state.resume_text,
            job_description=st.session_state.job_description,
        )
        st.session_state.active_page = "dashboard"
        st.rerun()


# ==========================================
# Workspace 2: Executive Dashboard
# ==========================================

elif page == "dashboard":
    if st.session_state.result is None:
        render_empty_audit_gate("Executive Dashboard")
    else:
        render_results(
            result=st.session_state.result,
            job_title=st.session_state.job_title,
            previous_result=st.session_state.previous_result,
        )


# ==========================================
# Workspace 3: Skills & X-Ray Lab
# ==========================================

elif page == "skills":
    if st.session_state.result is None:
        render_empty_audit_gate("Skills & X-Ray Lab")
    else:
        render_skills(
            result=st.session_state.result,
            resume_text=st.session_state.resume_text,
            job_title=st.session_state.job_title,
        )


# ==========================================
# Workspace 4: Section Audit
# ==========================================

elif page == "reviews":
    if st.session_state.result is None:
        render_empty_audit_gate("Section Audit")
    else:
        render_reviews(st.session_state.result)


# ==========================================
# Workspace 5: Interview Simulator
# ==========================================

elif page == "interview":
    if st.session_state.result is None:
        render_empty_audit_gate("Interview Simulator")
    else:
        render_interview(
            result=st.session_state.result,
            job_title=st.session_state.job_title,
            resume_text=st.session_state.resume_text,
        )


# ==========================================
# Workspace 6: Deliverables Studio + Complete Career Kit
# ==========================================

elif page == "deliverables":
    if st.session_state.result is None:
        render_empty_audit_gate("Deliverables Studio")
    else:
        role_slug = slugify_filename(st.session_state.job_title, fallback="Resume")
        result_key = json.dumps(st.session_state.result, sort_keys=True, default=str)
        answers_key = json.dumps({str(k): v for k, v in (st.session_state.interview_answers or {}).items()}, sort_keys=True)
        evals_key = json.dumps({str(k): v for k, v in (st.session_state.interview_evals or {}).items()}, sort_keys=True)
        career_key = json.dumps(st.session_state.career, sort_keys=True, default=str) if st.session_state.career else ""

        render_html(
            """
            <div style="margin-bottom: 14px;">
                <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">Deliverables Studio</div>
                <h3 style="font-size: 22px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Tailored Career Assets &amp; Complete Kit</h3>
            </div>
            """
        )

        # Complete Career Kit Bundle Banner
        kit_items = [
            ("Audit PDF", True),
            ("Interview Sheet", True),
            ("Cover Letter", bool(st.session_state.cover_letter)),
            ("ATS Rewrite", bool(st.session_state.rewritten_resume)),
            ("LinkedIn", bool(st.session_state.linkedin_summary)),
            ("Roadmap", bool(st.session_state.career)),
        ]
        kit_ready = sum(1 for _, ok in kit_items if ok)
        kit_pills = "".join(
            f'<span class="mono-label" style="font-size:10.5px; padding:3px 8px; border-radius:6px; '
            f'background:{"rgba(52,211,153,0.10)" if ok else "rgba(255,255,255,0.03)"}; '
            f'border:1px solid {"rgba(52,211,153,0.30)" if ok else "rgba(255,255,255,0.08)"}; '
            f'color:{"#6EE7B7" if ok else "#71717A"};">{"✓ " if ok else ""}{name}</span>'
            for name, ok in kit_items
        )

        kit_col_l, kit_col_r = st.columns([1.9, 1.1], gap="medium")
        with kit_col_l:
            render_html(
                f"""
                <div class="studio-card" style="padding: 16px 20px;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                        <span style="font-size: 14px; font-weight: 600; color: #F4F4F5;">Complete Career Kit Bundle</span>
                        <span class="mono-label" style="font-size: 11px; color: #D8B46C;">{kit_ready}/{len(kit_items)} ASSETS READY</span>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px;">{kit_pills}</div>
                </div>
                """
            )
        with kit_col_r:
            kit_zip_bytes = _cached_career_kit_zip(
                result_key,
                st.session_state.job_title,
                st.session_state.cover_letter,
                st.session_state.rewritten_resume,
                st.session_state.linkedin_summary,
                career_key,
                answers_key,
                evals_key,
            )
            render_html("<div style='height: 12px;'></div>")
            st.download_button(
                label="Career Kit (.zip)",
                data=kit_zip_bytes,
                file_name=f"Vellum_Career_Kit_{role_slug}.zip",
                mime="application/zip",
                width="stretch",
            )

        render_html("<div style='height: 12px;'></div>")

        has_source_resume = bool(st.session_state.resume_text and st.session_state.resume_text.strip())

        tab_report, tab_cover, tab_rewrite, tab_linkedin, tab_career = st.tabs([
            "PDF Dossiers",
            "Cover Letter",
            "Resume Rewrite",
            "LinkedIn",
            "Career Roadmap",
        ])

        # Tab 1: Executive & Interview Prep PDF Dossiers
        with tab_report:
            d1, d2 = st.columns(2, gap="medium")
            with d1:
                render_html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
                        {svg_icon("download", 17, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Executive Audit PDF</div>
                            <div style="font-size: 12.5px; color: #71717A;">Full 6-vector scorecard, skills matrix, section reviews, and questions.</div>
                        </div>
                    </div>
                    """
                )
                pdf_bytes = _cached_report_pdf(result_key, st.session_state.job_title)
                st.download_button(
                    label="Download Executive Report (PDF)",
                    data=pdf_bytes,
                    file_name=f"Vellum_Audit_{role_slug}.pdf",
                    mime="application/pdf",
                    width="stretch",
                )
            with d2:
                render_html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
                        {svg_icon("mic", 17, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Interview Prep Dossier</div>
                            <div style="font-size: 12.5px; color: #71717A;">Printable sheet with all 7 questions, your answers, scores &amp; STAR models.</div>
                        </div>
                    </div>
                    """
                )
                int_pdf_bytes = _cached_interview_pdf(result_key, st.session_state.job_title, answers_key, evals_key)
                st.download_button(
                    label="Download Interview Sheet (PDF)",
                    data=int_pdf_bytes,
                    file_name=f"Vellum_Interview_Prep_{role_slug}.pdf",
                    mime="application/pdf",
                    width="stretch",
                )

        # Tab 2: Cover Letter
        with tab_cover:
            c1, c2 = st.columns([1.7, 1.3])
            with c1:
                render_html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px;">
                        {svg_icon("mail", 17, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Tailored Cover Letter</div>
                            <div style="font-size: 13px; color: #71717A;">Choose your tone and synthesize a clean, recruiter-ready letter.</div>
                        </div>
                    </div>
                    """
                )
            with c2:
                cl_tone = st.selectbox(
                    "Cover letter tone",
                    ["Executive & Polished", "Technical & Direct", "Startup & High-Ownership"],
                    label_visibility="collapsed",
                    key="cover_letter_tone",
                )

            render_html("<div style='height: 10px;'></div>")
            if not has_source_resume:
                st.info("Upload or paste your resume in Document Intake to generate a tailored cover letter.")
            else:
                if st.button("Generate Cover Letter  →", type="primary", width="stretch", key="gen_cl_btn"):
                    with st.spinner("Drafting and verifying cover letter against your resume..."):
                        draft = generate_cover_letter(
                            st.session_state.resume_text,
                            st.session_state.job_title,
                            st.session_state.job_description,
                            tone=cl_tone,
                            missing_skills=st.session_state.result.get("missing_skills"),
                        )
                    if draft.startswith("⚠️"):
                        _handle_ai_error(draft)
                    else:
                        st.session_state.cover_letter = draft
                        st.session_state["cl_editor"] = draft

                if st.session_state.cover_letter:
                    if "cl_editor" not in st.session_state:
                        st.session_state["cl_editor"] = st.session_state.cover_letter

                    def _sync_cl():
                        st.session_state.cover_letter = st.session_state.get("cl_editor", "")

                    render_html("<div style='height: 10px;'></div>")
                    edited_cl = st.text_area(
                        "Cover Letter Draft (Editable)",
                        height=380,
                        key="cl_editor",
                        on_change=_sync_cl,
                    )
                    st.session_state.cover_letter = edited_cl
                    cl_flagged = find_unverified_terms(
                        edited_cl,
                        st.session_state.resume_text,
                        missing_skills=st.session_state.result.get("missing_skills"),
                        job_description=st.session_state.job_description,
                        ignore_bracketed=False,
                    )
                    if cl_flagged:
                        st.warning(
                            f"Unverified terms detected (not found in your resume): {', '.join(cl_flagged)}. "
                            "Confirm or remove them before sending."
                        )
                    else:
                        render_html(
                            f"""
                            <div style="display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px; margin: 4px 0 8px 0; background: rgba(52,211,153,0.08); border: 1px solid rgba(52,211,153,0.28); border-radius: 8px; font-size: 12px; color: #6EE7B7;">
                                {svg_icon("check_circle", 14, "#34D399")}
                                <span>Term &amp; Metric Check Passed — 0 unverified JD terms or metrics detected. Always review all facts before sending.</span>
                            </div>
                            """
                        )

                    with st.expander("Copy-Ready Plain Text"):
                        st.code(edited_cl, language="markdown")
                    cover_pdf_bytes = _cached_cover_pdf(edited_cl)
                    st.download_button(
                        label="Download Cover Letter (PDF)",
                        data=cover_pdf_bytes,
                        file_name=f"Vellum_Cover_Letter_{role_slug}.pdf",
                        mime="application/pdf",
                        width="stretch",
                    )

        # Tab 3: Resume Rewrite + Side-by-Side + 1-Click Re-Audit Proof Loop
        with tab_rewrite:
            r1, r2 = st.columns([1.7, 1.3])
            with r1:
                render_html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px;">
                        {svg_icon("pen", 17, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">ATS Resume Rewrite</div>
                            <div style="font-size: 13px; color: #71717A;">Reframe bullets with sharp impact metrics, compare side-by-side, and re-audit.</div>
                        </div>
                    </div>
                    """
                )
            with r2:
                rw_focus = st.selectbox(
                    "Optimization focus",
                    ["ATS & Impact Metrics", "Executive Leadership", "Technical Architecture"],
                    label_visibility="collapsed",
                    key="rewrite_focus",
                )

            selected_fixes = st.session_state.get("selected_rewrite_fixes") or []
            if selected_fixes:
                fixes_preview = "".join(
                    f'<div style="font-size:12.5px; color:#E4E4E7; margin-top:4px;">• {escape_html(fx)}</div>'
                    for fx in selected_fixes
                )
                render_html(
                    f"""
                    <div style="margin: 10px 0; padding: 12px 16px; background: rgba(216,180,108,0.08); border: 1px solid rgba(216,180,108,0.28); border-radius: 10px;">
                        <div class="mono-label" style="font-size: 10px; color: #D8B46C; text-transform: uppercase;">
                            {len(selected_fixes)} Simulator Fix{'es' if len(selected_fixes) != 1 else ''} Queued for Rewrite
                        </div>
                        {fixes_preview}
                    </div>
                    """
                )

            render_html("<div style='height: 10px;'></div>")
            if not has_source_resume:
                st.info("Upload or paste your resume in Document Intake to rewrite your CV.")
            else:
                if st.button("Rewrite & Optimize Resume  →", type="primary", width="stretch", key="gen_rw_btn"):
                    with st.spinner("Restructuring and verifying resume against your source facts..."):
                        draft = rewrite_resume(
                            st.session_state.resume_text,
                            st.session_state.job_title,
                            st.session_state.job_description,
                            focus=rw_focus,
                            priority_fixes=selected_fixes,
                            missing_skills=st.session_state.result.get("missing_skills"),
                        )
                    if draft.startswith("⚠️"):
                        _handle_ai_error(draft)
                    else:
                        st.session_state.rewritten_resume = draft
                        st.session_state["rw_editor"] = draft

                if st.session_state.rewritten_resume:
                    if "rw_editor" not in st.session_state:
                        st.session_state["rw_editor"] = st.session_state.rewritten_resume

                    def _sync_rw():
                        st.session_state.rewritten_resume = st.session_state.get("rw_editor", "")

                    render_html("<div style='height: 10px;'></div>")
                    compare_mode = st.toggle(
                        "Side-by-Side Comparison (Original vs. Optimized)",
                        value=True,
                        key="rw_compare",
                    )
                    if compare_mode:
                        orig_col, new_col = st.columns(2, gap="medium")
                        with orig_col:
                            st.text_area(
                                "Original Extracted Resume",
                                value=st.session_state.resume_text,
                                height=460,
                                disabled=True,
                                key="rw_orig_view",
                            )
                        with new_col:
                            edited_rw = st.text_area(
                                "Optimized Rewrite (Editable)",
                                height=460,
                                key="rw_editor",
                                on_change=_sync_rw,
                            )
                    else:
                        edited_rw = st.text_area(
                            "Optimized Rewrite (Editable)",
                            height=480,
                            key="rw_editor",
                            on_change=_sync_rw,
                        )
                    st.session_state.rewritten_resume = edited_rw
                    rw_flagged = find_unverified_terms(
                        edited_rw,
                        st.session_state.resume_text,
                        missing_skills=st.session_state.result.get("missing_skills"),
                        job_description=st.session_state.job_description,
                        ignore_bracketed=True,
                    )
                    if rw_flagged:
                        st.warning(
                            f"Unverified terms detected (not found in your source resume): {', '.join(rw_flagged)}. "
                            "Confirm or remove them before exporting."
                        )
                    else:
                        render_html(
                            f"""
                            <div style="display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px; margin: 4px 0 8px 0; background: rgba(52,211,153,0.08); border: 1px solid rgba(52,211,153,0.28); border-radius: 8px; font-size: 12px; color: #6EE7B7;">
                                {svg_icon("check_circle", 14, "#34D399")}
                                <span>Term &amp; Metric Check Passed — 0 unverified JD terms or metrics detected. Replace any [X%] placeholders with your real data.</span>
                            </div>
                            """
                        )

                    act_l, act_r = st.columns(2, gap="medium")
                    with act_l:
                        resume_pdf_bytes = _cached_rewrite_pdf(edited_rw)
                        st.download_button(
                            label="Download Rewritten Resume (PDF)",
                            data=resume_pdf_bytes,
                            file_name=f"Vellum_Resume_{role_slug}.pdf",
                            mime="application/pdf",
                            width="stretch",
                        )
                    with act_r:
                        if st.button("Re-Audit Rewritten Resume  →", type="primary", width="stretch", key="reaudit_rw_btn"):
                            with st.spinner("Re-auditing your optimized resume to measure real score lift..."):
                                new_res = analyze_resume(
                                    resume_text=edited_rw,
                                    job_title=st.session_state.job_title,
                                    job_description=st.session_state.job_description,
                                )
                            if new_res.get("_error"):
                                _handle_ai_error(new_res.get("_error_message", "Re-audit failed."))
                            else:
                                st.session_state.previous_result = copy.deepcopy(st.session_state.result)
                                st.session_state.result = new_res
                                st.session_state.resume_text = edited_rw
                                st.session_state.is_demo = False
                                st.session_state.simulated_ats_score = None
                                st.session_state.selected_rewrite_fixes = []
                                for k in list(st.session_state.keys()):
                                    if str(k).startswith("sim_check_"):
                                        st.session_state.pop(k, None)
                                save_analysis(
                                    f"{st.session_state.job_title} (Optimized)",
                                    new_res,
                                    resume_text=edited_rw,
                                    job_description=st.session_state.job_description,
                                )
                                st.session_state.active_page = "dashboard"
                                st.rerun()

        # Tab 4: LinkedIn Summary
        with tab_linkedin:
            l1, l2 = st.columns([1.7, 1.3])
            with l1:
                render_html(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px;">
                        {svg_icon("briefcase", 17, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">LinkedIn Positioning Summary</div>
                            <div style="font-size: 13px; color: #71717A;">Craft a recruiter-ready About section tailored to your target role.</div>
                        </div>
                    </div>
                    """
                )
            with l2:
                li_tone = st.selectbox(
                    "LinkedIn tone",
                    ["Executive & Approachable", "Builder & Technical", "Story-Driven"],
                    label_visibility="collapsed",
                    key="linkedin_tone",
                )

            render_html("<div style='height: 10px;'></div>")
            if not has_source_resume:
                st.info("Upload or paste your resume in Document Intake to generate a LinkedIn summary.")
            else:
                if st.button("Generate LinkedIn Summary  →", type="primary", width="stretch", key="gen_li_btn"):
                    with st.spinner("Writing and verifying LinkedIn summary..."):
                        draft = generate_linkedin_summary(
                            st.session_state.resume_text,
                            st.session_state.job_title,
                            tone=li_tone,
                            job_description=st.session_state.job_description,
                            missing_skills=st.session_state.result.get("missing_skills"),
                        )
                    if draft.startswith("⚠️"):
                        _handle_ai_error(draft)
                    else:
                        st.session_state.linkedin_summary = draft
                        st.session_state["li_editor"] = draft

                if st.session_state.linkedin_summary:
                    if "li_editor" not in st.session_state:
                        st.session_state["li_editor"] = st.session_state.linkedin_summary

                    def _sync_li():
                        st.session_state.linkedin_summary = st.session_state.get("li_editor", "")

                    render_html("<div style='height: 10px;'></div>")
                    edited_li = st.text_area(
                        "LinkedIn About Section (Editable)",
                        height=280,
                        key="li_editor",
                        on_change=_sync_li,
                    )
                    st.session_state.linkedin_summary = edited_li
                    li_flagged = find_unverified_terms(
                        edited_li,
                        st.session_state.resume_text,
                        missing_skills=st.session_state.result.get("missing_skills"),
                        job_description=st.session_state.job_description,
                        ignore_bracketed=False,
                    )
                    if li_flagged:
                        st.warning(
                            f"Unverified terms detected (not found in your resume): {', '.join(li_flagged)}. "
                            "Confirm or remove them before posting."
                        )
                    else:
                        render_html(
                            f"""
                            <div style="display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px; margin: 4px 0 8px 0; background: rgba(52,211,153,0.08); border: 1px solid rgba(52,211,153,0.28); border-radius: 8px; font-size: 12px; color: #6EE7B7;">
                                {svg_icon("check_circle", 14, "#34D399")}
                                <span>Term &amp; Metric Check Passed — 0 unverified JD terms or metrics detected. Always review before posting.</span>
                            </div>
                            """
                        )
                    with st.expander("Copy-Ready Text"):
                        st.code(edited_li, language="markdown")

        # Tab 5: Career Roadmap
        with tab_career:
            render_html(
                f"""
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
                    {svg_icon("compass", 17, "#D8B46C")}
                    <div>
                        <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Strategic Career Trajectory</div>
                        <div style="font-size: 13px; color: #71717A;">Map your next promotion milestone, priority technical skills, and certifications.</div>
                    </div>
                </div>
                """
            )
            if not has_source_resume:
                st.info("Upload or paste your resume in Document Intake to build your career roadmap.")
            else:
                if st.button("Build Career Roadmap  →", type="primary", width="stretch", key="gen_career_btn"):
                    with st.spinner("Synthesizing career trajectory..."):
                        career_res = generate_career_advice(
                            st.session_state.resume_text,
                            st.session_state.job_title,
                            st.session_state.job_description,
                        )
                    if career_res.get("_error"):
                        _handle_ai_error(career_res.get("_error_message", "Unable to generate career advice."))
                    else:
                        st.session_state.career = career_res

                if st.session_state.career and not st.session_state.career.get("_error"):
                    career = st.session_state.career
                    render_html("<div style='height: 12px;'></div>")
                    col1, col2 = st.columns(2, gap="medium")
                    with col1:
                        render_html(
                            f"""
                            <div class="studio-card" style="padding: 18px 20px;">
                                <div class="mono-label" style="font-size: 10.5px; color: #71717A; text-transform: uppercase;">Current Standing</div>
                                <div style="font-size: 20px; font-weight: 600; color: #F4F4F5; margin-top: 6px;">{escape_html(career.get('career_level', 'Professional'))}</div>
                            </div>
                            """
                        )
                    with col2:
                        render_html(
                            f"""
                            <div class="studio-card" style="padding: 18px 20px; border-color: rgba(216,180,108,0.28);">
                                <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase;">Next Milestone</div>
                                <div style="font-size: 20px; font-weight: 600; color: #F4F4F5; margin-top: 6px;">{escape_html(career.get('next_role', 'Lead Role'))}</div>
                            </div>
                            """
                        )

                    render_html("<div style='height: 12px;'></div>")
                    col_s1, col_s2 = st.columns(2, gap="medium")
                    with col_s1:
                        skills_html = "".join(
                            f'<div style="padding: 8px 12px; background: rgba(216,180,108,0.08); border: 1px solid rgba(216,180,108,0.22); border-radius: 8px; margin-bottom: 7px; font-size: 13px; color: #E5C585;">{escape_html(s)}</div>'
                            for s in (career.get("skills_to_learn") or [])
                        ) or "<div style='font-size:13px; color:#71717A;'>No additional skills suggested.</div>"
                        render_html(
                            f'<div class="studio-card" style="padding: 18px 20px; height: 100%;"><div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Priority Skills to Master</div>{skills_html}</div>'
                        )
                    with col_s2:
                        certs_html = "".join(
                            f'<div style="padding: 8px 12px; background: rgba(52,211,153,0.07); border: 1px solid rgba(52,211,153,0.22); border-radius: 8px; margin-bottom: 7px; font-size: 13px; color: #6EE7B7;">{escape_html(c)}</div>'
                            for c in (career.get("recommended_certifications") or [])
                        ) or "<div style='font-size:13px; color:#71717A;'>No certifications suggested.</div>"
                        render_html(
                            f'<div class="studio-card" style="padding: 18px 20px; height: 100%;"><div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Recommended Certifications</div>{certs_html}</div>'
                        )

                    roadmap_steps = career.get("learning_roadmap") or []
                    if roadmap_steps:
                        render_html("<div style='height: 12px;'></div>")
                        steps_html = "".join(
                            f'<div style="padding: 10px 14px; background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; margin-bottom: 7px; font-size: 13.5px; color: #E4E4E7; display: flex; align-items: flex-start; gap: 12px;">'
                            f'<span class="mono-label" style="font-size: 11px; color: #D8B46C; background: rgba(216,180,108,0.12); border: 1px solid rgba(216,180,108,0.28); padding: 2px 7px; border-radius: 6px;">{idx:02d}</span>'
                            f'<span>{format_html_text(step)}</span></div>'
                            for idx, step in enumerate(roadmap_steps, start=1)
                        )
                        render_html(
                            f'<div class="studio-card" style="padding: 20px 22px;"><div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Execution Roadmap</div>{steps_html}</div>'
                        )

                    if career.get("career_advice"):
                        render_html("<div style='height: 12px;'></div>")
                        render_html(
                            f'<div class="studio-card" style="padding: 18px 22px; border-color: rgba(216,180,108,0.25);">'
                            f'<div style="font-size: 13.5px; font-weight: 600; color: #E5C585; margin-bottom: 6px;">Advisor Note</div>'
                            f'<div style="font-size: 14px; line-height: 1.7; color: #D4D4D8;">{format_html_text(career.get("career_advice"))}</div></div>'
                        )


# ==========================================
# Workspace 7: Multi-Turn Resume Copilot (Audit-Aware!)
# ==========================================

elif page == "copilot":
    if st.session_state.result is None:
        render_empty_audit_gate("Resume Copilot")
    elif not (st.session_state.resume_text and st.session_state.resume_text.strip()):
        st.info("Upload or paste your resume in Document Intake to start chatting with Resume Copilot.")
    else:
        hdr_l, hdr_r = st.columns([3, 1])
        with hdr_l:
            render_html(
                """
                <div style="margin-bottom: 10px;">
                    <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">Resume Copilot</div>
                    <h3 style="font-size: 22px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Interactive Career Advisor</h3>
                </div>
                """
            )
        with hdr_r:
            if st.session_state.chat_messages:
                if st.button("Clear Conversation", key="clear_chat_btn", width="stretch"):
                    st.session_state.chat_messages = []
                    st.rerun()

        # Concise starter prompts (zero ellipsis truncation)
        starters = [
            "Fix my weakest resume bullet",
            "Top 3 ATS red flags to fix",
            "Write a 30-second elevator pitch",
            "Address my missing skills in interviews",
        ]

        pending_prompt = None
        if not st.session_state.chat_messages:
            render_html(
                """
                <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em; margin: 8px 0 8px 2px;">
                    Suggested Prompts
                </div>
                """
            )
            sc1, sc2 = st.columns(2)
            for idx, sp in enumerate(starters):
                with (sc1 if idx % 2 == 0 else sc2):
                    if st.button(sp, key=f"starter_prompt_{idx}", width="stretch"):
                        pending_prompt = sp

        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        typed_prompt = st.chat_input(
            "Ask anything about your resume, framing, or interview strategy...",
            max_chars=MAX_CHAT_QUERY_CHARS,
        )
        user_query = (pending_prompt or typed_prompt or "").strip()[:MAX_CHAT_QUERY_CHARS]

        if user_query:
            with st.chat_message("user"):
                st.markdown(user_query)

            with st.chat_message("assistant"):
                with st.spinner("Analyzing your profile..."):
                    reply = ask_resume_ai(
                        st.session_state.resume_text,
                        st.session_state.job_title,
                        st.session_state.job_description,
                        user_query,
                        chat_history=st.session_state.chat_messages,
                        audit_result=st.session_state.result,
                    )
                if reply.startswith("⚠️"):
                    _handle_ai_error(reply)
                else:
                    st.session_state.chat_messages.append({"role": "user", "content": user_query})
                    st.session_state.chat_messages.append({"role": "assistant", "content": reply})
                    if len(st.session_state.chat_messages) > MAX_CHAT_MESSAGES:
                        st.session_state.chat_messages = st.session_state.chat_messages[-MAX_CHAT_MESSAGES:]
                    st.rerun()


# ==========================================
# Workspace 8: Interactive Session History Vault
# ==========================================

elif page == "history":
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">History Vault</div>
            <h3 style="font-size: 22px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Score Progression &amp; Session Audits</h3>
        </div>
        """
    )

    history = load_history()
    if history:
        if len(history) >= 2:
            labels = [f"#{i+1} {str(h.get('job', 'Role'))[:14]}" for i, h in enumerate(history)]
            ats_vals = [safe_int(h.get("ats", 0)) for h in history]
            res_vals = [safe_int(h.get("resume", 0)) for h in history]
            match_vals = [safe_int(h.get("job_match", 0)) for h in history]

            trend = go.Figure()
            trend.add_trace(
                go.Scatter(
                    x=labels, y=ats_vals, mode="lines+markers", name="ATS Score",
                    line=dict(color="#D8B46C", width=2.5), marker=dict(size=7, color="#F4EFE6"),
                )
            )
            trend.add_trace(
                go.Scatter(
                    x=labels, y=res_vals, mode="lines+markers", name="Resume Quality",
                    line=dict(color="#34D399", width=2.5), marker=dict(size=7, color="#6EE7B7"),
                )
            )
            trend.add_trace(
                go.Scatter(
                    x=labels, y=match_vals, mode="lines+markers", name="Job Match",
                    line=dict(color="#60A5FA", width=2, dash="dot"), marker=dict(size=6, color="#93C5FD"),
                )
            )
            trend.update_layout(
                title=dict(text="<b>Audit Score Progression</b>", font=dict(family="Inter, sans-serif", size=15, color="#F4F4F5"), x=0.02, xanchor="left", y=0.95),
                paper_bgcolor="#111114",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, sans-serif", size=12, color="#A1A1AA"),
                height=340,
                margin=dict(l=28, r=28, t=72, b=36),
                yaxis=dict(range=[0, 105], showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
                xaxis=dict(showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
            )
            st.plotly_chart(trend, width="stretch", config=PLOTLY_CONFIG)
        else:
            only = history[0]
            h1, h2, h3 = st.columns(3)
            h1.metric("Latest ATS", f"{safe_int(only.get('ats', 0))}%")
            h2.metric("Resume Quality", f"{safe_int(only.get('resume', 0))}%")
            h3.metric("Job Match", f"{safe_int(only.get('job_match', 0))}%")
            st.caption("Run another audit or click 'Re-Audit Rewritten Resume' in Deliverables Studio to plot your score progression curve.")

        render_html("<div style='height: 10px;'></div>")

        for rev_idx, item in enumerate(reversed(history)):
            ts = f" · {item['timestamp']}" if item.get("timestamp") else ""
            with st.expander(
                f"{item.get('job', 'Position')}  —  ATS {safe_int(item.get('ats', 0))}% · Resume {safe_int(item.get('resume', 0))}%{ts}"
            ):
                col_meta, col_act = st.columns([3, 1])
                with col_meta:
                    st.markdown(
                        f"- **ATS Score:** `{safe_int(item.get('ats', 0))}%`\n"
                        f"- **Resume Quality:** `{safe_int(item.get('resume', 0))}%`\n"
                        f"- **Job Match:** `{safe_int(item.get('job_match', 0))}%`\n"
                        f"- **Hiring Verdict:** `{item.get('decision', 'N/A')}`"
                    )
                with col_act:
                    if isinstance(item.get("snapshot"), dict):
                        if st.button("Open Snapshot  →", key=f"load_snap_{rev_idx}", width="stretch"):
                            clear_generated_assets()
                            st.session_state.previous_result = None
                            st.session_state.result = copy.deepcopy(item["snapshot"])
                            st.session_state.job_title = item.get("job", "Saved Audit")
                            st.session_state.resume_text = item.get("resume_text", "")
                            st.session_state.job_description = item.get("job_description", "")
                            st.session_state.is_demo = False
                            st.session_state.active_page = "dashboard"
                            st.rerun()
                    else:
                        st.caption("Snapshot unavailable")

        st.caption("History is stored privately in your browser session and never shared across users.")
        render_html("<div style='height: 8px;'></div>")
        if st.button("Clear History Vault", width="stretch", key="clear_vault_btn"):
            clear_history()
            st.rerun()
    else:
        render_empty_audit_gate("History Vault")
