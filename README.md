markdown
## 🚀 Live Deployed Application
* **Interactive Web App (Streamlit Cloud):** [https://streamlit.app](https://loan-approval-ai-mg89gktvvqxsjpgw4tbfcs.streamlit.app/)

# Loan Approval / Eligibility Prediction

## Data Documentation & Provenance

### Primary Dataset: HMDA Mortgage Lending Data
* **Source Name:** Home Mortgage Disclosure Act (HMDA) Loan-Level Dataset
* **Source URL:** https://cfpb.gov
* **Attribution / Agency:** Consumer Financial Protection Bureau (CFPB) & Federal Financial Institutions Examination Council (FFIEC)
* **License / Usage Terms:** Public domain U.S. government data (modified to protect applicant and borrower privacy under Regulation C)
* **Dataset Year:** 2023 
* **Geography Filter:** State = `[Insert Selected State, e.g., Delaware (DE)]`
* **Action Taken Filter:** `1 - Loan originated`, `3 - Application denied`
* **Download Date:** 2026-11-27
* **Local Path:** `data/raw/hmda_raw.csv`

---

## Project Setup

1. Create and activate the virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
