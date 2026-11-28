import sys
from pathlib import Path
import streamlit as st
import requests
import plotly.graph_objects as go

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.prediction import predict_loan, generate_genai_explanation

st.set_page_config(
    page_title="LoanPulse AI • Underwriting & Risk Intelligence",
    page_icon="🏦",
    layout="wide"
)

st.markdown("""
    <style>
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
        padding: 1.4rem 2rem;
        border-radius: 14px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.25);
    }
    .hero-banner h1 { color: #ffffff; margin: 0; font-size: 1.9rem; }
    .hero-banner p { color: #e0f2fe; margin: 0.3rem 0 0 0; font-size: 0.95rem; }
    .badge {
        display: inline-block;
        background: rgba(255,255,255,0.16);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        margin-top: 0.5rem;
        margin-right: 6px;
        color: #f8fafc;
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        padding: 12px 16px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <div class="hero-banner">
        <h1>🏦 LoanPulse AI • Underwriting & Risk Intelligence</h1>
        <p>Real-Time Credit Risk Scoring, Custom Range Inputs & Responsible GenAI Explanation</p>
        <span class="badge">⚡ Tuned Gradient Boosting (0.8529 ROC-AUC)</span>
        <span class="badge">📊 2023 FFIEC/CFPB HMDA (USD)</span>
        <span class="badge">🛡️ Human-in-the-Loop Compliant</span>
    </div>
""", unsafe_allow_html=True)

if "preset_inc" not in st.session_state:
    st.session_state.update({
        "preset_inc": 85000,
        "preset_loan": 240000,
        "preset_prop": 300000,
        "preset_dti": 33.0,
        "preset_area": "Urban_Suburban"
    })

def get_prediction(payload: dict) -> dict:
    try:
        response = requests.post("http://127.0.0", json=payload, timeout=0.6)
        response.raise_for_status()
        return response.json()
    except Exception:
        res = predict_loan(payload)
        return {**res, "explanation": generate_genai_explanation(payload, res)}

# Sidebar
with st.sidebar:
    st.header("⚡ Instant Borrower Scenarios")
    if st.button("✅ Strong Prime Borrower", use_container_width=True):
        st.session_state.update({"preset_inc": 120000, "preset_loan": 210000, "preset_prop": 320000, "preset_dti": 24.0, "preset_area": "Urban_Suburban"})
        st.rerun()
    if st.button("⚖️ Borderline Applicant", use_container_width=True):
        st.session_state.update({"preset_inc": 68000, "preset_loan": 250000, "preset_prop": 280000, "preset_dti": 43.0, "preset_area": "Urban_Suburban"})
        st.rerun()
    if st.button("🚨 High-DTI Risk Applicant", use_container_width=True):
        st.session_state.update({"preset_inc": 40000, "preset_loan": 315000, "preset_prop": 325000, "preset_dti": 56.0, "preset_area": "Rural"})
        st.rerun()
    if st.button("💎 High-Net-Worth ($1.2M Income)", use_container_width=True):
        st.session_state.update({"preset_inc": 1200000, "preset_loan": 950000, "preset_prop": 1500000, "preset_dti": 22.0, "preset_area": "Urban_Suburban"})
        st.rerun()

    st.divider()
    st.subheader("📈 Production Model Stats")
    st.metric("Test ROC-AUC", "0.8529", "+0.0869 vs Baseline")
    st.metric("Test F1-Score", "0.9113", "96.9% Recall")

# Two-Column Layout
left_col, right_col = st.columns(list((1, 1.5)), gap="large")

with left_col:
    st.subheader("🎛️ Applicant Financial Inputs")
    mode = st.radio("Input Mode:", list(("🎚️ Quick Sliders", "⌨️ Exact Custom Numbers (Any Range)")), horizontal=True)

    if mode.startswith("🎚️"):
        income = st.slider("Annual Income (USD $)", 10000, 500000, min(max(int(st.session_state["preset_inc"]), 10000), 500000), 5000)
        loan_amount = st.slider("Requested Loan Amount (USD $)", 15000, 1000000, min(max(int(st.session_state["preset_loan"]), 15000), 1000000), 10000)
        property_value = st.slider("Estimated Property Value (USD $)", 20000, 1500000, min(max(int(st.session_state["preset_prop"]), 20000), 1500000), 10000)
        dti_numeric = st.slider("Debt-to-Income (DTI) Ratio (%)", 1.0, 75.0, min(max(float(st.session_state["preset_dti"]), 1.0), 75.0), 0.5)
    else:
        income = st.number_input("Annual Income (USD $)", min_value=500, value=int(st.session_state["preset_inc"]), step=5000)
        loan_amount = st.number_input("Requested Loan Amount (USD $)", min_value=1000, value=int(st.session_state["preset_loan"]), step=10000)
        property_value = st.number_input("Estimated Property Value (USD $)", min_value=1000, value=int(st.session_state["preset_prop"]), step=10000)
        dti_numeric = st.number_input("Debt-to-Income (DTI) Ratio (%)", min_value=0.0, max_value=100.0, value=float(st.session_state["preset_dti"]), step=0.5)

    c1, c2 = st.columns(2)
    loan_term = c1.selectbox("Tenure (Months)", options=list((360, 180, 240, 120)), index=0)
    area_options = list(("Urban_Suburban", "Rural"))
    property_area = c2.selectbox("Property Area", options=area_options, index=area_options.index(st.session_state["preset_area"]))
    applicant_age = st.selectbox("Applicant Age Bracket", options=list(("25-34", "35-44", "45-54", "55-64", "65-74")), index=1)

    r_monthly = 0.068 / 12
    est_emi = (loan_amount * r_monthly * ((1 + r_monthly) ** loan_term)) / (((1 + r_monthly) ** loan_term) - 1)
    down_payment = max(property_value - loan_amount, 0)

    st.divider()
    e1, e2 = st.columns(2)
    e1.metric("Est. Monthly EMI (6.8%)", f"${est_emi:,.0f}/mo")
    e2.metric("Down Payment Equity", f"${down_payment:,.0f}")

payload = {
    "income": float(income),
    "loan_amount": float(loan_amount),
    "loan_term": float(loan_term),
    "property_value": float(property_value),
    "dti_numeric": float(dti_numeric),
    "combined_loan_to_value_ratio": round((loan_amount / max(property_value, 1)) * 100, 1),
    "loan_purpose": "1",
    "loan_type": "1",
    "occupancy_type": "1",
    "applicant_age": applicant_age,
    "Property_Area": property_area
}

output = get_prediction(payload)
prob = output["approval_probability"]
is_approved = output["prediction"] == "Likely Approved"
dti_val = output["risk_metrics"]["dti_numeric"]
lti_val = output["risk_metrics"]["loan_to_income_ratio"]
ltv_val = output["risk_metrics"]["calculated_ltv"]

with right_col:
    st.subheader("📊 Risk & Sensitivity Dashboard")

    if is_approved:
        st.success(f"### ✅ {output['prediction']} • Approval Confidence: {prob}%")
    else:
        st.error(f"### ❌ {output['prediction']} • Approval Confidence: {prob}%")

    m1, m2, m3 = st.columns(3)
    m1.metric("DTI Ratio", f"{dti_val}%", delta=f"{round(43.0 - dti_val, 1)}% vs 43% limit", delta_color="normal")
    m2.metric("Loan-to-Income", f"{lti_val}x", delta="Safe (<=3.5x)" if lti_val <= 3.5 else "High (>3.5x)", delta_color="normal" if lti_val <= 3.5 else "inverse")
    m3.metric("Loan-to-Value", f"{ltv_val}%", delta=f"{round(80.0 - ltv_val, 1)}% vs 80% limit", delta_color="normal")

    g_col, s_col = st.columns(2)
    with g_col:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=prob,
            number={"suffix": "%", "font": {"size": 32}},
            title={"text": "Approval Probability", "font": {"size": 15}},
            gauge={
                "axis": {"range": list((0, 100))},
                "bar": {"color": "#16a34a" if is_approved else "#dc2626"},
                "steps": list((
                    {"range": list((0, 40)), "color": "#fee2e2"},
                    {"range": list((40, 60)), "color": "#fef3c7"},
                    {"range": list((60, 100)), "color": "#dcfce7"}
                )),
                "threshold": {"line": {"color": "#0f172a", "width": 3}, "thickness": 0.8, "value": 50}
            }
        ))
        fig_gauge.update_layout(height=250, margin=dict(l=15, r=15, t=40, b=10))
        st.plotly_chart(fig_gauge, use_container_width=True)

    with s_col:
        dti_grid = list((15, 22, 28, 33, 38, 43, 48, 53, 60))
        curve_probs = list()
        for d_pt in dti_grid:
            test_p = payload.copy()
            test_p["dti_numeric"] = float(d_pt)
            curve_probs.append(predict_loan(test_p)["approval_probability"])

        fig_curve = go.Figure()
        fig_curve.add_trace(go.Scatter(
            x=dti_grid, y=curve_probs, mode="lines+markers",
            name="Approval Curve", line=dict(color="#2563eb", width=3)
        ))
        fig_curve.add_trace(go.Scatter(
            x=list((dti_val,)), y=list((prob,)), mode="markers",
            name="Current Applicant", marker=dict(color="#dc2626" if not is_approved else "#16a34a", size=14, line=dict(width=2, color="white"))
        ))
        fig_curve.add_hline(y=50, line_dash="dash", line_color="#64748b", annotation_text="50% Cutoff")
        fig_curve.update_layout(
            title={"text": "DTI Stress-Test Sensitivity Curve", "font": {"size": 15}},
            xaxis_title="DTI Ratio (%)", yaxis_title="Approval %",
            yaxis=dict(range=list((0, 100))), height=250,
            margin=dict(l=15, r=15, t=40, b=10), showlegend=False
        )
        st.plotly_chart(fig_curve, use_container_width=True)

    st.info(f"**🤖 GenAI Underwriting Explanation:**\n\n{output['explanation']}")

st.divider()
