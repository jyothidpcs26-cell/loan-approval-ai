from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from src.prediction import predict_loan, generate_genai_explanation

app = FastAPI(
    title="Loan Approval Intelligence & Risk Assessment API",
    description="Predicts loan approval outcomes using a tuned Gradient Boosting pipeline with a GenAI explanation layer.",
    version="1.0.0"
)

class LoanApplication(BaseModel):
    income: float = Field(..., gt=0, description="Annual applicant income in USD")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in USD")
    loan_term: float = Field(360.0, gt=0, description="Loan repayment term in months")
    property_value: float = Field(..., gt=0, description="Estimated property value in USD")
    dti_numeric: float = Field(..., ge=0, le=100, description="Debt-to-Income ratio (%)")
    combined_loan_to_value_ratio: float = Field(80.0, ge=0, le=150, description="CLTV ratio (%)")
    loan_purpose: str = Field("1", description="HMDA Loan Purpose code")
    loan_type: str = Field("1", description="HMDA Loan Type code")
    occupancy_type: str = Field("1", description="Occupancy Type code")
    applicant_age: str = Field("35-44", description="Applicant age bracket")
    Property_Area: str = Field("Urban_Suburban", description="Urban_Suburban or Rural")

@app.get("/")
def health_check():
    return {"status": "healthy", "model": "Tuned HistGradientBoostingClassifier"}

@app.post("/predict")
def predict_endpoint(application: LoanApplication):
    try:
        app_dict = application.model_dump()
        result = predict_loan(app_dict)
        explanation = generate_genai_explanation(app_dict, result)
        return {
            **result,
            "explanation": explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
