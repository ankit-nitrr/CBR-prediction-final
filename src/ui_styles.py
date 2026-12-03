"""
GeoCBR Intelligence - Clean, Light, Modern Engineering CSS & SVG Visuals.
Standard Palette:
- Primary: Deep Navy (#0F172A)
- Secondary: Teal (#0D9488)
- Accent: Blue (#2563EB)
- Background: Off-white (#F8FAFC)
- Card: White (#FFFFFF)
"""


def get_custom_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --navy: #0F172A;
    --slate: #334155;
    --muted: #64748B;
    --teal: #0D9488;
    --blue: #2563EB;
    --bg: #F8FAFC;
    --card: #FFFFFF;
    --border: #E2E8F0;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    scroll-behavior: smooth;
    color: #0F172A;
}

.stApp {
    background-color: #F8FAFC !important;
    color: #0F172A !important;
}

/* Force crisp dark text across all native Streamlit widgets regardless of browser/OS dark mode */
.stApp p, .stApp span, .stApp label, .stApp li,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"],
[data-testid="stMarkdownContainer"] p,
[data-baseweb="tab"] p,
.katex {
    color: #0F172A !important;
}

[data-testid="stCaptionContainer"] p {
    color: #475569 !important;
}

[data-testid="stMetricLabel"] p {
    color: #475569 !important;
    font-weight: 600 !important;
}

div.stButton > button[kind="primary"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-color: #2563EB !important;
}

div.stButton > button[kind="primary"] p {
    color: #FFFFFF !important;
}

div[data-testid="stDownloadButton"] > button {
    background-color: #0F172A !important;
    color: #FFFFFF !important;
    border-color: #0F172A !important;
}

div[data-testid="stDownloadButton"] > button p {
    color: #FFFFFF !important;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header[data-testid="stHeader"],
section[data-testid="stSidebar"], button[data-testid="collapsedControl"] {
    display: none !important;
}

.block-container {
    padding-top: 0rem !important;
    padding-bottom: 4rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1240px !important;
}

/* Clean Sticky Horizontal Navbar */
.geo-navbar {
    position: sticky;
    top: 0;
    z-index: 999;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 0.75rem 2rem;
    margin: 0 -2rem 2rem -2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}

.geo-brand {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    text-decoration: none;
    color: var(--navy);
    font-weight: 700;
    font-size: 1.05rem;
    letter-spacing: -0.02em;
    white-space: nowrap;
}

.geo-brand-sub {
    font-size: 0.7rem;
    font-weight: 500;
    color: var(--muted);
    display: block;
    line-height: 1.1;
}

.geo-nav-links {
    display: flex;
    align-items: center;
    gap: 1.25rem;
    flex-wrap: wrap;
}

.geo-nav-links a {
    text-decoration: none;
    color: var(--muted);
    font-size: 0.85rem;
    font-weight: 500;
    padding: 0.25rem 0;
    border-bottom: 2px solid transparent;
    transition: color 0.15s ease, border-color 0.15s ease;
    white-space: nowrap;
}

.geo-nav-links a:hover {
    color: var(--navy);
    border-bottom-color: var(--blue);
}

.geo-nav-cta {
    background-color: var(--blue);
    color: #FFFFFF !important;
    text-decoration: none;
    font-size: 0.84rem;
    font-weight: 600;
    padding: 0.48rem 1rem;
    border-radius: 8px;
    transition: background-color 0.15s ease;
    white-space: nowrap;
}

.geo-nav-cta:hover {
    background-color: var(--navy);
}

/* Light, Airy Hero */
.geo-hero {
    padding: 1.25rem 0 1.5rem 0;
}

.geo-badge {
    display: inline-block;
    background: #EFF6FF;
    color: var(--blue);
    border: 1px solid #BFDBFE;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 1rem;
    letter-spacing: 0.02em;
}

.geo-hero-title {
    font-size: 2.35rem;
    font-weight: 700;
    line-height: 1.18;
    color: var(--navy);
    letter-spacing: -0.03em;
    margin: 0 0 0.9rem 0;
}

.geo-hero-subtitle {
    font-size: 1rem;
    line-height: 1.65;
    color: var(--slate);
    margin: 0 0 1.5rem 0;
    max-width: 560px;
}

.geo-btn-row {
    display: flex;
    gap: 0.85rem;
    flex-wrap: wrap;
}

.geo-btn-primary {
    background: var(--navy);
    color: #FFFFFF !important;
    text-decoration: none;
    padding: 0.65rem 1.3rem;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.9rem;
    display: inline-block;
}

.geo-btn-primary:hover {
    background: var(--blue);
}

.geo-btn-secondary {
    background: #FFFFFF;
    color: var(--navy) !important;
    text-decoration: none;
    padding: 0.65rem 1.3rem;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.9rem;
    border: 1px solid #CBD5E1;
    display: inline-block;
}

.geo-btn-secondary:hover {
    border-color: var(--blue);
    color: var(--blue) !important;
}

/* Clean Stat Strip */
.geo-stat-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.geo-stat-label {
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}

.geo-stat-value {
    font-size: 1.7rem;
    font-weight: 700;
    color: var(--navy);
    line-height: 1.15;
    margin-bottom: 0.2rem;
}

.geo-stat-sub {
    font-size: 0.78rem;
    color: var(--teal);
    font-weight: 500;
}

/* Section Spacing & Headers */
.geo-section-anchor {
    scroll-margin-top: 72px;
    margin-top: 1.5rem;
    padding-top: 1.25rem;
    border-top: 1px solid var(--border);
}

.geo-section-kicker {
    font-size: 0.74rem;
    font-weight: 700;
    color: #0D9488 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.2rem;
}

.geo-section-title {
    font-size: 1.55rem;
    font-weight: 700;
    color: #0F172A !important;
    letter-spacing: -0.02em;
    margin: 0 0 0.35rem 0;
}

.geo-section-desc {
    font-size: 0.94rem;
    color: #475569 !important;
    margin: 0 0 1.1rem 0;
    max-width: 780px;
    line-height: 1.55;
}

/* Light Cards */
.geo-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.25rem 1.4rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
    margin-bottom: 1rem;
}

.geo-card h4 {
    color: var(--navy);
    font-size: 0.98rem;
    font-weight: 600;
    margin: 0 0 0.45rem 0;
}

.geo-card p, .geo-card li {
    color: var(--slate);
    font-size: 0.88rem;
    line-height: 1.6;
}

/* Light Result Hero Card (Replaces heavy dark block) */
.geo-result-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-left: 5px solid var(--blue);
    border-radius: 12px;
    padding: 1.35rem 1.5rem;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    margin-bottom: 1rem;
}

.geo-result-card .label {
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    font-weight: 600;
}

.geo-result-card .value {
    font-size: 2.65rem;
    font-weight: 700;
    color: var(--navy);
    line-height: 1.1;
    margin: 0.25rem 0;
}

.geo-result-card .sub {
    font-size: 0.88rem;
    color: var(--slate);
}

/* Status Pills */
.pill-high {
    display: inline-block;
    background: #ECFDF5;
    color: #065F46 !important;
    border: 1px solid #A7F3D0;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
}

.pill-mod {
    display: inline-block;
    background: #FFFBEB;
    color: #92400E !important;
    border: 1px solid #FDE68A;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
}

.pill-low {
    display: inline-block;
    background: #FEF2F2;
    color: #991B1B !important;
    border: 1px solid #FECACA;
    font-weight: 600;
    font-size: 0.78rem;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
}

/* Compact Workflow Strip */
.geo-workflow-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
    margin-top: 0.5rem;
}

@media (max-width: 960px) {
    .geo-workflow-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .geo-navbar {
        flex-direction: column;
        align-items: flex-start;
    }
}

.geo-step-box {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.9rem 1rem;
}

.geo-step-num {
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--teal);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.geo-step-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--navy);
    margin: 0.15rem 0 0.25rem 0;
}

.geo-step-text {
    font-size: 0.8rem;
    color: var(--muted);
    line-height: 1.45;
}

div.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.86rem;
}
</style>
"""


def get_navbar_html() -> str:
    return """
<div class="geo-navbar">
    <a href="#home" class="geo-brand">
        <svg width="28" height="28" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect width="32" height="32" rx="7" fill="#0F172A"/>
            <path d="M6 21H26" stroke="#0D9488" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M8 25H24" stroke="#2563EB" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M16 6V17M16 17L12 13M16 17L20 13" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div>
            GeoCBR Intelligence
            <span class="geo-brand-sub">NIT Raipur · Civil Engineering</span>
        </div>
    </a>
    <div class="geo-nav-links">
        <a href="#home">Home</a>
        <a href="#about-cbr">About CBR</a>
        <a href="#prediction-tool">Prediction Tool</a>
        <a href="#reliability-assessment">Reliability</a>
        <a href="#test-recommendation">Test Engine</a>
        <a href="#model-performance">Performance</a>
        <a href="#dataset">Dataset</a>
        <a href="#about-project">About</a>
    </div>
    <a href="#prediction-tool" class="geo-nav-cta">Predict CBR</a>
</div>
"""


def get_hero_pavement_svg() -> str:
    return """
<svg viewBox="0 0 520 320" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF;border-radius:12px;border:1px solid #E2E8F0;">
  <text x="20" y="26" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="#0F172A">FLEXIBLE PAVEMENT &amp; SUBGRADE PROFILE</text>
  <text x="20" y="42" font-family="Inter, sans-serif" font-size="10" fill="#64748B">IRC:37 / ASTM D1883-16 Load Transfer</text>

  <rect x="234" y="54" width="52" height="15" rx="4" fill="#0F172A"/>
  <text x="260" y="65" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.5" font-weight="600" fill="#FFFFFF">AXLE LOAD</text>
  <line x1="260" y1="69" x2="260" y2="90" stroke="#2563EB" stroke-width="2.5"/>
  <polygon points="255,88 265,88 260,96" fill="#2563EB"/>

  <rect x="30" y="100" width="460" height="34" rx="3" fill="#1E293B"/>
  <text x="45" y="121" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FFFFFF">Surface Course (BC / DBM)</text>
  <text x="475" y="121" text-anchor="end" font-family="Inter, sans-serif" font-size="9.5" fill="#CBD5E1">Wearing Layer</text>

  <rect x="30" y="136" width="460" height="38" rx="3" fill="#334155"/>
  <text x="45" y="159" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FFFFFF">Base Course (WMM)</text>
  <text x="475" y="159" text-anchor="end" font-family="Inter, sans-serif" font-size="9.5" fill="#CBD5E1">Aggregate Matrix</text>

  <rect x="30" y="176" width="460" height="42" rx="3" fill="#0D9488"/>
  <text x="45" y="201" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FFFFFF">Granular Subbase (GSB)</text>
  <text x="475" y="201" text-anchor="end" font-family="Inter, sans-serif" font-size="9.5" fill="#CCFBF1">Drainage &amp; Load Spread</text>

  <rect x="30" y="220" width="460" height="72" rx="4" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="1"/>
  <text x="45" y="246" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#0F172A">Compacted Subgrade Soil (CBR Target)</text>
  <text x="45" y="264" font-family="Inter, sans-serif" font-size="9.5" fill="#475569">LL · PL · PI · Fines · Sand · Gravel · OMC · MDD</text>
  <rect x="45" y="272" width="180" height="13" rx="3" fill="#2563EB"/>
  <text x="135" y="281.5" text-anchor="middle" font-family="Inter, sans-serif" font-size="8" font-weight="600" fill="#FFFFFF">Higher CBR → Thinner Pavement</text>

  <polygon points="246,100 274,100 335,220 185,220" fill="rgba(37,99,235,0.12)" stroke="#2563EB" stroke-dasharray="4,3" stroke-width="1"/>
</svg>
"""


def get_cbr_apparatus_svg() -> str:
    return """
<svg viewBox="0 0 460 250" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF;border-radius:10px;border:1px solid #E2E8F0;">
  <text x="16" y="22" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#0F172A">CBR APPARATUS (IS 2720-16 / ASTM D1883)</text>

  <rect x="85" y="40" width="9" height="185" fill="#475569"/>
  <rect x="366" y="40" width="9" height="185" fill="#475569"/>
  <rect x="85" y="38" width="290" height="10" rx="2" fill="#0F172A"/>
  <rect x="75" y="224" width="310" height="12" rx="2" fill="#0F172A"/>

  <circle cx="230" cy="72" r="20" fill="#F8FAFC" stroke="#2563EB" stroke-width="2.5"/>
  <text x="230" y="75" text-anchor="middle" font-family="Inter, sans-serif" font-size="7.5" font-weight="700" fill="#0F172A">LOAD</text>

  <rect x="219" y="92" width="22" height="56" fill="#0D9488"/>
  <text x="248" y="116" font-family="Inter, sans-serif" font-size="9" font-weight="600" fill="#0F172A">50 mm Piston</text>
  <text x="248" y="128" font-family="Inter, sans-serif" font-size="8" fill="#64748B">1.25 mm/min</text>

  <rect x="150" y="148" width="160" height="76" fill="#CBD5E1" stroke="#0F172A" stroke-width="1.5"/>
  <rect x="156" y="154" width="148" height="64" fill="#F1F5F9"/>
  <text x="230" y="186" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="700" fill="#0F172A">Compacted Soil Specimen</text>
  <text x="230" y="200" text-anchor="middle" font-family="Inter, sans-serif" font-size="8" fill="#64748B">150 mm Dia × 175 mm Height</text>

  <rect x="165" y="141" width="48" height="7" fill="#64748B"/>
  <rect x="247" y="141" width="48" height="7" fill="#64748B"/>
  <text x="160" y="137" text-anchor="end" font-family="Inter, sans-serif" font-size="8" fill="#64748B">Surcharge</text>
</svg>
"""
