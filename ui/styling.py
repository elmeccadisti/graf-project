import streamlit as st

SVG_HERO_MASCOTS = """
<svg viewBox="0 0 240 120" width="210" height="105" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <!-- Sparkles -->
  <path d="M128 18 L131 25 L138 28 L131 31 L128 38 L125 31 L118 28 L125 25 Z" fill="#FFE169"/>
  <path d="M214 68 L216 73 L221 75 L216 77 L214 82 L212 77 L207 75 L212 73 Z" fill="#FFE169"/>
  <path d="M18 82 L20 86 L24 88 L20 90 L18 94 L16 90 L12 88 L16 86 Z" fill="#FFE169"/>
  <circle cx="195" cy="18" r="3" fill="#FFF3B0"/>
  <circle cx="46" cy="24" r="3.5" fill="#C8F7EC"/>

  <!-- Pink Arch Character -->
  <path d="M142 52 A38 38 0 0 1 206 34 L190 50 A18 18 0 0 0 158 58 Z" fill="#FF9FC0" stroke="#FF9FC0" stroke-width="10" stroke-linejoin="round"/>
  <circle cx="166" cy="34" r="2.6" fill="#231942"/>
  <circle cx="182" cy="30" r="2.6" fill="#231942"/>
  <circle cx="161" cy="40" r="4" fill="#FF6B9A" opacity="0.65"/>
  <circle cx="189" cy="34" r="4" fill="#FF6B9A" opacity="0.65"/>
  <path d="M170 36 Q175 41 180 35" stroke="#231942" stroke-width="2.2" stroke-linecap="round"/>

  <!-- Teal Diamond Character -->
  <g transform="translate(56 62) rotate(-10)">
    <rect x="-26" y="-26" width="52" height="52" rx="14" transform="rotate(45)" fill="#3ED1B6"/>
    <circle cx="-11" cy="-2" r="2.8" fill="#183A37"/>
    <circle cx="11" cy="-2" r="2.8" fill="#183A37"/>
    <circle cx="-18" cy="6" r="4.5" fill="#FF8FB1" opacity="0.8"/>
    <circle cx="18" cy="6" r="4.5" fill="#FF8FB1" opacity="0.8"/>
    <path d="M-8 6 Q0 18 8 6 Z" fill="#183A37"/>
  </g>

  <!-- Purple Spiky Star Character -->
  <g transform="translate(108 98)">
    <path d="M0 -24 L7 -14 L19 -17 L15 -6 L24 2 L13 7 L14 19 L3 14 L-6 22 L-9 11 L-21 11 L-14 1 L-20 -10 L-8 -11 Z" fill="#C4B0FF"/>
    <circle cx="-6" cy="-1" r="2.3" fill="#2A1E5C"/>
    <circle cx="6" cy="-1" r="2.3" fill="#2A1E5C"/>
    <circle cx="-11" cy="4" r="3.5" fill="#FF8FB1" opacity="0.75"/>
    <circle cx="11" cy="4" r="3.5" fill="#FF8FB1" opacity="0.75"/>
    <path d="M-4 4 Q0 8 4 4" stroke="#2A1E5C" stroke-width="2" stroke-linecap="round"/>
  </g>

  <!-- Yellow Pentagon Character -->
  <g transform="translate(174 88) rotate(8)">
    <path d="M0 -30 L28 -9 L17 24 L-17 24 L-28 -9 Z" fill="#FFE066" stroke="#FFE066" stroke-width="8" stroke-linejoin="round"/>
    <circle cx="-10" cy="-2" r="2.7" fill="#3B2F2F"/>
    <circle cx="10" cy="-2" r="2.7" fill="#3B2F2F"/>
    <circle cx="-16" cy="6" r="4.5" fill="#FF7AA2" opacity="0.75"/>
    <circle cx="16" cy="6" r="4.5" fill="#FF7AA2" opacity="0.75"/>
    <ellipse cx="0" cy="7" rx="5.5" ry="3.5" fill="#FF6B6B"/>
    <line x1="-3" y1="7" x2="3" y2="7" stroke="#3B2F2F" stroke-width="1.8" stroke-linecap="round"/>
  </g>
</svg>
"""


def inject_css() -> None:
    """Menerapkan background radial glow lavender & tema pastel Habitz."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;600;700;800&display=swap');

        /* Background dasar radial glow lavender */
        .stApp {
            background: radial-gradient(circle at 50% 35%, #E5CEFF 0%, #F4ECFF 46%, #FFFFFF 100%);
            background-attachment: fixed;
            font-family: 'Nunito', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #1E1B2E;
        }

        html, body, [class*="css"] {
            font-family: 'Nunito', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .block-container {
            max-width: 1180px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        /* Hero Banner */
        .hero-banner {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.5rem;
            padding: 1.65rem 2.2rem;
            margin-bottom: 1.4rem;
            border-radius: 24px;
            background: linear-gradient(125deg, #6F62F6 0%, #907EFF 65%, #A794FF 100%);
            box-shadow: 0 12px 30px rgba(111, 98, 246, 0.22);
            color: #FFFFFF;
        }
        .hero-banner h1 {
            margin: 0 0 0.25rem 0;
            font-size: 2rem;
            font-weight: 800;
            color: #FFFFFF !important;
            letter-spacing: -0.02em;
        }
        .hero-banner p {
            margin: 0;
            font-size: 1rem;
            font-weight: 500;
            color: rgba(255, 255, 255, 0.92);
        }
        .hero-mascots {
            flex-shrink: 0;
            display: flex;
            align-items: center;
        }

        /* Kartu Putih Pembungkus Section */
        .ui-card {
            background: #FFFFFF;
            border-radius: 22px;
            padding: 1.35rem 1.5rem;
            border: 1px solid rgba(214, 198, 248, 0.55);
            box-shadow: 0 8px 24px rgba(111, 98, 246, 0.08);
            margin-bottom: 1.15rem;
        }
        .ui-card-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: #1E1B2E;
            margin: 0 0 0.15rem 0;
        }
        .ui-card-subtitle {
            font-size: 0.88rem;
            color: #6B6580;
            margin: 0 0 0.9rem 0;
        }

        /* Grid 4 Kartu KPI Pastel Habitz */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.75rem;
            margin-bottom: 0.85rem;
        }
        .kpi-grid-wide {
            grid-template-columns: repeat(4, minmax(0, 1fr));
        }
        .kpi-card {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.9rem 1rem;
            border-radius: 16px;
            border: 1.5px solid rgba(30, 27, 46, 0.05);
        }
        .kpi-mint   { background: #A3E8DC; }
        .kpi-pink   { background: #FFC8DC; }
        .kpi-blue   { background: #BDD6FF; }
        .kpi-yellow { background: #FFE794; }
        .kpi-icon {
            flex-shrink: 0;
            width: 38px;
            height: 38px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 700;
            color: #352F44;
            line-height: 1.2;
        }
        .kpi-value {
            font-size: 1.25rem;
            font-weight: 800;
            color: #1E1B2E;
            line-height: 1.25;
        }

        /* Pill Alasan per Langkah */
        .step-pill {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            padding: 0.65rem 0.95rem;
            margin-bottom: 0.5rem;
            border-radius: 14px;
            font-size: 0.9rem;
            font-weight: 600;
            color: #1E1B2E;
            border: 1px solid transparent;
        }
        .step-accepted {
            background: #D8F6F0;
            border-color: #96E3D4;
        }
        .step-rejected {
            background: #FFE0EB;
            border-color: #FFB3CC;
        }

        /* Tombol & Expander lebih membulat */
        div[data-testid="stExpander"] {
            background: #FFFFFF;
            border-radius: 18px;
            border: 1px solid rgba(214, 198, 248, 0.65);
            box-shadow: 0 6px 18px rgba(111, 98, 246, 0.06);
        }
        div[data-testid="stRadio"] > div {
            background: #FFFFFF;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            border: 1px solid rgba(214, 198, 248, 0.75);
            box-shadow: 0 4px 14px rgba(111, 98, 246, 0.08);
            width: fit-content;
        }
        @media (max-width: 768px) {
            .hero-banner { flex-direction: column; align-items: flex-start; }
            .kpi-grid-wide { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(
    title: str = "Dashboard Penjadwalan Kegiatan",
    subtitle: str = "Greedy Earliest Finish Time dan algoritma pembanding",
) -> None:
    st.markdown(
        f"""
        <div class="hero-banner">
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <div class="hero-mascots">{SVG_HERO_MASCOTS}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
