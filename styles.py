import streamlit as st


def apply_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 32%),
                radial-gradient(circle at top right, rgba(168, 85, 247, 0.18), transparent 28%),
                linear-gradient(135deg, #f8fafc 0%, #eef2ff 45%, #fdf2f8 100%);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 55%, #312e81 100%);
            border-right: 1px solid rgba(255,255,255,0.08);
        }

        section[data-testid="stSidebar"] * {
            color: #f8fafc !important;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 14px;
            padding: 8px 12px;
            margin-bottom: 8px;
        }

        .hero-card {
            padding: 34px 36px;
            border-radius: 28px;
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 48%, #db2777 100%);
            color: white;
            box-shadow: 0 24px 70px rgba(79, 70, 229, 0.28);
            margin-bottom: 26px;
            border: 1px solid rgba(255,255,255,0.18);
        }

        .hero-card h1 {
            font-size: 2.45rem;
            line-height: 1.08;
            margin: 0 0 10px 0;
            font-weight: 800;
            letter-spacing: -0.04em;
            color: white;
        }

        .hero-card p {
            font-size: 1.05rem;
            color: rgba(255,255,255,0.91);
            margin: 0;
            max-width: 920px;
        }

        .glass-card {
            background: rgba(255,255,255,0.78);
            border: 1px solid rgba(148, 163, 184, 0.28);
            box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
            border-radius: 24px;
            padding: 22px;
            margin-bottom: 18px;
            backdrop-filter: blur(18px);
        }

        .metric-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.96), rgba(248,250,252,0.9));
            border: 1px solid rgba(148, 163, 184, 0.24);
            border-radius: 24px;
            padding: 20px;
            box-shadow: 0 14px 38px rgba(15, 23, 42, 0.08);
            min-height: 128px;
        }

        .metric-label {
            color: #64748b;
            font-size: 0.88rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }

        .metric-value {
            color: #0f172a;
            font-size: 2.15rem;
            font-weight: 800;
            line-height: 1;
        }

        .metric-help {
            color: #475569;
            font-size: 0.92rem;
            margin-top: 10px;
        }

        .module-card {
            background: white;
            border-radius: 22px;
            padding: 18px 18px 16px;
            border: 1px solid rgba(148, 163, 184, 0.25);
            box-shadow: 0 12px 34px rgba(15, 23, 42, 0.07);
            margin-bottom: 14px;
        }

        .module-title {
            font-size: 1.05rem;
            font-weight: 800;
            color: #111827;
            margin-bottom: 4px;
        }

        .module-meta {
            font-size: 0.9rem;
            color: #64748b;
            margin-bottom: 10px;
        }

        .skill-pill {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 999px;
            background: #eef2ff;
            color: #3730a3;
            font-weight: 700;
            font-size: 0.78rem;
            margin: 3px 4px 3px 0;
            border: 1px solid #c7d2fe;
        }

        .badge-chip {
            display: inline-block;
            padding: 10px 13px;
            border-radius: 999px;
            background: linear-gradient(135deg, #ecfeff, #eef2ff);
            color: #1e3a8a;
            border: 1px solid #bfdbfe;
            font-weight: 800;
            margin: 5px 6px 5px 0;
            box-shadow: 0 8px 18px rgba(59, 130, 246, 0.12);
        }

        .stButton > button {
            border-radius: 999px;
            border: 0;
            background: linear-gradient(135deg, #2563eb, #7c3aed);
            color: white;
            font-weight: 800;
            padding: 0.62rem 1.1rem;
            box-shadow: 0 12px 24px rgba(37, 99, 235, 0.22);
        }

        .stButton > button:hover {
            background: linear-gradient(135deg, #1d4ed8, #6d28d9);
            color: white;
            transform: translateY(-1px);
        }

        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.76);
            border: 1px solid rgba(148, 163, 184, 0.26);
            border-radius: 22px;
            padding: 18px;
            box-shadow: 0 14px 35px rgba(15, 23, 42, 0.07);
        }

        div[data-testid="stExpander"] {
            border-radius: 20px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.25);
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.06);
            background: rgba(255,255,255,0.88);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 999px;
            padding: 10px 18px;
            background: rgba(255,255,255,0.75);
            border: 1px solid rgba(148, 163, 184, 0.25);
            font-weight: 800;
        }

        .stDataFrame {
            border-radius: 20px;
            overflow: hidden;
        }

        h1, h2, h3 {
            color: #111827;
            letter-spacing: -0.03em;
        }

        p, li, label {
            color: #334155;
        }

        .small-muted {
            color: #64748b;
            font-size: 0.92rem;
        }

        .accent-line {
            width: 78px;
            height: 5px;
            border-radius: 999px;
            background: linear-gradient(90deg, #2563eb, #db2777);
            margin: -4px 0 18px 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle):
    st.markdown(
        f"""
        <div class="hero-card">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def accent_header(title, subtitle=None):
    st.markdown(f"<h2>{title}</h2><div class='accent-line'></div>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<p class='small-muted'>{subtitle}</p>", unsafe_allow_html=True)


def metric_card(label, value, help_text):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-help">{help_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def skill_pills(skills):
    pills = "".join([f"<span class='skill-pill'>{skill}</span>" for skill in skills])
    st.markdown(pills, unsafe_allow_html=True)


def badge_chips(badges):
    chips = "".join([f"<span class='badge-chip'>{badge}</span>" for badge in badges])
    st.markdown(chips, unsafe_allow_html=True)
