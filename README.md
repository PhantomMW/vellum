<div align="center">

<img src="assets/readme/hero-3d.svg" alt="Vellum — 3D Executive Career & ATS Intelligence Studio" width="100%" />

<br/><br/>

[![Live App](https://img.shields.io/badge/LIVE%20STUDIO-vellum--cv.streamlit.app-D8B46C?style=for-the-badge&logo=streamlit&logoColor=09090B&labelColor=18181B)](https://vellum-cv.streamlit.app/)
[![CI Status](https://img.shields.io/github/actions/workflow/status/PhantomMW/Vellum/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=D8B46C&label=CI%20TESTS%20(20)&labelColor=18181B&color=34D399)](https://github.com/PhantomMW/Vellum/actions)
[![Security](https://img.shields.io/badge/SECURITY-HARDENED-34D399?style=for-the-badge&logo=shield&logoColor=09090B&labelColor=18181B)](#-security--defense-in-depth-hardening)
[![Release](https://img.shields.io/badge/RELEASE-v2.0.0-D8B46C?style=for-the-badge&logo=github&logoColor=D8B46C&labelColor=18181B)](https://github.com/PhantomMW/Vellum/releases)
[![Python](https://img.shields.io/badge/PYTHON-3.10%2B-60A5FA?style=for-the-badge&logo=python&logoColor=D8B46C&labelColor=18181B)](https://www.python.org/)
[![Google GenAI](https://img.shields.io/badge/GOOGLE-GENAI%20SDK-D8B46C?style=for-the-badge&logo=googlegemini&logoColor=D8B46C&labelColor=18181B)](https://ai.google.dev/)
[![Unicode RTL PDF](https://img.shields.io/badge/PDF%20ENGINE-AR%20%2F%20EN%20RTL-34D399?style=for-the-badge&labelColor=18181B)](#-unicode--arabic-rtl-editorial-pdf-engine)
[![License](https://img.shields.io/badge/LICENSE-MIT-A1A1AA?style=for-the-badge&labelColor=18181B)](LICENSE)

<br/>

<h3>
  <strong>Vellum</strong> is a private, obsidian-editorial career &amp; ATS intelligence studio.<br/>
  Zero generic templates. Zero fabricated skills. Built for verifiable hiring outcomes.
</h3>

<p>
  <a href="https://vellum-cv.streamlit.app/"><strong>Launch Live App ↗</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-interactive-3d-capabilities-showcase"><strong>3D Feature Showcase</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-the-8-interactive-workspaces"><strong>8 Workspaces</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-deterministic-zero-fabrication-grounding-engine"><strong>Zero-Fabrication Guardrail</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-security--defense-in-depth-hardening"><strong>Security Hardening</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-system-architecture"><strong>Architecture</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#-local-setup--verification"><strong>Quick Start</strong></a>
</p>

</div>

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Why Vellum?

Most AI resume wrappers dump a wall of generic feedback, fabricate skills from the job description that the candidate never used, break on multi-column DOCX tables, and export broken Latin-only PDFs that turn Arabic or Unicode text into tofu boxes (`■■■`).

**Vellum** was engineered from the ground up to solve every one of those failure modes:

| Pillar | What Makes Vellum Different |
| :--- | :--- |
| **🎯 6-Vector ATS Calibration** | Benchmarks **ATS Compatibility**, **Resume Quality**, **Job Match**, **Grammar & Clarity**, **Structure & Format**, and **Keyword Density** with low-temperature (`T=0.2`) structured JSON calibration. |
| **🔬 Live ATS Keyword X-Ray** | Highlights **Sage Green** matched keywords, **Champagne Gold** quantified metrics, and **Coral Rose** passive weak verbs directly over your resume — plus detects **Section Provenance** (skills listed in `Skills` without proof in `Experience`/`Projects`). |
| **⚡ What-If Simulator + Re-Audit Proof Loop** | Toggle priority improvements to simulate your projected ATS lift in real time (zero API latency), queue those exact fixes into **Resume Rewrite**, and run a **1-Click Re-Audit** displaying **Before → After Delta Badges** (`+4`, `+3`, `+6`). |
| **🛡️ Deterministic Zero-Fabrication Guardrail** | Goes far beyond prompt instructions: [`src/core/grounding.py`](src/core/grounding.py) cross-checks every generated Cover Letter, Resume Rewrite, and LinkedIn Summary for unverified JD skills AND fabricated metrics (value + unit + domain context), automatically triggers a **2-pass self-correction repair loop**, and renders a live verification badge in the UI. |
| **🌍 Full Unicode & Arabic RTL PDF Engine** | Bundles open-source **DejaVuSans** TrueType fonts inside [`assets/fonts/`](assets/fonts/) with `arabic-reshaper` + `python-bidi` (`base_dir="R"`) and logical line pre-wrapping so mixed Arabic + English PDFs render crisp, connected, right-to-left, and top-to-bottom on every OS. |
| **📦 One-Click Complete Career Kit (`.zip`)** | Packages up to **6 tailored deliverables** (Executive Audit PDF, Interview Prep Dossier PDF, Cover Letter PDF/TXT, Optimized Resume PDF/MD, LinkedIn About TXT, Career Roadmap MD) in a thread-safe in-memory ZIP archive. |
| **🔒 Defense-in-Depth Security & Privacy** | Server-side magic-byte (`%PDF-`, `PK\x03\x04`), 10 MB size, 30-page PDF, and DOCX ZIP-bomb/path-traversal validation; zero-leak AI secret redaction; per-session sliding-window rate limiting (`30 req / 5 min`); `<untrusted_*>` XML prompt isolation; strict input/chat bounds; and zero disk or process-wide PII caching. |

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Interactive 3D Capabilities Showcase

<div align="center">
  <img src="assets/readme/xray-simulator-3d.svg" alt="Vellum ATS Keyword X-Ray and What-If Score Simulator 3D Showcase" width="100%" />
</div>

### How the Closed-Loop Optimization Workflow Works

1. **Instant Pre-Scan (`0 ms` API latency):** Drop any PDF or multi-column DOCX (or paste text). Vellum immediately parses headers, tables, and body paragraphs, showing word count, reading time, contact signals (`Email`, `Phone`, `LinkedIn`, `GitHub`), detected sections, and quantified metrics before spending a single API token.
2. **Full 6-Vector Calibration:** Select one of the **Quick Role Presets** (`st.pills`) or paste a custom Job Description to generate a complete Executive Scorecard, Hiring Committee Verdict, Competency Matrix, and targeted Interview Questions.
3. **Inspect with ATS Keyword X-Ray:** Toggle **Skills (Green)**, **Metrics (Gold)**, and **Weak Phrases (Red)** directly on your document and spot unbacked buzzwords flagged by the **Section Provenance Signal**.
4. **Simulate → Rewrite → Re-Audit:** Check fixes in the **What-If ATS Score Simulator**, click **`Apply Fixes →`** to queue them into **ATS Resume Rewrite**, inspect the **Side-by-Side Diff**, and hit **`Re-Audit Rewritten Resume →`** to measure your real verified score lift with **Before → After Delta Badges**.
5. **Export the Complete Career Kit:** Download your entire application bundle in one `.zip` or export clean, recruiter-ready PDFs (with zero internal watermarks or awkward banners).

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ The 8 Interactive Workspaces

Every tool inside Vellum lives in its own focused, distraction-free studio workspace accessible from the obsidian navigation rail, tracked by a live **5-Step Kit Readiness** progress meter:

| # | Workspace | Key Interactive Capabilities |
| :---: | :--- | :--- |
| **01** | **Document Intake** | Dual input (`PDF/DOCX` upload + paste text), DOCX header/footer & table parser, `st.pills` Quick Role Presets, Live Readiness Monitor, Instant Pre-Scan signals, and 1-Click **`Try Live Demo →`**. |
| **02** | **Executive Dashboard** | Animated CSS `@property` score ring, 6-Vector Scorecard with **Before → After Delta Badges**, Hiring Committee Verdict, **What-If ATS Score Simulator**, interactive Plotly Radar, Bar, Donut, and Projected ATS Gauge charts. |
| **03** | **Skills & X-Ray Lab** | Dual-tab workbench: **Competency Matrix** (live search, quadrant filters, **Bridge a Missing Skill** conditional bullet templates) + **ATS Keyword X-Ray** (inline semantic highlighter & Section Provenance detector). |
| **04** | **Section Audit** | Structured, executive-grade critiques across **Experience**, **Education**, **Projects**, and **Certifications** with crisp editorial cards. |
| **05** | **Interview Simulator** | 7 role- and resume-grounded technical & behavioral questions with a live practice workspace, **1–10 STAR Evaluator**, coaching notes, resume-grounded model answers, and **Printable Interview Prep PDF**. |
| **06** | **Deliverables Studio** | **Complete Career Kit `.zip`** bundle banner + 5 tabbed generators: **PDF Dossiers**, **Cover Letter** (3 tones + grounding check), **ATS Resume Rewrite** (Side-by-Side Diff + 1-Click Re-Audit), **LinkedIn Summary**, and **Career Roadmap**. |
| **07** | **Resume Copilot** | Multi-turn interactive career advisor injected with active Vellum audit telemetry (`ATS`, `Job Match`, `Missing Skills`, `Weaknesses`) and 4 one-click starter prompts — explicitly separating **Verified Rewrites** from **Optional Unverified Suggestions**. |
| **08** | **History Vault** | Private per-session audit archive plotting multi-run **Audit Score Progression** (`ATS Score`, `Resume Quality`, `Job Match`) with 1-click snapshot restore. |

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Deterministic Zero-Fabrication Grounding Engine

Prompt engineering alone is probabilistic — LLMs can still accidentally borrow a tool from the Job Description (like `Git CI/CD`, `Zephyr`, `Ceedling`, or `Kubernetes`) and present it as candidate experience.

Vellum prevents this **deterministically in code** via [`src/core/grounding.py`](src/core/grounding.py):

```
┌─────────────────────────────────────────────────────────────────────────┐
│  1. extract_forbidden_terms(resume_text, missing_skills, job_desc)      │
│     • Expands compound missing skills & JD tech tokens                  │
│     • Removes any skill already verified inside resume_text             │
│     • Injects explicit DO-NOT-CLAIM BLOCKLIST into generator prompt     │
├─────────────────────────────────────────────────────────────────────────┤
│  2. find_unverified_terms(generated_draft, resume_text)                 │
│     • Deterministically scans every generated Cover Letter, Rewrite,    │
│       and LinkedIn Summary for any forbidden JD/missing-skill token     │
│     • Allows explicit [ADD IF APPLICABLE: ...] brackets in Rewrites     │
├─────────────────────────────────────────────────────────────────────────┤
│  3. verify_and_repair_output(..., max_repairs=2)                        │
│     • If any unverified term is detected, runs up to 2 targeted         │
│       fact-checking repair passes to remove unsupported claims          │
├─────────────────────────────────────────────────────────────────────────┤
│  4. Live UI Verification Badge (app.py)                                 │
│     • 0 violations  →  Emerald "Grounding Verified" badge               │
│     • >0 violations →  Amber warning listing exact unverified terms     │
└─────────────────────────────────────────────────────────────────────────┘
```

In **Resume Copilot** ([`src/services/resume_chat.py`](src/services/resume_chat.py)), every bullet rewrite recommendation is also strictly split into:
- **1. Verified Rewrite (Resume-Only)** — uses strictly tools and facts proven in the candidate's resume (with `[X%]` placeholders for missing numbers).
- **2. Optional / Unverified Suggestions (Confirm Only If You Actually Used These)** — clearly marks gap skills so the candidate never gets blindsided in a technical interview.

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Security & Defense-in-Depth Hardening

<div align="center">
  <img src="assets/readme/security-hardening-3d.svg" alt="Vellum Defense-in-Depth Security Hardening Architecture" width="100%" />
</div>

<br/>

Vellum enforces multi-layered, server-side security controls across file parsing, LLM transport, prompt construction, session state, and container packaging — all continuously verified by [`tests/test_vellum.py`](tests/test_vellum.py):

| Security Layer | Module(s) | Enforced Controls & Limits |
| :--- | :--- | :--- |
| **1. Upload Magic-Bytes & ZIP-Bomb Defense** | [`src/core/parser.py`](src/core/parser.py), [`.streamlit/config.toml`](.streamlit/config.toml) | Enforces `10 MB` max upload (`MAX_UPLOAD_BYTES` + `maxUploadSize = 10`), validates genuine `%PDF-` / `PK\x03\x04` file signatures, caps PDFs at **`30` pages** (`MAX_PDF_PAGES`), and inspects DOCX archives for `word/document.xml`, `≤ 250` entries, `≤ 25 MB` uncompressed size, `≤ 100×` compression ratio, and zero `/` or `..` path-traversal entries. |
| **2. Zero-Leak Error & Secret Redaction** | [`src/core/gemini_client.py`](src/core/gemini_client.py), [`src/services/analyzer.py`](src/services/analyzer.py) | `sanitize_error_text()` strips Google API keys (`AIza...`), query credentials (`?key=`, `api_key=`, `token=`), and `Bearer` tokens. Unexpected runtime exceptions surface only the exception class name (e.g. `Unexpected AI service error (RuntimeError)`) — never raw exception URLs, headers, or credentials. |
| **3. Per-Session Sliding-Window Rate Limiting** | [`src/core/gemini_client.py`](src/core/gemini_client.py) | Protects shared server Gemini quotas via monotonic per-session sliding windows (**`30` AI calls per `5` minutes**). Users providing their own BYOK session API key bypass the shared quota cleanly. |
| **4. Prompt Injection Isolation & Anti-Leakage** | [`src/core/utils.py`](src/core/utils.py), [`src/services/resume_chat.py`](src/services/resume_chat.py), [`src/services/interview_coach.py`](src/services/interview_coach.py) | Wraps every user-controlled payload in `<untrusted_*>` XML delimiters that neutralize closing-tag breakout attempts. Resume Copilot additionally forbids revealing, quoting, or summarizing system instructions, internal rules, or XML tag structure. |
| **5. Strict Input & Session Memory Bounds** | [`src/core/utils.py`](src/core/utils.py), [`app.py`](app.py), [`src/ui/theme.py`](src/ui/theme.py) | Hard caps on resume text (`25,000` chars), job description (`12,000` chars), interview practice answers (`6,000` chars), Copilot queries (`2,000` chars), job titles (`150` chars), Copilot history (`40` messages sliding cap), and Gemini calls (`60 s` timeout). |
| **6. Session-Scoped Privacy & Immutable Supply Chain** | [`src/core/history.py`](src/core/history.py), [`Dockerfile`](Dockerfile), [`.github/workflows/publish-package.yml`](.github/workflows/publish-package.yml) | Zero process-wide `@st.cache_data` on sensitive PII, in-memory `BytesIO` parsing, isolated `st.session_state` audit vault, per-key `@functools.lru_cache` BYOK clients, non-root Docker container, and immutable semver GHCR tags. |

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Unicode & Arabic RTL Editorial PDF Engine

All exported PDFs ([`src/services/report.py`](src/services/report.py)) use Vellum's **Charcoal (`#18181B`) & Champagne Gold (`#9A7432` / `#D8B46C`)** print palette and are built cleanly in memory (`io.BytesIO`):

- **Bundled TrueType Font Family:** Ships `DejaVuSans.ttf`, `DejaVuSans-Bold.ttf`, `DejaVuSans-Oblique.ttf`, `DejaVuSans-BoldOblique.ttf`, and `DejaVuSansMono.ttf` inside [`assets/fonts/`](assets/fonts/) and registers the full ReportLab font family (`VellumSans`) — zero reliance on host OS fonts.
- **Native Arabic & Mixed-Script RTL Shaping:** Uses `arabic-reshaper` + `python-bidi` (`base_dir="R"`) with **logical line pre-wrapping** so multi-line Arabic paragraphs mixed with English technical terms (`Python`, `PostgreSQL`, `Docker`, `99.98%`) read seamlessly **right-to-left and top-to-bottom** with automatic right alignment (`TA_RIGHT`).
- **Recruiter-Ready Hygiene:** Cover Letter and Rewritten Resume PDFs strip all internal diagnostic banners and markdown noise, formatting `# Name`, `## Section`, `### Role`, bullets, bold, italic, and inline code cleanly.

### Complete Career Kit (`.zip`) Manifest

```text
Vellum_Career_Kit_<Target_Role>.zip
├── 01_Executive_Audit_<Target_Role>.pdf     # 6-Vector Scorecard, Skills Matrix & Section Reviews
├── 02_Interview_Prep_<Target_Role>.pdf      # All 7 Questions, Your Practice Answers, Scores & STAR Models
├── 03_Cover_Letter_<Target_Role>.pdf        # Clean Recruiter-Ready PDF (Unicode / Arabic RTL)
├── 03_Cover_Letter_<Target_Role>.txt        # Plain-Text Ready for Email / ATS Portals
├── 04_Optimized_Resume_<Target_Role>.pdf    # Executive ATS-Formatted Resume PDF
├── 04_Optimized_Resume_<Target_Role>.md     # Editable Markdown Source
├── 05_LinkedIn_About_<Target_Role>.txt      # Mobile-Optimized LinkedIn About Section
└── 06_Career_Roadmap_<Target_Role>.md       # Next Milestone, Priority Skills & Certifications
```

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ System Architecture

<div align="center">
  <img src="assets/readme/architecture-3d.svg" alt="Vellum 3D Isometric System Architecture Pipeline" width="100%" />
</div>

<details>
<summary><strong>View Interactive Mermaid Data-Flow Diagram &amp; Repository Module Map</strong></summary>

<br/>

```mermaid
flowchart LR
    U["PDF / DOCX / Pasted CV"] --> P["parser.py<br/>In-Memory Extraction"]
    P --> S["utils.py<br/>Zero-API Pre-Scan &amp; X-Ray"]
    P --> A["analyzer.py + prompts.py<br/>Gemini JSON Calibration (T=0.2)"]
    A --> D["Executive Dashboard<br/>6 Vectors + What-If Simulator"]
    D --> G["cover_letter.py / rewrite.py / linkedin_summary.py"]
    G --> V["grounding.py<br/>Deterministic Verify &amp; 2-Pass Repair"]
    V --> R["report.py<br/>Bundled DejaVu RTL PDFs &amp; Career Kit ZIP"]
    V -. "1-Click Re-Audit Loop" .-> A
```

### Repository Structure

```text
Vellum/
├── .github/workflows/
│   ├── ci.yml                     # Automated GitHub Actions CI (runs full 20-test suite)
│   └── publish-package.yml        # Automated GHCR Docker container publishing (immutable tags)
├── .streamlit/
│   └── config.toml                # Obsidian & Champagne theme + 10 MB upload limit
├── assets/
│   ├── fonts/                     # Bundled open-source DejaVuSans Unicode TTF family (5 weights)
│   └── readme/                    # Custom animated 3D Obsidian & Champagne SVG visuals
├── src/
│   ├── core/                      # Core infrastructure, parsing, security & grounding
│   │   ├── config.py              # Safe secrets loader (.env / st.secrets / BYOK override)
│   │   ├── demo_data.py           # Built-in instant Interactive Demo payload
│   │   ├── gemini_client.py       # google-genai wrapper (60s timeout, rate limit & secret redaction)
│   │   ├── grounding.py           # Deterministic term & value/unit/context metric verifier
│   │   ├── history.py             # Private session-state audit vault (bounded, zero disk leaks)
│   │   ├── parser.py              # Magic-byte, zip-bomb & page-capped PDF/DOCX extractor
│   │   └── utils.py               # Scoring tiers, X-Ray, XML prompt isolation & input bounds
│   ├── services/                  # AI domain services & PDF/ZIP export engine
│   │   ├── analyzer.py            # 6-vector audit orchestrator & sanitized JSON normalizer
│   │   ├── career_advisor.py      # Strategic career trajectory & certification roadmap engine
│   │   ├── cover_letter.py        # Grounded Cover Letter generator + 2-pass auto-repair
│   │   ├── interview_coach.py     # Bounded 1–10 STAR evaluator & skill-bridge templates
│   │   ├── linkedin_summary.py    # Grounded LinkedIn About generator + auto-repair
│   │   ├── prompts.py             # Calibrated ATS audit prompt with XML data isolation
│   │   ├── report.py              # Thread-safe Unicode/Arabic RTL ReportLab PDFs & Career Kit ZIP
│   │   ├── resume_chat.py         # Anti-leakage Resume Copilot with Verified vs. Unverified split
│   │   └── rewrite.py             # Grounded ATS Resume Rewriter wired to Simulator fixes
│   └── ui/                        # Obsidian design system, layout shell & modular components
│       ├── theme.py               # Obsidian & Champagne CSS, animations, sidebar & bounded intake
│       ├── results.py             # Executive Dashboard Hero Card & Quick-Action router
│       └── components/
│           ├── charts.py          # Plotly Bar, Radar, Composition Donut & Projected ATS Gauge
│           ├── dashboard.py       # Strengths, Gaps & Interactive What-If ATS Score Simulator
│           ├── decision.py        # Hiring Committee Verdict banner
│           ├── icons.py           # Google Material Symbols Outlined icon primitives
│           ├── interview.py       # Interactive Mock Interview & 1–10 STAR Coaching UI
│           ├── metrics.py         # 6-Vector Scorecards with Before → After Delta Badges
│           ├── reviews.py         # Section-by-Section Editorial Critique cards
│           └── skills.py          # Competency Matrix, Skill Bridge & Live ATS Keyword X-Ray
├── tests/
│   └── test_vellum.py             # 20 automated unit, PDF, grounding, security & AppTest checks
├── app.py                         # Clean Streamlit Studio root entrypoint
├── Dockerfile                     # Production non-root container image (ghcr.io/phantommw/vellum)
├── .dockerignore
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt               # Clean UTF-8 (no BOM) dependency manifest
```

</details>

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Automated Verification & Quality Assurance

Vellum ships with a comprehensive, CI-enforced test suite in [`tests/test_vellum.py`](tests/test_vellum.py) (**20/20 passing checks**):

| Test Case | What It Guarantees |
| :--- | :--- |
| `test_no_bom_in_repository_files` | Guarantees zero UTF-8 / UTF-16 BOM bytes across all text & source files in the repository. |
| `test_requirements_txt_valid_utf8_and_parseable` | Validates clean UTF-8 decoding and strict `packaging.requirements` parsing for `pip install`. |
| `test_all_python_files_compile` | Byte-compiles every top-level and `components/` Python module cleanly. |
| `test_utils_scoring_and_signals` | Verifies unified score tiers, JSON extraction guards, multi-word headings, and financial/metric regexes. |
| `test_resume_xray_and_provenance` | Validates green skill hits, gold metric hits, coral weak verbs, and `skills_only` provenance detection. |
| `test_docx_parser_english_and_arabic` | Confirms in-memory DOCX extraction across headers, paragraphs, tables, and Arabic text. |
| `test_unicode_and_arabic_pdf_exports` | Verifies `VellumSans` TTF registration, mixed Arabic/English PDF generation, `pdfplumber` parsing, and 8-file Career Kit ZIP integrity. |
| `test_zero_fabrication_guardrails_present_in_prompts` | Confirms zero-fabrication rules exist in all 5 AI generator modules. |
| `test_grounding_detects_demo_cover_letter_hallucinations` | Deterministically catches hallucinated JD terms (`Git CI/CD`, `Zephyr`) while allowing verified resume skills (`FreeRTOS`, `Python`, `Git`). |
| `test_cover_letter_post_generation_repair_removes_unverified_claims` | Verifies automatic post-generation repair removes hallucinated claims and stray `**` markdown. |
| `test_rewrite_grounding_allows_bracketed_placeholders_only` | Ensures `[ADD IF APPLICABLE: ...]` placeholders are permitted while unbracketed fabrications are caught. |
| `test_streamlit_apptest_all_workspaces` | Boots `app.py` via `streamlit.testing.v1.AppTest` and renders all **8 workspaces** with zero exceptions. |
| `test_grounding_catches_fabricated_metrics_but_allows_resume_metrics` | Catches invented percentages and dollar amounts absent from the source resume while allowing grounded metrics. |
| `test_docx_preserves_interleaved_paragraph_and_table_order` | Ensures DOCX extraction keeps headings and interleaved tables in exact XML document order. |
| `test_untrusted_xml_delimiter_neutralizes_breakout_injection` | Confirms `<untrusted_*>` delimiters neutralize closing-tag prompt-injection breakout attempts. |
| `test_no_process_wide_cache_on_sensitive_pii_and_immutable_docker_tags` | Guarantees zero process-wide `@st.cache_data` on PII and immutable semver Docker tags in GHCR CI. |
| `test_upload_rejects_spoofed_magic_bytes_oversize_and_zip_traversal` | Verifies server-side magic-byte, 10 MB size, DOCX structure, and zip path-traversal protections. |
| `test_error_sanitization_redacts_api_keys_and_tokens` | Ensures Google API keys, query tokens, and Bearer secrets are redacted from error text. |
| `test_gemini_client_never_leaks_raw_exception_details` | Guarantees unexpected AI errors never expose raw exception URLs or credentials to the browser. |
| `test_resume_chat_forbids_system_prompt_leakage` | Verifies Resume Copilot enforces anti-system-prompt-leakage instructions. |

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Local Setup & Verification

### 1. Clone & Install

```bash
git clone https://github.com/PhantomMW/Vellum.git
cd Vellum
pip install -r requirements.txt
```

### 2. Configure Gemini API Key

Create a `.env` file in the project root (or enter a personal key directly via the sidebar BYOK override):

```env
GEMINI_API_KEY=your_google_gemini_api_key
```

> For **Streamlit Community Cloud**, add `GEMINI_API_KEY = "your_key"` under **App Settings → Secrets**.

### 3. Launch Vellum

```bash
streamlit run app.py
```

### 4. Run via Docker (GitHub Container Registry)

```bash
docker run -p 8501:8501 -e GEMINI_API_KEY=your_google_gemini_api_key ghcr.io/phantommw/vellum:latest
```

### 5. Run the Automated Test Suite

```bash
python -m unittest discover -s tests -v
```

<img src="assets/readme/divider-gold.svg" alt="" width="100%" />

## ◆ Technology Stack

<div align="center">

| Layer | Technologies |
| :--- | :--- |
| **Application Framework** | Python 3.10+ · Streamlit 1.50+ (`st.pills`, `AppTest`, CSS `@property` Animations) |
| **AI Intelligence** | Google GenAI SDK (`google-genai`) · Gemini 2.5 Flash · Deterministic Grounding Engine |
| **Document Parsing** | `pdfplumber` (PDF) · `python-docx` (Headers, Footers, Multi-Column Tables) |
| **Visualization** | Plotly (`go.Figure` Radar, Horizontal Bars, Composition Donut, Projected ATS Gauge) |
| **Print & Localization** | ReportLab · Bundled DejaVuSans Unicode TTF · `arabic-reshaper` · `python-bidi` |
| **Quality & CI** | Python `unittest` · Streamlit `AppTest` · GitHub Actions CI |

</div>

<br/>

<div align="center">

**Licensed under the [MIT License](LICENSE)** · **[Launch Vellum Live ↗](https://vellum-cv.streamlit.app/)**

</div>
