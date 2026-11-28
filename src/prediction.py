import os
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "best_model.joblib"

model_pipeline = joblib.load(MODEL_PATH)

def predict_loan(application_data: dict) -> dict:
    data = application_data.copy()
    income = float(data["income"])
    loan_amount = float(data["loan_amount"])
    property_value = float(data.get("property_value", loan_amount * 1.25))

    data["Loan_to_Income_Ratio"] = loan_amount / max(income, 1.0)
    data["Calculated_LTV"] = (loan_amount / max(property_value, 1.0)) * 100.0

    cat_cols = list(("loan_purpose", "loan_type", "occupancy_type", "applicant_age", "Property_Area"))
    for col in cat_cols:
        if col in data:
            data[col] = str(data[col])

    df_input = pd.DataFrame(list((data,)))
    expected_cols = model_pipeline.feature_names_in_
    for col in expected_cols:
        if col not in df_input.columns:
            df_input[col] = 0 if col not in cat_cols else "Unknown"
    df_input = df_input[expected_cols]

    probs = tuple(model_pipeline.predict_proba(df_input).ravel())
    prob_approved = float(probs[1])
    prediction = "Likely Approved" if prob_approved >= 0.5 else "Likely Rejected"

    return {
        "prediction": prediction,
        "approval_probability": round(prob_approved * 100, 2),
        "risk_metrics": {
            "dti_numeric": round(float(data.get("dti_numeric", 0)), 1),
            "loan_to_income_ratio": round(data["Loan_to_Income_Ratio"], 2),
            "calculated_ltv": round(data["Calculated_LTV"], 1)
        }
    }

def generate_genai_explanation(application_data: dict, model_result: dict) -> str:
    pred = model_result["prediction"]
    prob = model_result["approval_probability"]
    metrics = model_result["risk_metrics"]

    dti_note = (
        f"a manageable Debt-to-Income (DTI) ratio of {metrics['dti_numeric']}% (below the 43% underwriting benchmark)"
        if metrics["dti_numeric"] <= 43
        else f"an elevated Debt-to-Income (DTI) ratio of {metrics['dti_numeric']}% (above standard 43% risk thresholds)"
    )
    ltv_note = (
        f"a healthy Loan-to-Value (LTV) ratio of {metrics['calculated_ltv']}%"
        if metrics["calculated_ltv"] <= 80
        else f"a high Loan-to-Value (LTV) ratio of {metrics['calculated_ltv']}% (indicating a smaller down payment)"
    )

    return (
        f"Based on our Gradient Boosting underwriting model, this application is **{pred}** "
        f"(estimated approval probability: **{prob}%**). Key drivers include {dti_note}, {ltv_note}, "
        f"and a Loan-to-Income multiple of **{metrics['loan_to_income_ratio']}x** on an annual income of "
        f"**${application_data['income']:,.0f} USD**. *Note: This AI output is an educational risk estimate; "
        f"actual lending decisions require human officer review and regulatory verification.*"
    )
