
import streamlit as st
import streamlit.components.v1 as components
import html


SVG_HERO_MASCOTS = """
<svg viewBox="0 0 240 120" width="210" height="105"
     fill="none" xmlns="http://www.w3.org/2000/svg"
     aria-hidden="true">
    <path d="M128 18 L131 25 L138 28 L131 31 L128 38 L125 31 L118 28 L125 25 Z"
          fill="#FFE169"/>
    <path d="M214 68 L216 73 L221 75 L216 77 L214 82 L212 77 L207 75 L212 73 Z"
          fill="#FFE169"/>
    <path d="M18 82 L20 86 L24 88 L20 90 L18 94 L16 90 L12 88 L16 86 Z"
          fill="#FFE169"/>
    <circle cx="195" cy="18" r="3" fill="#FFF3B0"/>
    <circle cx="46" cy="24" r="3.5" fill="#C8F7EC"/>

    <path d="M142 52 A38 38 0 0 1 206 34 L190 50 A18 18 0 0 0 158 58 Z"
          fill="#FF9FC0" stroke="#FF9FC0" stroke-width="10"
          stroke-linejoin="round"/>
    <circle cx="166" cy="34" r="2.6" fill="#231942"/>
    <circle cx="182" cy="30" r="2.6" fill="#231942"/>
    <path d="M170 36 Q175 41 180 35" stroke="#231942"
          stroke-width="2.2" stroke-linecap="round"/>

    <g transform="translate(56 62) rotate(-10)">
        <rect x="-26" y="-26" width="52" height="52" rx="14"
              transform="rotate(45)" fill="#3ED1B6"/>
        <circle cx="-11" cy="-2" r="2.8" fill="#183A37"/>
        <circle cx="11" cy="-2" r="2.8" fill="#183A37"/>
        <circle cx="-18" cy="6" r="4.5" fill="#FF8FB1"/>
        <circle cx="18" cy="6" r="4.5" fill="#FF8FB1"/>
        <path d="M-8 6 Q0 18 8 6 Z" fill="#183A37"/>
    </g>

    <g transform="translate(108 98)">
        <path d="M0 -24 L7 -14 L19 -17 L15 -6 L24 2 L13 7 L14 19 L3 14 L-6 22 L-9 11 L-21 11 L-14 1 L-20 -10 L-8 -11 Z"
              fill="#C4B0FF"/>
        <circle cx="-6" cy="-1" r="2.3" fill="#2A1E5C"/>
        <circle cx="6" cy="-1" r="2.3" fill="#2A1E5C"/>
        <path d="M-4 4 Q0 8 4 4" stroke="#2A1E5C"
              stroke-width="2" stroke-linecap="round"/>
    </g>

    <g transform="translate(174 88) rotate(8)">
        <path d="M0 -30 L28 -9 L17 24 L-17 24 L-28 -9 Z"
              fill="#FFE066" stroke="#FFE066" stroke-width="8"/>
        <circle cx="-10" cy="-2" r="2.7" fill="#3B2F2F"/>
        <circle cx="10" cy="-2" r="2.7" fill="#3B2F2F"/>
        <circle cx="-16" cy="6" r="4.5" fill="#FF7AA2"/>
        <circle cx="16" cy="6" r="4.5" fill="#FF7AA2"/>
        <ellipse cx="0" cy="7" rx="5.5" ry="3.5" fill="#FF6B6B"/>
    </g>
</svg>
"""


def inject_css() -> None:
    """Menerapkan tema pastel dan font Nunito ke seluruh dashboard."""

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&display=swap');

        :root {
            --purple: #7565E8;
            --purple-dark: #5848C7;
            --purple-light: #F0EDFF;
            --pink: #FFE7F0;
            --mint: #DDF7F0;
            --blue: #E5F0FF;
            --yellow: #FFF4D2;
            --ink: #28243D;
            --muted: #817B96;
            --border: #EAE6F5;
            --surface: #FFFFFF;

            --font: 'Nunito', 'Segoe UI', Arial, sans-serif;
        }

        /* FONT GLOBAL */
        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stSidebar"] {
            font-family: 'Nunito', 'Segoe UI', Arial, sans-serif !important;
        }

        /* Elemen teks */
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp p,
        .stApp label,
        .stApp li,
        .stApp input,
        .stApp textarea,
        .stApp button,
        .stApp select,
        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stMetricLabel"],
        .stApp [data-testid="stMetricValue"],
        .stApp [data-testid="stCaptionContainer"] {
            font-family: 'Nunito', 'Segoe UI', Arial, sans-serif !important;
        }

        .stApp {
            background:
                radial-gradient(circle at 10% 5%, #F0E9FF 0, transparent 28%),
                radial-gradient(circle at 95% 30%, #FFF0F6 0, transparent 25%),
                #F8F7FC;
            color: var(--ink);
        }

        .block-container {
            max-width: 1280px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: #FFFFFF;
            border-right: 1px solid var(--border);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1.5rem;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: var(--ink);
            font-weight: 900;
        }

        /* Heading */
        h1, h2, h3, h4 {
            color: var(--ink);
            font-weight: 900;
            letter-spacing: -0.3px;
        }

        h2 {
            font-size: 1.55rem !important;
        }

        h3 {
            font-size: 1.25rem !important;
        }

        p, label, .stMarkdown {
            color: var(--ink);
        }

        /* Section cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 20px;
            box-shadow: 0 5px 20px rgba(61, 48, 112, 0.045);
        }

        .ui-card {
            background: white;
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 5px 20px rgba(61, 48, 112, 0.045);
        }

        .ui-card-title {
            font-size: 1.2rem;
            font-weight: 900;
            color: var(--ink);
            margin-bottom: 0.2rem;
        }

        .ui-card-subtitle {
            font-size: 0.88rem;
            color: var(--muted);
        }

        /* Tabs */
        div[data-testid="stTabs"] button[role="tab"] {
            border-radius: 12px 12px 0 0;
            font-weight: 800;
            color: var(--muted);
            padding: 0.7rem 1.2rem;
        }

        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--purple-dark);
            border-bottom: 3px solid var(--purple);
        }

        div[data-testid="stTabs"] [data-testid="stTabPanel"] {
            padding-top: 1.4rem;
        }

               /* Buttons - default (non-aktif / secondary) */
        .stButton > button,
        .stButton > button[kind="secondary"] {
            border: 1.5px solid #D6CEFF !important;
            border-radius: 12px !important;
            padding: 0.55rem 1.1rem !important;
            font-weight: 700 !important;
            background: #FFFFFF !important;
            color: var(--purple-dark) !important;
            box-shadow: none !important;
            transition: all 0.18s ease !important;
        }

        .stButton > button p,
        .stButton > button[kind="secondary"] p {
            color: var(--purple-dark) !important;
            font-weight: 700 !important;
        }

        .stButton > button:hover,
        .stButton > button[kind="secondary"]:hover {
            background: var(--purple-light) !important;
            border-color: var(--purple) !important;
            transform: translateY(-1px);
        }

        /* Buttons - AKTIF (primary), Simpan Form, dan Download */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button,
        .stDownloadButton > button {
            border: 1.5px solid var(--purple) !important;
            border-radius: 12px !important;
            padding: 0.55rem 1.1rem !important;
            font-weight: 800 !important;
            background: var(--purple) !important;
            color: #FFFFFF !important;
            box-shadow: 0 5px 12px rgba(117, 101, 232, 0.22) !important;
            transition: all 0.18s ease !important;
        }

        .stButton > button[kind="primary"] p,
        .stFormSubmitButton > button p,
        .stDownloadButton > button p {
            color: #FFFFFF !important;
            font-weight: 800 !important;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            background: var(--purple-dark) !important;
            border-color: var(--purple-dark) !important;
            transform: translateY(-1px);
            box-shadow: 0 7px 16px rgba(117, 101, 232, 0.28) !important;
        }

        /* Inputs */
        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTimeInput input {
            border-radius: 11px;
            border: 1px solid #DDD7EF;
            background: white;
        }

        div[data-baseweb="select"] > div {
            border-radius: 11px;
            border-color: #DDD7EF;
        }

        div[data-testid="stFileUploader"] {
            background: #FAF9FF;
            border: 1.5px dashed #C9BFF0;
            border-radius: 15px;
            padding: 0.8rem;
        }

        /* Radio and checkbox */
        div[data-testid="stRadio"] > div {
            gap: 0.6rem;
        }

        div[data-testid="stCheckbox"] label {
            font-weight: 600;
        }

        /* Metrics */
        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid var(--border);
            border-radius: 17px;
            padding: 1rem 1.1rem;
            box-shadow: 0 5px 16px rgba(61, 48, 112, 0.04);
        }

        div[data-testid="stMetricLabel"] {
            color: var(--muted);
            font-weight: 700;
        }

        div[data-testid="stMetricValue"] {
            color: var(--purple-dark);
            font-weight: 900;
        }

        /* KPI cards */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.85rem;
            margin-top: 1rem;
            margin-bottom: 1.2rem;
        }

        .kpi-grid-wide {
            grid-template-columns: repeat(4, minmax(0, 1fr));
        }

        .kpi-card {
            display: flex;
            align-items: center;
            gap: 0.8rem;
            padding: 1rem;
            border-radius: 17px;
            border: 1px solid rgba(40,36,61,0.04);
        }

        .kpi-mint { background: var(--mint); }
        .kpi-pink { background: var(--pink); }
        .kpi-blue { background: var(--blue); }
        .kpi-yellow { background: var(--yellow); }

        .kpi-icon {
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            font-size: 1.4rem;
        }

        .kpi-label {
            font-size: 0.78rem;
            font-weight: 800;
            color: #625C76;
        }

        .kpi-value {
            font-size: 1.35rem;
            font-weight: 900;
            color: var(--ink);
        }

        /* Explanation steps */
        .step-pill {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            padding: 0.75rem 1rem;
            margin-bottom: 0.6rem;
            border-radius: 13px;
            font-size: 0.9rem;
            font-weight: 700;
            color: var(--ink);
        }

        .step-accepted {
            background: #E1F7F0;
            border: 1px solid #B5EBDD;
        }

        .step-rejected {
            background: #FFEAF0;
            border: 1px solid #F8C9D8;
        }

        /* Dataframe */
        div[data-testid="stDataFrame"],
        div[data-testid="stTable"] {
            border: 1px solid var(--border);
            border-radius: 14px;
            overflow: hidden;
        }

        /* Expander */
        div[data-testid="stExpander"] {
            background: white;
            border: 1px solid var(--border);
            border-radius: 15px;
            overflow: hidden;
        }

        div[data-testid="stExpander"] summary {
            font-weight: 800;
        }

        /* Alerts */
        div[data-testid="stAlert"] {
            border-radius: 14px;
        }

        /* Divider and footer */
        hr {
            border-color: #EAE6F5;
        }

        footer {
            visibility: hidden;
        }

        @media (max-width: 768px) {
            .block-container {
                padding: 1rem 1rem 2rem;
            }

            .kpi-grid-wide {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        @media (max-width: 480px) {
            .kpi-grid,
            .kpi-grid-wide {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(
    title: str = "Dashboard Penjadwalan Kegiatan",
    subtitle: str = "Greedy Algorithm dan Teori Graf",
) -> None:
    """Menampilkan header dan ilustrasi maskot."""

    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)

    banner_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&display=swap"
              rel="stylesheet">

        <style>
            * {
                box-sizing: border-box;
            }

            html, body {
                margin: 0;
                padding: 0;
                background: transparent;
                font-family: 'Nunito', 'Segoe UI', Arial, sans-serif;
            }

            .hero-banner {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 24px;
                width: 100%;
                min-height: 155px;
                padding: 22px 32px;
                border-radius: 26px;
                background: linear-gradient(
                    120deg,
                    #6556D9 0%,
                    #8978EF 58%,
                    #B49CF5 100%
                );
                box-shadow: 0 14px 32px rgba(101, 86, 217, 0.19);
                color: white;
                overflow: hidden;
            }

            .hero-text {
                flex: 1;
                min-width: 0;
            }

            .hero-banner h1 {
                margin: 0 0 8px 0;
                font-size: clamp(24px, 3vw, 36px);
                line-height: 1.2;
                font-weight: 900;
                letter-spacing: -0.8px;
                color: white;
                font-family: 'Nunito', 'Segoe UI', Arial, sans-serif;
            }

            .hero-banner p {
                margin: 0;
                font-size: 16px;
                line-height: 1.5;
                font-weight: 600;
                color: rgba(255,255,255,0.9);
                font-family: 'Nunito', 'Segoe UI', Arial, sans-serif;
            }

            .hero-mascots {
                flex: 0 0 auto;
                display: flex;
                align-items: center;
                justify-content: center;
                width: 220px;
            }

            .hero-mascots svg {
                display: block;
                width: 210px;
                height: 105px;
            }

            @media (max-width: 600px) {
                .hero-banner {
                    flex-direction: column;
                    align-items: flex-start;
                    padding: 22px;
                    gap: 10px;
                }

                .hero-mascots {
                    width: 100%;
                    justify-content: flex-end;
                }

                .hero-mascots svg {
                    width: 170px;
                    height: auto;
                }
            }
        </style>
    </head>

    <body>
        <div class="hero-banner">
            <div class="hero-text">
                <h1>__TITLE__</h1>
                <p>__SUBTITLE__</p>
            </div>

            <div class="hero-mascots">
                __MASCOTS__
            </div>
        </div>
    </body>
    </html>
    """

    banner_html = (
        banner_html
        .replace("__TITLE__", safe_title)
        .replace("__SUBTITLE__", safe_subtitle)
        .replace("__MASCOTS__", SVG_HERO_MASCOTS)
    )

    components.html(
        banner_html,
        height=180,
        scrolling=False,
    )
